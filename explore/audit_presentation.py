"""Inventory actual Explorer layouts and compare two built snapshots, without editing content."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from audit_math import RenderedEvidence
from content_pages import BASE

ASSETS = ('cg-pilot.css', 'cg-pilot.js', 'explore.css', 'explore.js', 'css/site.css')


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Presentation(RenderedEvidence):
    """Collect rendered structure, including repeated sections and all selector variants."""

    def __init__(self, path):
        self.headings = []
        self.heading = None
        self.resources = []
        self.models = set()
        self.links = set()
        super().__init__(path)

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        values = dict(attrs)
        classes = (values.get('class') or '').split()
        if tag == 'h2':
            self.heading = []
        if 'theorem-operation-counts' in classes:
            self.resources.append(tag)
        if values.get('data-theorem-model'):
            self.models.add(values['data-theorem-model'])
        if tag == 'a' and values.get('href', '').startswith(BASE):
            self.links.add(values['href'])

    def handle_data(self, data):
        super().handle_data(data)
        if self.heading is not None:
            self.heading.append(data)

    def handle_endtag(self, tag):
        super().handle_endtag(tag)
        if tag == 'h2' and self.heading is not None:
            self.headings.append(' '.join(''.join(self.heading).split()))
            self.heading = None

    def fields(self):
        styles = {'section': 'fixed', 'details': 'disclosure'}
        return {
            'headings': self.headings,
            'work_sections': [styles.get(tag, tag) for tag in self.resources],
            'rendered_model_ids': sorted(self.models),
            'preformatted_text': digest(json.dumps(sorted(self.signatures)).encode()),
            'internal_links': digest(json.dumps(sorted(self.links)).encode()),
        }


def snapshot(site):
    registry = json.loads((site / 'api/v1/editorial-pages.json').read_text())
    if registry['schema_version'] != 1:
        raise ValueError('Unknown editorial page schema')
    pages = {}
    for entry in registry['pages']:
        if entry['kind'] not in {'algorithm', 'implementation', 'algorithm-theory'}:
            continue
        url = entry['url']
        relative = unquote(urlsplit(url).path.removeprefix(BASE))
        path = site / relative / 'index.html'
        if not url.startswith(BASE) or not path.resolve().is_relative_to(site.resolve()):
            raise ValueError(f'Invalid Explorer route: {url}')
        key = entry.get('uid') or url
        if key in pages:
            raise ValueError(f'Duplicate page identity: {key}')
        if not path.is_file():
            raise FileNotFoundError(path)
        pages[key] = {k: entry[k] for k in ('kind', 'url', 'status', 'source',
                                            'source_sha256', 'resolved_body_sha256')}
        pages[key]['algorithm'] = entry.get('algorithm')
        pages[key].update(Presentation(path).fields())
    return {'version': 1, 'pages': pages,
            'assets': {name: digest((site / name).read_bytes()) for name in ASSETS
                       if (site / name).is_file()}}


def changes(before, after):
    if before['version'] != after['version']:
        raise ValueError('Presentation versions differ. Rebuild both snapshots with this tool.')
    for name in sorted(before['assets'].keys() | after['assets'].keys()):
        if before['assets'].get(name) != after['assets'].get(name):
            yield f'Shared asset changed  {name}'
    old, new = before['pages'], after['pages']
    for key in sorted(old.keys() | new.keys()):
        if key not in old:
            yield f"Added  {new[key]['url']}"
        elif key not in new:
            yield f"Removed  {old[key]['url']}"
        else:
            fields = [k for k in new[key] if old[key].get(k) != new[key][k]]
            if fields:
                yield f"{new[key]['url']}  {', '.join(fields)}"


def review_candidates(report):
    families = {}
    for page in sorted(report['pages'].values(), key=lambda p: p['url']):
        if page['kind'] != 'implementation':
            continue
        for title, count in Counter(page['headings']).items():
            if title and count > 1:
                yield f"Repeated heading  {page['url']}  {title} ({count})"
        if page['algorithm']:
            families.setdefault(page['algorithm'], []).append(page)
    for pages in families.values():
        if any(p['status'] == 'ready' for p in pages):
            for page in pages:
                if page['status'] == 'placeholder':
                    yield f"Placeholder with ready sibling  {page['url']}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, required=True, help='Built Explorer root')
    parser.add_argument('--save', type=Path, help='Write a review snapshot outside the site')
    parser.add_argument('--compare', type=Path, help='Compare against a saved snapshot')
    parser.add_argument('--review', action='store_true',
                        help='List repeated headings and placeholders with ready siblings')
    args = parser.parse_args()
    report = snapshot(args.site)
    layout = Counter()
    for page in report['pages'].values():
        if page['kind'] == 'implementation':
            layout[tuple(sorted(set(page['work_sections'])))] += 1
    for fields, count in sorted(layout.items()):
        print(f"{count:3} implementation pages with {', '.join(fields) or 'no'} work sections")
    if args.review:
        for candidate in review_candidates(report):
            print(candidate)
    if args.compare:
        print(*changes(json.loads(args.compare.read_text()), report), sep='\n')
    if args.save:
        if args.save.resolve().is_relative_to(args.site.resolve()):
            parser.error('Save the review snapshot outside the built site')
        with args.save.open('x') as out:
            json.dump(report, out, indent=2, sort_keys=True)
            out.write('\n')


if __name__ == '__main__':
    main()
