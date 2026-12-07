"""Render the versioned upstream topic tree and join Lean evidence by concrete source."""
from collections import defaultdict
from functools import cached_property
from html import escape
import json
from pathlib import Path
import re
import shlex
import shutil
from urllib.parse import quote

import yaml

from cg_presentation import pseudocode_html
from content_pages import Page, markdown
from library import write_redirect
from models import model_title
from statement_sources import STATEMENT
import theorem_viewer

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


def claim_anchor(claim):
    return 'proof-' + claim['theorem'].split('.')[-1]


def search_form():
    return ('<form class="software-search" action="/explore/search/" role="search" aria-label="Software catalog">'
            '<label for="software-query">Search LAPACK and BLAS</label><div class="search-line">'
            '<input type="search" id="software-query" name="q" required placeholder="Family, routine or Lean declaration">'
            '<input type="hidden" name="kind" value="software"><button>Search</button></div></form>')


def coverage_control(path, checked):
    choices = [('All entries', path, not checked), ('With source-variant proofs', path + '/checked', checked)]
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
        self.implementations = evidence['implementations']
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

    def bind_statements(self, shared, render):
        """Join checked declarations to the same editable statements used by algorithm pages."""
        self.pins = {}
        self.resource_pins = {}
        self.statement_items = {}
        self.statement_titles = {}
        self.statement_contexts = defaultdict(dict)
        self.render_overview = render
        axioms = json.loads((DATA / 'software_axioms.json').read_text())
        audited = {(revision, name) for revision, entries in axioms.items() for name in entries}
        registered = set()

        def register(name, source, revision, path, page_title, *, resource=False):
            dependencies = axioms.get(revision, {}).get(name)
            if dependencies is None or set(dependencies) - {'propext', 'Classical.choice', 'Quot.sound'}:
                raise ValueError(f'Missing or untrusted Lean axiom audit for {name} at {revision}')
            registered.add((revision, name))
            declaration = dict(id=name, kind='theorem', module=source['file'][:-5].replace('/', '.'),
                               signature=source['signature'], results=[], axioms=dependencies,
                               source=dict(path=source['file'], line=source['line'], sha256=source['file_sha256'],
                                           revision=revision, url=self.source_url(source, revision)))
            registry, other = (self.resource_pins, self.pins) if resource else (self.pins, self.resource_pins)
            if other.get(name, declaration) != declaration or registry.setdefault(name, declaration) != declaration:
                raise ValueError(f'Conflicting pinned declarations for {name}')
            if not resource:
                self.statement_contexts[name][url(path)] = page_title
        for symbol, record in self.evidence.items():
            rid = self.symbol_ids[symbol.casefold()]
            gid = self.homes['lapack_top', rid][0]
            path = self.implementation_path('lapack_top', gid, record)
            for claim in record['claims']:
                register(claim['theorem'], claim, self.snapshot['commit'], path, record['program']['title'])
        for gid, record in self.implementations['families'].items():
            path = self.implementation_path('blas_top', gid, record)
            revision = record.get('commit', self.implementations['commit'])
            for source in record['sources']:
                if 'signature' in source:
                    register(source['name'], source, revision, path, record['program']['title'],
                             resource=source['role'] in {'cost', 'memory'})
        if registered != audited:
            raise ValueError(f'Stale Software axiom records: {sorted(audited - registered)}')
        for item in shared.values():
            match = STATEMENT.fullmatch(item.block)
            if match[2] == 'decl' and match[3] in self.pins:
                name = match[3]
                if match[1] != 'theorem':
                    raise ValueError(f'{name} must be linked to a theorem statement')
                if name in self.statement_items:
                    raise ValueError(f'Multiple authored statements for software theorem {name}')
                self.statement_items[name] = item
                self.statement_titles[name] = dict(t.split('=', 1) for t in shlex.split(match[4]))['name']
        missing = self.pins.keys() - self.statement_items.keys()
        if missing:
            raise ValueError(f'Missing authored software theorem statements: {sorted(missing)}')
        self.pages_by_statement = {self.statement_items[name].uid: pages
                                   for name, pages in self.statement_contexts.items()}

    def theorem_url(self, name):
        return BASE + 'statements/' + self.statement_items[name].uid + '/'

    def theorem_link(self, name):
        return link(self.theorem_url(name), self.statement_titles[name])

    def theorem_box(self, name, bookmark):
        item = self.statement_items[name]
        return '<div id="' + escape(bookmark, quote=True) + '">' + self.render_overview(STATEMENT.fullmatch(item.block)) + '</div>'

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

    def source_link(self, rid):
        target = self.source(rid)
        if not target:
            return ''
        routine = self.routines[rid]
        if routine.get('line'):
            target += '#L' + str(routine['line'])
        label = 'Fortran source' if routine['source'].lower().endswith(('.f', '.f90')) else 'Upstream source'
        return link(target, label)

    @cached_property
    def routine_refs(self):
        refs = defaultdict(list)
        for symbol, record in self.evidence.items():
            for target in record['links']:
                refs[target['variant'].casefold()].append((symbol, target))
        return refs

    def source_url(self, record, commit=None):
        snap = self.snapshot
        return f"{snap['repository']}/blob/{commit or snap['commit']}/{quote(record['file'])}#L{record['line']}"

    def lean_link(self, record, label, commit=None):
        return link(self.source_url(record, commit), label)

    def implementation_path(self, root, gid, record):
        return self.group_path(root, gid) + '/implementations/' + record['program']['slug']

    def program_models(self, record):
        # The row swaps and singular-return branch have storage and control-flow
        # guarantees, independent of a scalar rounding model.
        if record['program']['slug'] in {'xlaswp', 'xtrtrs'}:
            return {'storage': 'Storage and control flow'}
        return {key: model_title(key) for key in ('exact', 'standard')}

    def implementation_card(self, root, gid, record, summary):
        title = record['program']['title']
        destination = url(self.implementation_path(root, gid, record))
        return ('<a class="explorer-card explorer-link-card" href="' + destination + '">'
                '<h3 class="explorer-card-title">' + escape(title) + '</h3><p>' + escape(summary) +
                '</p><p class="explorer-card-note">' + ' · '.join(self.program_models(record).values()) + '</p></a>')

    def implementation_section(self, families):
        cards = []
        for gid in families:
            impl = self.implementations['families'][gid]
            summary = impl['program']['algorithm'][0]
            cards.append('<section id="implementation-' + gid + '">' +
                         self.implementation_card('blas_top', gid, impl, summary) + '</section>')
        return '<h2 id="nlalib-implementations">NLAlib implementations</h2>' + ''.join(cards) if cards else ''

    @cached_property
    def headlines(self):
        path = DATA / 'implementation_theorems.yaml'
        data = yaml.safe_load(path.read_text())
        unknown = data.keys() - (self.evidence.keys() | self.implementations['families'].keys())
        if unknown:
            raise ValueError(f'{path}: unknown Software implementations {sorted(unknown)}')
        return data

    def headline(self, key, record):
        configuration = self.headlines.get(key)
        if configuration is None:
            return '<h2>Algorithm</h2>' + pseudocode_html([('', record['program']['algorithm'])])
        data = dict(configuration)
        data['models'] = {lane: dict(fields) for lane, fields in configuration.get('models', {}).items()}
        models = self.program_models(record)
        if 'claims' in record:
            program_name, source = record['declaration'], record['lean_source']
            revision = self.snapshot['commit']
            roles = {claim['theorem']: 'accuracy' if claim['kind'] == 'Rounded guarantee' else 'exact'
                     for claim in record['claims']}
            primary = set(roles)
        else:
            source = next(s for s in record['sources'] if s['role'] == 'program')
            program_name = source['name']
            revision = record.get('commit', self.implementations['commit'])
            roles = {s['name']: s['role'] for s in record['sources'] if 'signature' in s}
            primary = {name for name, role in roles.items() if role in {'accuracy', 'exact'}}

        # The headline refers only to guarantees of this program in each lane.
        # The conditional caller certificates have their own context under Used by.
        variants = data['models']
        if not variants or not variants.keys() <= models.keys():
            raise ValueError(f'{key}: unknown or empty headline model selection {sorted(variants)}')
        for model, variant in variants.items():
            allowed = {'cost', 'memory', 'storage', 'accuracy' if model == 'standard' else 'exact'}
            names = []
            for ref in [*data.get('sources', []), *variant.get('sources', [])]:
                kind, _, name = ref.partition(':')
                if kind != 'decl' or roles.get(name) not in allowed:
                    raise ValueError(f'{key}/{model}: unsupported source for this program and model: {ref}')
                if name in primary and name not in names:
                    names.append(name)
            if not names:
                raise ValueError(f'{key}/{model}: missing a primary theorem of this program in this model')
            links = [f'[{self.statement_titles[name]}]({self.theorem_url(name)})' for name in names]
            variant['accuracy'] = variant.get('accuracy', '') + '\n\n' + ' · '.join(links)

        if 'algorithm' not in data:
            data['algorithm'] = '\n'.join(f'{i}. {step}' for i, step in enumerate(record['program']['algorithm'], 1))
        for fields in [data, *variants.values()]:
            if not set(fields.get('algorithm_sources', [])) <= {'decl:' + program_name}:
                raise ValueError(f'{key}: implementation source must identify the pinned program')
        data.setdefault('algorithm_sources', ['decl:' + program_name])
        page = Page(source=DATA / 'implementation_theorems.yaml',
                    meta={'kind': 'implementation', 'arithmetic_models': [
                        {'id': lane, 'title': title} for lane, title in models.items()]}, body='')

        def evidence(ref):
            if ref == 'decl:' + program_name:
                return {'id': program_name}, self.lean_link(source, program_name, revision)
            kind, _, name = ref.partition(':')
            pin = self.pins.get(name) or self.resource_pins.get(name)
            if kind != 'decl' or pin is None:
                raise ValueError(f'{key}: unknown pinned Lean source {ref}')
            body = '<pre><code>' + escape(pin['signature']) + '</code></pre><p>' + link(pin['source']['url'], 'Full source on GitHub')
            if name in self.statement_items:
                body += ' · ' + self.theorem_link(name)
            return pin, body + '</p>'

        body = yaml.safe_dump(data, allow_unicode=True, sort_keys=False)
        rendered, _, _ = theorem_viewer.render(body, page, markdown, evidence, primary=True)
        # Old links to the page-wide selector still land on the theorem. A named
        # anchor avoids registering a second JavaScript picker with that ID.
        return ('<a name="computation-model"></a>' if len(models) > 1 else '') + rendered

    def implementation_intro(self, root, gid, key, record, program_link):
        return ('<p class="eyebrow">Implementation of ' + link(url(self.group_path(root, gid)), self.title(gid)) +
                '</p><p>' + program_link + '</p>' + self.headline(key, record))

    def blas_implementation(self, gid):
        impl = self.implementations['families'][gid]
        revision = impl.get('commit', self.implementations['commit'])
        refs = defaultdict(list)
        for source in impl['sources']:
            bookmark = 'lean-' + source['name'].split('.')[-1]
            if source['name'] in self.statement_items:
                content = self.theorem_box(source['name'], bookmark)
            else:
                content = '<p id="' + bookmark + '">' + self.lean_link(source, source['label'], revision) + '</p>'
            refs[source['role']].append(content)
        program = next(s for s in impl['sources'] if s['role'] == 'program')
        body = self.implementation_intro('blas_top', gid, gid, impl, self.lean_link(program, program['label'], revision))
        # Leave historic statement fragments and the editable cards outside the
        # viewer’s hidden model panels so a bare bookmark always reaches its proof.
        body += '<h2>Supporting statements</h2>'
        for role, title in [('storage', 'Operations and storage'), ('cost', 'Operation counts'), ('memory', 'Memory'),
                            ('exact', model_title('exact')), ('accuracy', model_title('standard'))]:
            if refs[role]:
                body += '<h3>' + escape(title) + '</h3>' + ''.join(refs[role])
        caller = impl['caller']
        body += '<h2>Used by</h2><p>' + link(caller['url'], caller['title']) + '</p>'
        body += '<h3>Standard floating-point model</h3>' + ''.join(refs['caller'])
        return body

    def imported_implementation(self, root, gid, rid):
        symbol = self.routines[rid]['name']
        record = self.evidence[symbol]
        body = self.implementation_intro(root, gid, symbol, record, self.lean_link(record['lean_source'], 'Generated Lean routine'))
        models = self.program_models(record)
        structural = 'storage' in models
        body += ('<h2>Source and import record</h2><pre><code>' + escape(self.routines[rid]['signature']) +
                 '</code></pre><p>' + link(url(self.routine_path(root, rid)), symbol + ' source and import record') +
                 ' · ' + self.source_link(rid) + '</p>')
        body += '<h2>Supporting statements</h2>'
        for key, title in models.items():
            claims = [c for c in record['claims'] if structural or (key == 'standard') == (c['kind'] == 'Rounded guarantee')]
            body += '<h3>' + escape(title) + '</h3>' + ''.join(self.theorem_box(c['theorem'], claim_anchor(c)) for c in claims)
        if record['links']:
            body += '<h2>Related source routines</h2><ul>' + ''.join('<li>' + self.symbol_link(item['variant'], root) +
                    ' · ' + escape(item['role']) + '</li>' for item in record['links']) + '</ul>'
        return body

    def proof_list(self, root, symbols):
        rows = []
        for symbol in symbols:
            record = self.evidence[symbol]
            rid = self.symbol_ids[symbol.casefold()]
            gid = self.homes[root, rid][0]
            family = link(url(self.group_path(root, gid)), self.title(gid))
            results = ''.join('<li>' + self.theorem_link(c['theorem']) + '</li>' for c in record['claims'])
            rows.append('<li>' + family + '<ul>' + results + '</ul></li>')
        if not rows:
            return ''
        return ('<h2>Lean proofs</h2><p>Open a theorem for its hypotheses, conclusion, and verified Lean declaration.</p>'
                '<ul>' + ''.join(rows) + '</ul>')

    def result_links(self, record):
        rows = []
        for claim in record['claims']:
            anchor = claim_anchor(claim)
            rows.append('<li id="' + anchor + '">' + self.theorem_link(claim['theorem']) + '</li>')
        return '<ul>' + ''.join(rows) + '</ul>'

    def caller_proofs(self, root, members):
        rows = []
        for rid in members:
            for symbol, use in self.routine_refs.get(self.routines[rid]['name'].casefold(), []):
                if not use.get('caller_theorem'):
                    continue
                claim = next(c for c in self.evidence[symbol]['claims'] if c['theorem'] == use['caller_theorem'])
                contracts = ', '.join(self.lean_link(contract, contract['title']) for contract in use['contracts'])
                source_id = self.symbol_ids[symbol.casefold()]
                group = self.homes['lapack_top', source_id][0]
                family = link(url(self.group_path('lapack_top', group)), self.title(group))
                rows.append('<li>The ' + family + ' theorem assumes ' +
                            self.symbol_link(use['variant'], root) + ' satisfies the linked contracts. ' +
                            self.theorem_link(claim['theorem']) + ' · ' + contracts + '.</li>')
        if not rows:
            return ''
        return '<h2>Contracts used by LAPACK callers</h2><ul>' + ''.join(rows) + '</ul>'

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
                     f'{checked_count} with source-variant proofs</p></a>')
        body += '<p class="software-meta">' + link(BASE + 'api/v1/software/LAPACK-LICENSE.txt', 'Upstream license') + '</p>'
        body += self.proof_list('lapack_top', self.evidence)
        return body

    def row(self, href, title, meta='', source='', anchor=''):
        attrs = ' class="software-variant"' if source else ''
        if anchor:
            attrs += ' id="' + escape(anchor, quote=True) + '"'
        return ('<li' + attrs + '><a href="' +
                escape(href, quote=True) + '"><span>' + escape(title) + '</span>' +
                ('<small>' + escape(meta) + '</small>' if meta else '') + '</a>' + source + '</li>')

    def topic_rows(self, root, gid, checked, directory=False):
        child_rows = []
        # Netlib uses empty groups as section dividers among sibling families.
        divider = ''
        for child in self.groups[gid]['children']:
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
                meta += f' · {proof_count} with source-variant proofs'
            # Older package bookmarks identify a program. Their anchors now sit
            # on the corresponding family entry in the full BLAS directory.
            anchor = 'implementation-' + child if directory and child in self.implementations['families'] else ''
            child_rows.append(self.row(url(self.group_path(root, child) + ('/checked' if checked else '')),
                                       self.title(child), meta, anchor=anchor))
        return child_rows

    def blas_directory(self, checked):
        root = 'blas_top'
        path = self.group_path(root, root)
        body = ('<p id="nlalib-implementations">Choose a function family to see its source variants '
                'and available NLAlib implementations.</p>')
        sections = []
        for level in self.groups[root]['children']:
            rows = self.topic_rows(root, level, checked, directory=True)
            if rows:
                level_path = self.group_path(root, level) + ('/checked' if checked else '')
                sections += ['<h2>' + link(url(level_path), self.title(level)) + '</h2>',
                             '<ul class="software-list">' + ''.join(rows) + '</ul>']
        body += ''.join(sections) or '<p>No Reference BLAS source variant has a recorded proof.</p>'
        body += coverage_control(path, checked) + search_form()
        body += ('<p>BLAS specifies interfaces for vector and matrix operations. The source variants come '
                 'from Reference BLAS in LAPACK ' + escape(self.catalog['version']) + '. A lowercase '
                 '<code>x</code> stands for a data-type prefix. Imported LAPACK routines call BLAS '
                 'through contracts.</p><p class="software-meta">' +
                 link(self.groups[root]['url'], 'Netlib routine directory') + ' · ' +
                 link('https://netlib.org/blas/', 'BLAS documentation') + '</p>')
        return body

    def group(self, root, gid, checked=False):
        if root == gid == 'blas_top':
            return self.blas_directory(checked)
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
            body += '<p>' + PACKAGES[root][2] + '</p>'
            body += ('<p>A lowercase <code>x</code> stands for the data-type prefix in a routine family. '
                     'Open a source variant to see the actual Fortran routine. ' +
                     link('https://netlib.org/lapack/lug/node24.html', 'LAPACK naming convention') + '</p>' + search_form())
        if with_evidence or root == gid:
            body += coverage_control(path, checked)
        if root == 'blas_top' and gid in self.implementations['families']:
            body += self.implementation_section([gid])
        symbols = [symbol for symbol in self.evidence if self.symbol_ids[symbol.casefold()] in with_evidence]
        if group['kind'] == 'family' and symbols:
            body += '<h2 id="evidence">NLAlib implementations</h2>'
            for symbol in symbols:
                record = self.evidence[symbol]
                variant = url(self.routine_path(root, self.symbol_ids[symbol.casefold()]))
                body += self.implementation_card(root, gid, record, 'Generated from Reference LAPACK ' + symbol + '.')
                body += '<p>' + self.lean_link(record['lean_source'], 'Generated Lean routine') + ' · ' + link(variant, 'Source and import record') + '</p>'
                body += self.result_links(record)
        elif root == gid:
            body += self.proof_list(root, symbols)
        if group['kind'] == 'family' and not checked:
            callers = self.caller_proofs(root, group['routines'])
            if callers and not with_evidence:
                callers += '<p>This catalog has no proof for the reference implementations in this family.</p>'
            body += callers
        parents = self.parents[root, gid]
        if len(parents) > 1:
            body += '<p>Also listed under ' + ', '.join(
                link(url(self.group_path(root, g)), self.title(g)) for g in parents[1:]) + '.</p>'

        child_rows = self.topic_rows(root, gid, checked)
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
            rows.append(self.row(url(self.routine_path(root, rid)), routine['name'], meta, self.source_link(rid)))
        if rows:
            label = 'Source variants' if group['kind'] == 'family' else 'Routines'
            body += f'<h2>{label}</h2>'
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
        body = '<h2 id="evidence">Lean proofs</h2>' + self.result_links(evidence)
        snap = self.snapshot
        commit_url = snap['repository'] + '/commit/' + snap['commit']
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
            sources.append(self.source_link(rid))
        evidence = self.evidence.get(routine['name'].upper())
        if evidence:
            sources.append(self.lean_link(evidence['lean_source'], 'Generated Lean routine'))
        body += '<p>' + ' · '.join(sources) + '</p>'
        if root == 'blas_top':
            body += self.implementation_section(gid for gid, impl in self.implementations['families'].items()
                                                if routine['name'] in impl['variants'])
        homes = self.homes[root, rid]
        if len(homes) > 1:
            body += '<p>Also listed under ' + ', '.join(link(url(self.group_path(root, g)), self.title(g))
                                                        for g in homes[1:]) + '.</p>'
        if evidence:
            path = self.implementation_path(root, homes[0], evidence)
            body += '<p>' + link(url(path), 'NLAlib implementation and model-specific results') + '</p>'
            body += self.proof(evidence, root)
        else:
            body += '<h2 id="evidence">Reference implementation</h2><p>This catalog has no proof record for this source variant.</p>'
            body += self.caller_proofs(root, [rid])
        dependents = self.routine_refs[routine['name'].casefold()]
        other_refs = [(symbol, use) for symbol, use in dependents if not use.get('caller_theorem')]
        if other_refs and not evidence:
            body += '<h3>Referenced by checked routines</h3><ul>' + ''.join(
                '<li>' + self.symbol_link(symbol, root) + ' · ' + escape(use['role']) + '</li>' for symbol, use in other_refs) + '</ul>'
        return body

    def search_entries(self):
        def entry(path, title, summary, aliases):
            return {'id': path.replace('/', ':'), 'kind': 'software', 'title': title, 'url': url(path),
                    'summary': summary, 'aliases': aliases, 'record': BASE + 'api/v1/software/catalog.json',
                    'search_text': summary.lower(), 'admission_reported': False, 'software_page': True}
        emitted_theorems = set()
        for root, gid in self.ancestors:
            group = self.groups[gid]
            if group['kind'] == 'divider':
                continue
            title = self.title(gid)
            ancestors = self.ancestors[root, gid]
            summary = ' · '.join(part for part in (' › '.join(self.title(parent) for parent in ancestors), self.group_description(gid)) if part)
            yield entry(self.group_path(root, gid), title, summary or PACKAGES[root][2], list(dict.fromkeys([title, *group.get('aliases', [])])))
            if root == 'blas_top' and gid in self.implementations['families']:
                impl = self.implementations['families'][gid]
                path = self.implementation_path(root, gid, impl)
                for source in impl['sources']:
                    name = source['name']
                    short = name.split('.')[-1]
                    title = impl['program']['title'] if source['role'] == 'program' else short
                    result = entry(path, title, self.title(gid) + ' · ' + source['label'], [name, short])
                    if source['role'] != 'program':
                        result['id'] += ':' + short
                        result['url'] += '#lean-' + short
                    if name in self.statement_items:
                        if name in emitted_theorems:
                            continue
                        emitted_theorems.add(name)
                        result['title'] = self.statement_titles[name]
                        result['url'] = self.theorem_url(name)
                    result['record'] = BASE + 'api/v1/software/evidence.json'
                    result['search_text'] += ' ' + name.lower()
                    yield result
        for root, rid in self.homes:
            routine = self.routines[rid]
            gid = self.homes[root, rid][0]
            title = routine['name']
            summary = ' · '.join(x for x in (PACKAGES[root][1], self.title(gid), routine.get('precision')) if x)
            yield entry(self.routine_path(root, rid), title, summary, [title])
            evidence = self.evidence.get(title.upper())
            if evidence:
                path = self.implementation_path(root, gid, evidence)
                program = entry(path, evidence['program']['title'], title + ' · Generated Lean implementation', [evidence['declaration']])
                program['record'] = BASE + 'api/v1/software/evidence.json'
                program['search_text'] += ' ' + evidence['declaration'].lower()
                yield program
                for claim in evidence['claims']:
                    name = claim['theorem']
                    anchor = claim_anchor(claim)
                    proof = entry(path, self.statement_titles[name],
                                  self.title(gid) + ' · Lean theorem', [name, name.split('.')[-1]])
                    proof['url'] = self.theorem_url(name)
                    proof['id'] += ':' + anchor
                    proof['record'] = BASE + 'api/v1/software/evidence.json'
                    proof['search_text'] += ' ' + name.lower()
                    yield proof

    def render(self, explorer):
        api = explorer.api / 'software'
        api.mkdir(exist_ok=True)
        for filename in ['catalog.json', 'evidence.json', 'software_axioms.json', 'LAPACK-LICENSE.txt']:
            shutil.copyfile(DATA / filename, api / filename)
        explorer.write('software/checked', 'Software', self.home(checked=True), 'software')
        for root, gid in self.ancestors:
            path = self.group_path(root, gid)
            explorer.write(path, self.title(gid), self.group(root, gid), 'software', self.breadcrumb(root, gid))
            if self.group_members[gid] & self.checked_ids or gid == root:
                explorer.write(path + '/checked', self.title(gid), self.group(root, gid, True), 'software',
                               self.breadcrumb(root, gid, checked=True))
        for gid, impl in self.implementations['families'].items():
            root = 'blas_top'
            explorer.write(self.implementation_path(root, gid, impl), impl['program']['title'],
                           self.blas_implementation(gid), 'software', self.breadcrumb(root, gid, include_self=True))
        for root, rid in self.homes:
            routine = self.routines[rid]
            group = self.homes[root, rid][0]
            explorer.write(self.routine_path(root, rid), routine['name'], self.routine(root, rid), 'software',
                           self.breadcrumb(root, group, include_self=True))
            record = self.evidence.get(routine['name'].upper())
            if record:
                implementation = self.implementation_path(root, group, record)
                old = self.group_path(root, group) + '/implementations/' + rid
                write_redirect(explorer.site / old / 'index.html', url(implementation))
                explorer.write(implementation, record['program']['title'],
                               self.imported_implementation(root, group, rid), 'software',
                               self.breadcrumb(root, group, include_self=True))
