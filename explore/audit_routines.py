"""Cross-check the algorithm catalog against an exported Lean declaration index."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from content_pages import STATEMENT, load_pages

ROOT = Path(__file__).resolve().parent


def report(data, pages):
    results = defaultdict(list)
    theorems = {d["name"] for d in data["decls"] if d["kind"] == "theorem" and not d.get("sorry")}
    routines = []
    for decl in data['decls']:
        if decl.get('sorry'):
            continue
        for rid in re.findall(r'\bResult: ([a-zA-Z0-9_-]+)', decl.get('doc') or ''):
            results[rid].append(decl['name'])
        if decl['kind'] == 'def' and re.search(r'\b(Routine|ProgramR|Solver)\b', decl['signature']):
            routines.append(decl['name'])
    algorithms = [p for p in pages.values() if p.kind == 'algorithm']
    implementations = defaultdict(list)
    linked = defaultdict(set)
    for p in pages.values():
        if p.kind in {'algorithm', 'analysis'}:
            parent = p.meta['algorithm'] if p.kind == 'analysis' else p.meta['id']
            linked[parent].update(p.meta.get('result_ids', []))
            for prefix in p.meta.get('result_prefixes', []):
                linked[parent].update(rid for rid in results if rid == prefix or rid.startswith(prefix + '-'))
            linked[parent].update(m[3] for m in STATEMENT.finditer(p.body) if m[2] == 'result')
        if p.kind == 'implementation' and p.meta.get('status') == 'ready':
            certificate = p.meta.get('requires_certificate')
            if not certificate or certificate in theorems:
                implementations[p.meta['algorithm']].append(p.meta['id'])
    missing = []
    for page in algorithms:
        key = page.meta['id']
        if implementations[key]:
            continue
        ids = sorted(rid for rid in linked[key] if results[rid])
        evidence = results[ids[0]][0] if ids else ''
        missing.append((key, len(ids), evidence))
    snapshot = (data.get('commit') or 'unversioned')[:10] if not data.get('dirty') else 'working tree'
    lines = ['# Algorithm implementation coverage', '',
             f"Library snapshot `{snapshot}` contains {len(data['decls']):,} exported declarations. "
             f"Of {len(algorithms)} Explorer algorithms, {len(algorithms)-len(missing)} have a ready implementation "
             f"and {len(missing)} do not. Of those gaps, {sum(bool(x[1]) for x in missing)} have at least one "
             'linked result in the export.', '',
             'A gap means the catalog has no ready implementation page with its required certificate available. '
             'A result can be a bound, an existence theorem or a component. Check its scope before choosing a routine. '
             'Counts use distinct result IDs selected or quoted on the algorithm and its own analyses. '
             'A blank result count means the catalog supplies no matching result ID.', '',
             '| Algorithm | Result groups | Example Lean declaration |', '| --- | ---: | --- |']
    for key, count, evidence in sorted(missing):
        lines.append(f'| [{key}](../../content/algorithms/{key}/index.md) | {count or "—"} | '
                     + (f'`{evidence}`' if evidence else '—') + ' |')
    lines += ['', '## Reproduction', '',
              'Run `python3 audit_routines.py path/to/explore-data.json` from the Explorer directory. '
              'The optional `--inventory FILE` writes the names of definitions whose signatures mention '
              '`Routine`, `ProgramR` or `Solver` for manual review. Helpers and specializations can appear in that '
              'list, and type aliases can obscure other definitions. The page counts use authored metadata.']
    return '\n'.join(lines) + '\n', sorted(routines)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--inventory', type=Path)
    args = parser.parse_args()
    text, names = report(json.loads(args.data.read_text()), load_pages(ROOT / 'content'))
    if args.inventory:
        args.inventory.write_text('\n'.join(names) + '\n')
    print(text, end='')
