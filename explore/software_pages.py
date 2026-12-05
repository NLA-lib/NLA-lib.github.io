"""Render the versioned upstream topic tree and join Lean evidence by concrete source."""
from collections import defaultdict
from functools import cached_property
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import quote

BASE = '/explore/'
DATA = Path(__file__).with_name('software_data')
PACKAGES = {
    'lapack_top': ('lapack', 'LAPACK', 'Linear systems, least squares, eigenproblems, and matrix factorizations.'),
    'blas_top': ('blas', 'BLAS', 'Vector, matrix–vector, and matrix–matrix operations.'),
}


def link(url, text):
    return f'<a href="{escape(url, quote=True)}">{escape(text)}</a>'


def url(path):
    return BASE + path + '/'


def count(n, singular, plural=None):
    return f'{n:,} {singular if n == 1 else plural or singular + "s"}'


def search_form():
    return ('<form class="software-search" action="/explore/search/" role="search" aria-label="Software catalog">'
            '<label for="software-query">Search LAPACK and BLAS</label><div class="search-line">'
            '<input type="search" id="software-query" name="q" required placeholder="Family or routine name">'
            '<input type="hidden" name="kind" value="software"><button>Search</button></div></form>')


def coverage_control(path, checked):
    choices = [('All entries', path, not checked), ('With checked evidence', path + '/checked', checked)]
    return ('<nav class="software-coverage" aria-label="Evidence filter">' +
            ''.join('<a href="' + url(target) + '"' + (' aria-current="page"' if current else '') +
                    '>' + label + '</a>' for label, target, current in choices) + '</nav>')


def breadcrumbs(items):
    return ('<nav class="software-crumbs" aria-label="Breadcrumb"><ol>' +
            ''.join('<li>' + link(url(path), title) + '</li>' for title, path in items) + '</ol></nav>')


class SoftwareCatalog:
    def __init__(self, catalog, evidence):
        self.catalog = catalog
        self.groups = catalog['groups']
        self.routines = catalog['routines']
        self.snapshot = evidence['snapshot']
        self.evidence = evidence['variants']
        self.ancestors = {}
        self.parents = defaultdict(list)
        self.homes = defaultdict(list)
        self.group_members = {}
        self.symbol_ids = {routine['name'].casefold(): rid for rid, routine in self.routines.items()}

        def walk(root, gid, trail):
            if gid in trail:
                raise ValueError(f'Cycle in software topic hierarchy: {trail} → {gid}')
            if (root, gid) in self.ancestors:
                return
            self.ancestors[root, gid] = trail
            group = self.groups[gid]
            for rid in group['routines']:
                self.homes[root, rid].append(gid)
            for child in group['children']:
                self.parents[root, child].append(gid)
                walk(root, child, (*trail, gid))
            below = set(group['routines'])
            for child in group['children']:
                below.update(self.group_members[child])
            self.group_members[gid] = below

        for root in catalog['roots']:
            walk(root, root, ())

        self.checked_ids = set()
        for symbol, record in self.evidence.items():
            rid = self.symbol_ids.get(symbol.casefold())
            if rid is None or self.source(rid) != record['source_url']:
                raise ValueError(f'Evidence does not match the pinned source for {symbol}')
            self.checked_ids.add(rid)

    @classmethod
    def load(cls):
        return cls(json.loads((DATA / 'catalog.json').read_text()),
                   json.loads((DATA / 'evidence.json').read_text()))

    def title(self, gid):
        if gid in PACKAGES:
            return PACKAGES[gid][1]
        group = self.groups[gid]
        title = group['title']
        if group['kind'] == 'family':
            generic = [a for a in group['aliases'] if a.startswith('x')]
            # Some Netlib groups also contain mixed-precision or differently named
            # routines. A generic heading must account for every listed member.
            covered = {prefix + name[1:].lower() for name in generic for prefix in 'sdcz'}
            if generic and all(self.routines[r]['name'].lower() in covered for r in group['routines']):
                return ' / '.join(generic)
            label = title.partition(': ')[0]
            if re.fullmatch(r'[a-z][a-z0-9_]*', label):
                return label.upper()
        return title

    def group_description(self, gid):
        group = self.groups[gid]
        _, _, description = group['title'].partition(': ')
        return description if group['kind'] == 'family' and self.title(gid) != group['title'] else ''

    def group_path(self, root, gid):
        package = 'software/' + PACKAGES[root][0]
        return package if gid == root else package + '/' + gid

    def routine_path(self, root, rid):
        return self.group_path(root, self.homes[root, rid][0]) + '/' + rid

    def source(self, rid):
        path = self.routines[rid].get('source')
        return self.catalog['source_base'] + quote(path, safe='/') if path else None

    @cached_property
    def routine_refs(self):
        refs = defaultdict(list)
        for symbol, record in self.evidence.items():
            for target in record['links']:
                refs[target['variant'].casefold()].append((symbol, target['role']))
        return refs

    def symbol_link(self, symbol, root):
        rid = self.symbol_ids.get(symbol.casefold())
        for package in dict.fromkeys([root, *self.catalog['roots']]):
            if (package, rid) in self.homes:
                return link(url(self.routine_path(package, rid)), symbol)
        return escape(symbol)

    def breadcrumb(self, root, gid, include_self=False, checked=False):
        trail = self.ancestors[root, gid]
        if include_self:
            trail = (*trail, gid)
        return breadcrumbs([('Software', 'software' + ('/checked' if checked else ''))] +
                           [(self.title(t), self.group_path(root, t) + ('/checked' if checked else '')) for t in trail])

    def home(self, checked=False):
        body = '<p>Browse the topic hierarchy from Reference LAPACK ' + escape(self.catalog['version']) + '.</p>'
        body += search_form() + coverage_control('software', checked)
        for root in self.catalog['roots']:
            ids = self.group_members[root]
            checked_count = len(ids & self.checked_ids)
            if checked and not checked_count:
                continue
            _, title, description = PACKAGES[root]
            destination = self.group_path(root, root) + ('/checked' if checked else '')
            body += ('<a class="explorer-card explorer-link-card" href="' + url(destination) + '">'
                     '<h2 class="explorer-card-title">' + title + '</h2><p>' + description + '</p>'
                     '<p class="explorer-card-note">' + count(len(ids), 'routine') + ' · ' +
                     f'{checked_count} with checked evidence</p></a>')
        body += '<p class="software-meta">' + link(BASE + 'api/v1/software/LAPACK-LICENSE.txt', 'Upstream license') + '</p>'
        return body

    def row(self, href, title, meta=''):
        return ('<li><a href="' + escape(href, quote=True) + '"><span>' + escape(title) + '</span>' +
                ('<small>' + escape(meta) + '</small>' if meta else '') + '</a></li>')

    def group(self, root, gid, checked=False):
        group = self.groups[gid]
        path = self.group_path(root, gid)
        ids = self.group_members[gid]
        with_evidence = ids & self.checked_ids
        metadata = [f'Reference LAPACK {escape(self.catalog["version"])}', link(group['url'], 'Netlib documentation')]
        body = '<p class="software-meta">' + ' · '.join(metadata) + '</p>'
        description = self.group_description(gid)
        if description:
            body += '<p>' + escape(description[:1].upper() + description[1:]) + '</p>'
        if root == gid:
            if root == 'blas_top':
                body += ('<p>BLAS specifies interfaces for vector and matrix operations. The routines below come from '
                         'the Reference BLAS implementation distributed with LAPACK. '
                         + link('https://netlib.org/blas/', 'BLAS documentation') + '</p>'
                         '<p>NLAlib also defines its own kernels, such as its ' +
                         link(self.snapshot['repository'] + '/blob/' + self.snapshot['commit'] +
                              '/NLAlib/Ops/Blas/Dot.lean#L103-L108', 'dot-product routine') +
                         '. Imported LAPACK routines call BLAS through contracts. For example, the ' +
                         self.symbol_link('DGETRS', root) + ' proof uses the memory and accuracy guarantees of ' +
                         self.symbol_link('DTRSM', root) + '.</p>')
            else:
                body += '<p>' + PACKAGES[root][2] + '</p>'
            body += ('<p>A lowercase <code>x</code> stands for the data-type prefix in a routine family. '
                     'Open a source variant to see the actual Fortran routine. ' +
                     link('https://netlib.org/lapack/lug/node24.html', 'LAPACK naming convention') + '</p>' + search_form())
        if with_evidence or root == gid:
            body += coverage_control(path, checked)
        parents = self.parents[root, gid]
        if len(parents) > 1:
            body += '<p>Also listed under ' + ', '.join(
                link(url(self.group_path(root, g)), self.title(g)) for g in parents[1:]) + '.</p>'

        children = group['children']
        child_rows = []
        # Netlib uses empty groups as section dividers among sibling families.
        divider = ''
        for child in children:
            subgroup = self.groups[child]
            if subgroup['kind'] == 'divider' and not subgroup['children'] and not subgroup['routines']:
                divider = '<li class="software-divider">' + link(url(self.group_path(root, child)), self.title(child)) + '</li>'
                if not checked:
                    child_rows.append(divider)
                continue
            subset = self.group_members[child]
            proof_count = len(subset & self.checked_ids)
            if checked and not proof_count:
                continue
            if checked and divider:
                child_rows.append(divider)
                divider = ''
            description = self.group_description(child)
            meta = (description + ' · ' if description else '') + count(len(subset), 'routine')
            if proof_count:
                meta += f' · {proof_count} with checked evidence'
            child_rows.append(self.row(url(self.group_path(root, child) + ('/checked' if checked else '')),
                                       self.title(child), meta))
        if child_rows:
            body += '<h2>Topics</h2><ul class="software-list">' + ''.join(child_rows) + '</ul>'
        rows = []
        for rid in group['routines']:
            if checked and rid not in with_evidence:
                continue
            routine = self.routines[rid]
            status = self.evidence.get(routine['name'].upper())
            kinds = list(dict.fromkeys(c['kind'] for c in status['claims'])) if status else []
            meta = ' · '.join(x for x in [routine.get('precision'), *kinds] if x)
            rows.append(self.row(url(self.routine_path(root, rid)), routine['name'], meta))
        if rows:
            label = 'Source variants' if group['kind'] == 'family' else 'Routines'
            body += f'<h2>{label}</h2>'
            if with_evidence and group['kind'] == 'family':
                body += '<p>Each proof record names its source variant and the arithmetic assumptions of its theorem.</p>'
            body += '<ul class="software-list">' + ''.join(rows) + '</ul>'
        resources = group.get('resources', [])
        if resources and not checked:
            body += '<h2>Module documentation</h2><ul>' + ''.join(
                '<li>' + link(item['url'], item['name']) + ' · ' +
                link(self.catalog['source_base'] + quote(item['source'], safe='/'), 'Pinned source') + '</li>'
                for item in resources) + '</ul>'
        if not rows and not child_rows and not resources:
            if checked:
                body += '<p>No checked evidence is recorded for this topic.</p>'
            elif group['kind'] == 'divider':
                body += '<p>This is a section heading in the upstream topic list.</p>'
            else:
                body += '<p>The upstream topic lists no routines in this release.</p>'
        return body

    def proof(self, evidence, root):
        body = '<h2 id="evidence">NLAlib evidence</h2>'
        snap = self.snapshot
        commit_url = snap['repository'] + '/commit/' + snap['commit']
        for claim in evidence['claims']:
            source_url = snap['repository'] + '/blob/' + snap['commit'] + '/' + quote(claim['file']) + '#L' + str(claim['line'])
            source_label = claim['file'] + ':' + str(claim['line'])
            body += ('<section class="explorer-card software-claim"><p class="explorer-card-note">' +
                     escape(claim['kind']) + '</p><h3 class="explorer-card-title">' + escape(claim['title']) +
                     '</h3><p>' + escape(claim['statement']) + '</p><p><strong>Assumptions.</strong> ' +
                     escape(claim['assumptions']) + '</p><details><summary>Lean statement</summary><p><code>' +
                     escape(claim['theorem']) + '</code></p><pre><code>' + escape(claim['signature']) +
                     '</code></pre><p class="source-label">' + link(source_url, source_label) +
                     '<br>File SHA-256 <code>' + escape(claim['file_sha256']) + '</code></p></details></section>')
        body += ('<h3>Source import and checked round trip</h3><p>Imported as <code>' + escape(evidence['declaration']) +
                 '</code>. ' + escape(snap['translation']) + '</p><p>' + escape(snap['binary']) +
                 '</p><details class="software-provenance"><summary>Proof and import provenance</summary>'
                 '<dl><dt>Proof source revision</dt><dd>' + link(commit_url, snap['commit']) +
                 '</dd><dt>Parser and importer</dt><dd>' +
                 escape(evidence['parser']) + ' · importer ' + escape(str(evidence['importer_version'])) +
                 '</dd><dt>Fortran source SHA-256</dt><dd><code>' + escape(evidence['source_sha256']) +
                 '</code></dd><dt>Generated Lean SHA-256</dt><dd><code>' + escape(evidence['generated_sha256']) +
                 '</code></dd></dl></details>')
        if evidence['links']:
            body += '<h3>Related routines</h3><ul>' + ''.join(
                '<li>' + self.symbol_link(item['variant'], root) + ' · ' + escape(item['role']) + '</li>'
                for item in evidence['links']) + '</ul>'
        if evidence.get('explorer_links'):
            body += '<h3>Related mathematics</h3><ul>' + ''.join(
                '<li>' + link(item['url'], item['title']) + '</li>' for item in evidence['explorer_links']) + '</ul>'
        return body

    def routine(self, root, rid):
        routine = self.routines[rid]
        metadata = ['Reference LAPACK ' + self.catalog['version']]
        if root == 'blas_top':
            metadata.insert(0, 'BLAS')
        if routine.get('precision'):
            metadata.append(routine['precision'])
        body = '<p class="software-meta">' + ' · '.join(map(escape, metadata)) + '</p>'
        if routine.get('summary'):
            body += '<p>' + escape(routine['summary']) + '</p>'
        if routine.get('signature'):
            body += '<pre><code>' + escape(routine['signature']) + '</code></pre>'
        sources = [link(routine['url'], 'Netlib specification')]
        if self.source(rid):
            source = self.source(rid)
            if routine.get('line'):
                source += '#L' + str(routine['line'])
            sources.append(link(source, 'Pinned source'))
        body += '<p>' + ' · '.join(sources) + '</p>'
        homes = self.homes[root, rid]
        if len(homes) > 1:
            body += '<p>Also listed under ' + ', '.join(link(url(self.group_path(root, g)), self.title(g))
                                                        for g in homes[1:]) + '.</p>'
        evidence = self.evidence.get(routine['name'].upper())
        if evidence:
            body += self.proof(evidence, root)
        else:
            body += '<h2 id="evidence">NLAlib evidence</h2><p>This catalog has no proof record for this source variant.</p>'
        dependents = self.routine_refs[routine['name'].casefold()]
        if dependents and not evidence:
            body += '<h3>Referenced by checked routines</h3><ul>' + ''.join(
                '<li>' + self.symbol_link(symbol, root) + ' · ' + escape(role) + '</li>' for symbol, role in dependents) + '</ul>'
        return body

    def search_entries(self):
        def entry(path, title, summary, aliases):
            return {'id': path.replace('/', ':'), 'kind': 'software', 'title': title, 'url': url(path),
                    'summary': summary, 'aliases': aliases, 'record': BASE + 'api/v1/software/catalog.json',
                    'search_text': summary.lower(), 'admission_reported': False, 'software_page': True}
        for root, gid in self.ancestors:
            group = self.groups[gid]
            if group['kind'] == 'divider':
                continue
            title = self.title(gid)
            ancestors = self.ancestors[root, gid]
            summary = ' · '.join(part for part in (' › '.join(self.title(parent) for parent in ancestors), self.group_description(gid)) if part)
            yield entry(self.group_path(root, gid), title, summary or PACKAGES[root][2], list(dict.fromkeys([title, *group.get('aliases', [])])))
        for root, rid in self.homes:
            routine = self.routines[rid]
            gid = self.homes[root, rid][0]
            title = routine['name']
            summary = ' · '.join(x for x in (PACKAGES[root][1], self.title(gid), routine.get('precision')) if x)
            yield entry(self.routine_path(root, rid), title, summary, [title])

    def render(self, explorer):
        api = explorer.api / 'software'
        api.mkdir(exist_ok=True)
        for filename in ['catalog.json', 'evidence.json', 'LAPACK-LICENSE.txt']:
            shutil.copyfile(DATA / filename, api / filename)
        explorer.write('software/checked', 'Software', self.home(checked=True), 'software')
        for root, gid in self.ancestors:
            path = self.group_path(root, gid)
            explorer.write(path, self.title(gid), self.group(root, gid), 'software', self.breadcrumb(root, gid))
            if self.group_members[gid] & self.checked_ids or gid == root:
                explorer.write(path + '/checked', self.title(gid), self.group(root, gid, True), 'software',
                               self.breadcrumb(root, gid, checked=True))
        for root, rid in self.homes:
            routine = self.routines[rid]
            group = self.homes[root, rid][0]
            explorer.write(self.routine_path(root, rid), routine['name'], self.routine(root, rid), 'software',
                           self.breadcrumb(root, group, include_self=True))
