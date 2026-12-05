"""Build the offline Software catalog from the pinned Netlib index and source tarball."""

import argparse
import ast
from collections import defaultdict
from hashlib import sha256
import html
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
from urllib.parse import urljoin
import zipfile

HERE = Path(__file__).resolve().parent
VERSION = "3.12.1"
COMMIT = "6ec7f2bc4ecf4c4a93496aa2fa519575bc0e39ca"
NETLIB = "https://netlib.org/lapack/explore-html/"
SOURCE = f"https://github.com/Reference-LAPACK/lapack/blob/{COMMIT}/"
TARBALL_URL = f"https://codeload.github.com/Reference-LAPACK/lapack/tar.gz/{COMMIT}"
SOURCE_SHA256 = "6ce7f85a7e6ce57dfe21dac5090b2ede959394e4a52caa2dea46f8226b642030"
INDEX = HERE / f"netlib-index-{VERSION}.zip"
INDEX_SHA256 = "81329f8a365c6e23aab291d9c88626063eaf80c80b8052dccd338fbd44c93aed"
PRECISIONS = dict(s="Single real", d="Double real", c="Single complex", z="Double complex")


def check_digest(path, expected):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path} (expected {expected})")


class TopicIndex(HTMLParser):
    """Read the topic table, using Doxygen's row paths for parentage and ordering."""

    def __init__(self):
        super().__init__()
        self.rows = {}
        self.row = None
        self.link = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr":
            match = re.fullmatch(r"row_([0-9_]+)_", attrs.get("id", ""))
            if match:
                self.row = tuple(map(int, match.group(1).split("_")))
        if tag == "a" and self.row is not None and attrs.get("target") == "_self":
            self.link = attrs["href"]

    def handle_endtag(self, tag):
        if tag == "a" and self.link:
            match = re.fullmatch(r"d[0-9a-f]+/d[0-9a-f]+/group__([\w]+)\.html", self.link)
            if not match or self.row in self.rows:
                raise ValueError(f"Unexpected topic link at {self.row}: {self.link}")
            self.rows[self.row] = (match[1].replace("__", "_"), self.link)
            self.link = None
        if tag == "tr":
            self.row = None


def source_groups(dox):
    """Read the author's group definitions; check against the published topic tree below."""
    rows = {}
    stack = [()]
    counts = defaultdict(int)
    for line in dox.splitlines():
        line = line.strip()
        if line.startswith("@defgroup "):
            _, group, title = line.split(maxsplit=2)
            parent = stack[-1]
            row = (*parent, counts[parent])
            counts[parent] += 1
            rows[row] = (group, " ".join(title.replace("---", "—").split()))
        elif line == "@{":
            stack.append(row)
        elif line == "@}":
            stack.pop()
    return rows


def read_groups(snapshot, dox):
    index = TopicIndex()
    index.feed(snapshot.read("topics.html").decode())
    definitions = source_groups(dox)
    source_tree = {row: group for row, (group, _) in definitions.items()}
    published_tree = {row: group for row, (group, _) in index.rows.items()}
    if source_tree != published_tree:
        raise ValueError("Source group IDs, ordering or nesting differ from Netlib")
    groups, roots = {}, []
    for row, (group, title) in definitions.items():
        groups[group] = {
            "title": title, "kind": "divider" if title.startswith("—") else "family",
            "children": [], "routines": [], "aliases": [], "url": NETLIB + index.rows[row][1],
        }
        if len(row) == 1:
            groups[group]["kind"] = "root"
            roots.append(group)
        else:
            parent = groups[definitions[row[:-1]][0]]
            parent["children"].append(group)
            if parent["kind"] != "root":
                parent["kind"] = "topic"
    return groups, roots


def documented_functions(snapshot):
    # Doxygen's function index consists solely of nested literal arrays. Never execute JS.
    sections = snapshot.read("search/searchdata.js").decode()
    section = re.search(r'^\s*(\d+): "functions"', sections, re.M)[1]
    initials = re.search(rf'^\s*{section}: "([^"]+)"', sections, re.M)[1]
    shards = [f"search/functions_{i:x}.js" for i in range(len(initials))]
    if set(shards) != {p for p in snapshot.namelist() if p.startswith("search/functions_")}:
        raise ValueError("Incomplete Doxygen function index")
    for shard in shards:
        prefix, _, array = snapshot.read(shard).decode().partition("=")
        if prefix.strip() != "var searchData":
            raise ValueError(f"Unexpected index format in {shard}")
        for _, (name, *locations) in ast.literal_eval(array.strip().rstrip(";")):
            for link, _, scope in locations:
                if "/group__" not in link:
                    continue
                family = re.fullmatch(
                    r"\.\./(d[0-9a-f]+/d[0-9a-f]+/group__([\w]+)_ga[0-9a-f]+\.html)(#[\w]+)?",
                    link,
                )
                if not family:
                    raise ValueError(f"Unsupported member link: {link}")
                filename = html.unescape(scope).rsplit("\xa0", 1)[-1]
                yield name, family[2].replace("__", "_"), NETLIB + family[1], filename


def clean_brief(brief):
    # The upstream one-line briefs use a small amount of Doxygen and HTML formatting.
    brief = re.sub(r"</?[bi]>|\\[bcp]\s+", "", brief, flags=re.I)
    return " ".join(html.unescape(brief).replace("*>", " ").split())


def purpose_summary(header):
    purpose = re.search(r"Purpose:\s*.*?\\verbatim\s*(.*?)\\endverbatim", header, re.S | re.I)
    if not purpose:
        return ""
    body = "\n".join(re.sub(r"^\s*[*!]>? ?", "", line) for line in purpose[1].splitlines())
    paragraphs = re.split(r"\n\s*\n", body.strip())
    # A paragraph can introduce a displayed equation mid-sentence. Include the equation
    # and its continuation in that case (e.g. DTRTRS and DNRM2).
    summary = ""
    for paragraph in paragraphs:
        summary = clean_brief(summary + " " + paragraph)
        first_sentence = re.match(r"(.*?[.!?])(?:\s|$)", summary)
        if first_sentence:
            return first_sentence[1]
        if len(summary) > 360:
            break
    return summary


def source_entry(source, name, group, filename):
    """Locate the actual declaration and its own documentation (a file can contain several)."""
    lines = source.splitlines()
    routine = re.compile(rf"\b(?:subroutine|function)\s+{re.escape(name)}\s*\(", re.I)
    for i, line in enumerate(lines):
        declaration = routine.search(line)
        if line.startswith("*") or line.lstrip().startswith("!") or not declaration:
            continue
        previous = next((j for j in range(i - 1, -1, -1)
                         if re.fullmatch(r"\s*end(\s+(subroutine|function)(\s+\w+)?)?\s*", lines[j], re.I)), -1)
        header = "\n".join(lines[previous + 1:i])
        if not re.search(r"[@\\]ingroup\s+" + re.escape(group) + r"\b", header, re.I):
            continue
        record = {"line": i + 1}
        signature = line[declaration.start():]
        for tail in lines[i + 1:]:
            if ")" in signature:
                break
            continuation = tail.lstrip(" &") if filename.lower().endswith(".f90") else tail[6:]
            signature += " " + continuation
        args = signature.split("(", 1)[1].split(")", 1)[0].replace("&", "")
        if all(re.fullmatch(r"\w*", arg.strip()) for arg in args.split(",")):
            record["signature"] = name.upper() + "(" + ", ".join(arg.strip().upper() for arg in args.split(",")) + ")"
        brief = re.search(r"[@\\]brief[ \t]+([^\n]+)", header, re.I)
        summary = clean_brief(brief[1]) if brief else ""
        if len(summary.split()) < 3:
            summary = purpose_summary(header)
        if len(summary.split()) > 2:
            record["summary"] = summary
        return record
    return None


def family_aliases(group, names):
    """Derive generic names only from family labels corroborated by concrete members."""
    stem = group["title"].split(":", 1)[0].lower()
    alternatives = re.fullmatch(r"(\w*)\{([\w,]+)\}(\w*)", stem)
    stems = ([alternatives[1] + a + alternatives[3] for a in alternatives[2].split(",")]
             if alternatives else [stem])
    for family in stems:
        members = [p + family for p in PRECISIONS if p + family in names]
        if len(members) >= 2:
            yield family, members


def build_catalog(archive):
    check_digest(archive, SOURCE_SHA256)
    check_digest(INDEX, INDEX_SHA256)
    with zipfile.ZipFile(INDEX) as snapshot, tarfile.open(archive, mode="r:gz") as tar:
        # Index by Doxygen's source filename plus the program's own \ingroup. Use members
        # in memory to avoid extracting the source package into the website.
        files = defaultdict(list)
        for member in tar.getmembers():
            if not member.isfile():
                continue
            path = PurePosixPath(*PurePosixPath(member.name).parts[1:])
            if path.suffix.lower() in {".f", ".f90"} and "VARIANTS" not in path.parts:
                files[path.name].append((str(path), member))
            elif str(path) == "DOCS/groups-usr.dox":
                dox = tar.extractfile(member).read().decode()
        groups, roots = read_groups(snapshot, dox)
        # The function shards omit namespace members. LA_CONSTANTS is the Fortran
        # module linked on this topic; giving it a routine identity would be misleading.
        group = groups["la_constants"]
        page = snapshot.read(group["url"].removeprefix(NETLIB)).decode()
        module = re.search(r'href="([^"]*/namespacela__constants\.html)">la_constants</a>', page)
        module_file = "SRC/la_constants.f90"
        if not module or module_file not in [path for path, _ in files["la_constants.f90"]]:
            raise ValueError("Missing LA_CONSTANTS module")
        group["resources"] = [{"name": "LA_CONSTANTS", "kind": "Fortran module",
                               "url": urljoin(group["url"], module[1]), "source": module_file}]
        parsed = {}
        # tarfile with gzip transparently seeks by re-decompressing. Read sources in
        # archive order once, then bind them to the Doxygen index by exact source and symbol.
        names = list(documented_functions(snapshot))
        needed = {name for _, _, _, name in names}
        members = sorted((member.offset, path, member) for file in needed for path, member in files[file])
        for _, path, member in members:
            parsed[path] = tar.extractfile(member).read().decode("utf-8")
    routines = {}
    for symbol, group_id, url, filename in names:
        group = groups[group_id]
        hits = []
        for path, _ in files[filename]:
            # These duplicate BLAS utility routines are explicitly excluded by DOCS/Doxyfile.
            if path in {"BLAS/SRC/lsame.f", "BLAS/SRC/xerbla.f", "BLAS/SRC/xerbla_array.f"}:
                continue
            entry = source_entry(parsed[path], symbol, group_id, filename)
            if entry is not None:
                hits.append({"name": symbol.upper(), "url": url, "source": path, **entry})
        if len(hits) != 1 or symbol in routines:
            raise ValueError(f"Ambiguous or missing source for {group_id}/{symbol} ({filename}): {hits}")
        group["routines"].append(symbol)
        routines[symbol] = hits[0]
    for group in groups.values():
        group["routines"].sort()
        for stem, members in family_aliases(group, group["routines"]):
            group["aliases"].extend([stem.upper(), "x" + stem.upper()])
            for symbol in members:
                routines[symbol]["precision"] = PRECISIONS[symbol[0]]
    return {"version": VERSION, "commit": COMMIT, "source_base": SOURCE, "roots": roots,
            "groups": groups, "routines": dict(sorted(routines.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help=f"Source tarball from {TARBALL_URL}")
    parser.add_argument("--check", action="store_true", help="Compare with the checked-in catalog")
    args = parser.parse_args()
    output = HERE / "catalog.json"
    catalog = build_catalog(args.archive)
    text = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if output.read_text() != text:
            raise SystemExit("catalog.json differs from regenerated catalog")
    else:
        output.write_text(text)
    print(f"{len(catalog['groups'])} topics; {len(catalog['routines'])} concrete routines")


if __name__ == "__main__":
    main()
