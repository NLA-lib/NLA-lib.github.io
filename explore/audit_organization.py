"""Check curated placement and evidence scope; write a review inventory for every page.

This checks editorial structure against the selected extraction. It does not verify
that natural-language mathematical statements are equivalent to Lean propositions.
"""
import argparse
from collections import Counter
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from content_pages import Explorer, STATEMENT, authored_refs, visible_results
import theorem_viewer


class SectionLinks(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = set()
        self.feed(path.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        if tag == 'a' and '#' in (attrs.get('href') or ''):
            self.links.add(attrs['href'])


def section_issues(explorer):
    """Check local fragments in the rendered snapshot, including generated links."""
    sections = lru_cache(maxsize=None)(SectionLinks)
    for page in explorer.pages.values():
        path = explorer.site / page.path / 'index.html'
        if not path.exists():
            yield f'{page.key}: missing rendered page'
            continue
        for href in sorted(sections(path).links):
            url = urlsplit(href)
            if not url.fragment or not href.startswith(('#', '/explore/')):
                continue
            target = (explorer.site / unquote(url.path.removeprefix('/explore/')) / 'index.html'
                      if url.path else path)
            if not target.resolve().is_relative_to(explorer.site.resolve()) or not target.is_file():
                yield f'{page.key}: missing target {href}'
            elif unquote(url.fragment) not in sections(target).ids:
                yield f'{page.key}: missing section {href}'


def implementation_review(explorer, page, issues):
    """Audit every available choice, including separate native execution records."""
    declarations = explorer.records['declarations']
    blocks = list(theorem_viewer.BLOCK.finditer(page.body))
    if not blocks:
        issues.append(f'{page.key}: no implementation record')
        return ''
    descriptions = []
    for index, block in enumerate(blocks):
        data = theorem_viewer.theorem_data(block['body'], declarations)
        for model in page.meta['arithmetic_models']:
            key = model['id']
            if not theorem_viewer.model_available(model, declarations):
                continue
            if data.get('models') and key not in data['models']:
                continue
            variant = data.get('models', {}).get(key, {})
            effective = data | variant
            for field in ('input', 'output', 'algorithm', 'algorithm_sources', 'cost', 'operations',
                          'cost_sources', 'storage'):
                if not effective.get(field):
                    issues.append(f"{page.key}/{data['id']}/{key}: missing {field}")
            if not index:
                note = theorem_viewer.model_evidence(data, model, declarations, explorer.legacy_profiles)
                descriptions.append(f"`{key}` ({note or 'routine contract'})")
    return ' Primary models ' + ', '.join(descriptions) + '.' if descriptions else ''


def audit(explorer):
    pages = explorer.pages
    issues, reviews = list(section_issues(explorer)), []
    for page in sorted(pages.values(), key=lambda p: (p.kind, p.meta['title'])):
        meta = page.meta
        if page.kind == 'task':
            groups = meta.get('groups', [])
            if not groups:
                issues.append(f'{page.key}: no task-local groups')
            decision = 'Task-specific groups: ' + '; '.join(g['title'] for g in groups) + '.'
        elif page.kind == 'algorithm':
            if not meta.get('tasks'):
                issues.append(f'{page.key}: unreachable through tasks')
            positions = [f'{t.meta["id"]}/{g["id"]}' for t in pages.values() if t.kind == 'task'
                         for g in t.meta.get('groups', []) if meta['id'] in g['algorithms']]
            children = [p.meta['id'] for p in pages.values() if p.kind == 'implementation' and p.meta['algorithm'] == meta['id']]
            decision = 'One canonical method; placements: ' + ', '.join(positions) + '.'
            decision += ' Implementations: ' + (', '.join(children) if children else 'none curated') + '.'
            if meta.get('uses'):
                decision += ' Components: ' + ', '.join(meta['uses']) + '.'
        elif page.kind == 'analysis':
            decision = f'Mathematical analysis of {meta["algorithm"]} with model-specific application links.'
        elif page.kind == 'implementation':
            decision = f'Execution page under {meta["algorithm"]}; preserves its parent method and arithmetic-specific scope.'
            if meta.get('status') == 'placeholder':
                decision += ' Placeholder; does not establish program availability or correctness.'
            else:
                decision += implementation_review(explorer, page, issues)
        elif page.kind == 'theory':
            decision = 'Reusable theory; '
            decision += 'parents: ' + ', '.join(meta['parents']) + '.' if meta.get('parents') else 'subject hub.'
            if meta.get('module_prefixes'):
                decision += ' Scoped source selectors checked against this extraction.'
            else:
                decision += ' Navigation or authored exposition; no directory-wide theorem import.'
        elif page.kind == 'family':
            decision = 'Shared conceptual reference. Task-local groups own placement and may select a subset of this family.'
        else:
            decision = 'Entry point or reference navigation.'
        for prefix in meta.get('module_prefixes', []):
            if not any(m == prefix or m.startswith(prefix + '.') for m in explorer.records['modules']):
                issues.append(f'{page.key}: unmatched module selector {prefix}')
        results, _ = explorer.selection(page)
        decision += f' Curated status: {explorer.status(page)}.'
        if results:
            decision += f' {len(results)} selected result groups.'
        reviews.append((page, decision))
    return issues, reviews


def report(explorer, reviews):
    counts = Counter(p.kind for p in explorer.pages.values())
    covered = set()
    readable = 0
    implementation_gaps = []
    for page in explorer.pages.values():
        covered.update(visible_results(explorer, page))
        readable += sum(m[1] == 'theorem' for m in STATEMENT.finditer(page.body))
        readable += sum(1 for _ in theorem_viewer.BLOCK.finditer(page.body))
        if page.kind == 'implementation' and explorer.status(page) != 'ready':
            implementation_gaps.append(page)
    unplaced = sorted(explorer.records['results'].keys() - covered)
    lines = ['# Explorer organization audit', '',
             'Scope: every authored page in this checkout; source selectors checked against the selected library snapshot.', '',
             'The checks cover organization, evidence placement and local section links. Natural-language formulas still require mathematical review.', '',
             '## Decisions', '',
             '- Algorithms is a task index. Each task owns its groups, order, descriptions, and method placements.',
             '- A method has one canonical URL. Groups can differ across tasks without cloning its definition, analysis, or implementations.',
             '- Existing global family pages remain conceptual references; they do not impose a taxonomy on every task.',
             '- Composed methods link to shared components. QR factorization and QR eigenvalue iteration have distinct identities.',
             '- Theory hubs navigate to subtopics. Leaf selections avoid collecting all algorithm programs from broad source directories.',
             '- Method result selections exclude relatives and arithmetic-specific implementation results where identified.',
             '- Empty generated sections are omitted.', '',
             '## Existing proof coverage', '',
             f'{len(covered)} of {len(explorer.records["results"])} extracted result groups are connected to curated method or theory pages. All remain available in Library.', '',
             f'{readable} authored theorem blocks present readable statements with extracted Lean evidence; generated CG arithmetic statements are additional. Linked result groups are not counted as newly authored statements.', '',
             '## Inventory', '', ', '.join(f'{n} {kind} pages' for kind, n in sorted(counts.items())) + '.', '']
    for page, decision in reviews:
        relative = Path('..') / '..' / 'content' / page.source.relative_to(explorer.content)
        lines += [f'### {page.meta["title"]} ({page.kind})', '', f'[{page.source.relative_to(explorer.content)}]({relative.as_posix()}) · `{page.url}`', '', decision, '']
    lines += ['## Remaining content work', '',
              f'Implementation outlines or placeholders remaining in this snapshot — {len(implementation_gaps)}.', '']
    lines.extend('- ' + p.meta['algorithm'] + '/' + p.meta['id'] for p in implementation_gaps)
    lines += ['', 'Implementation headlines describe the program, model, resource evidence and numerical hypotheses for each offered variant.', '',
              '### Results still reached only through Library', '', (', '.join('`' + rid + '`' for rid in unplaced) if unplaced else 'None') + '.', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, required=True)
    parser.add_argument('--content', type=Path, default=Path(__file__).parent / 'content')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    explorer = Explorer(args.site, args.content)
    issues, reviews = audit(explorer)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report(explorer, reviews))
    for issue in issues:
        print(issue)
    print(f'Organization audit: {len(reviews)} pages, {len(issues)} issues')
    raise SystemExit(bool(issues))


if __name__ == '__main__':
    main()
