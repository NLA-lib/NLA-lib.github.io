"""The Markdown/metadata boundary owns routes, associations, and source fidelity."""
import json
import hashlib
import re
from pathlib import Path
import tempfile
import unittest

import yaml
from content_pages import Explorer, load_pages, markdown, statement_links


class MarkdownExplorerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.content = self.root / 'content'
        self.site = self.root / 'site'
        self.site.mkdir()
        self.content.mkdir()
        (self.site / 'index.html').write_text('<!doctype html><html><head><title>Test</title></head><body class="explore-pages" data-search-version="old"><main id="content">Old explorer</main></body></html>')
        self.api = self.site / 'api/v1'
        self.api.mkdir(parents=True)
        declaration = {'id': 'N.bound', 'kind': 'theorem', 'module': 'N', 'results': ['bound'],
                       'signature': 'N.bound (n : Nat) : n ≤ n', 'docstring': 'A useful bound.',
                       'summary': 'A useful bound.', 'admission_reported': False,
                       'source': {'url': 'https://github.com/NLA-lib/nlalib'}}
        self.records = {
            'declarations': {'N.bound': declaration},
            'results': {'bound': {'id': 'bound', 'title': 'A useful bound', 'primary': 'N.bound', 'declarations': ['N.bound']}},
            'algorithms': {'lanczos': {'id': 'lanczos', 'results': ['bound']}},
            'modules': {'N': {'id': 'N', 'title': 'N', 'summary': '', 'declarations': ['N.bound']}},
            'tasks': {'eigenvalues': {'id': 'eigenvalues', 'results': ['bound'], 'definitions': []}},
        }
        for kind, records in self.records.items():
            (self.api / kind).mkdir()
            for key, record in records.items():
                (self.api / kind / (key + '.json')).write_text(json.dumps({'record': record}))
        (self.api / 'search-index.json').write_text(json.dumps({'entries': [
            {'id': 'lanczos', 'kind': 'algorithm', 'title': 'Lanczos', 'search_text': 'spectral compression', 'url': '/old/'}]}))
        for key in ['algorithms', 'theory', 'library']:
            self.page(key + '.md', kind='index', id=key, title=key.title())
        self.page('eigenvalues.md', '{{ generated:algorithms }}', kind='task', id='eigenvalues', title='Eigenvalues')
        self.page('functions.md', '{{ generated:algorithms }}', kind='task', id='functions', title='Matrix functions')
        self.page('spectral.md', '{{ generated:used-by }}', kind='theory', id='spectral', title='Spectral theory')
        self.page('lanczos.md', '{{ generated:implementations }}\n\n{{ generated:applications }}', kind='algorithm', id='lanczos', title='Lanczos',
                  tasks=['eigenvalues', 'functions'], theory=['spectral'], library_algorithm='lanczos')
        self.page('fa.md', '{{ generated:components }}', kind='algorithm', id='lanczos-fa', title='Lanczos FA', uses=['lanczos'])
        self.page('ordinary.md', 'Pseudocode will go here.', kind='implementation', id='ordinary', algorithm='lanczos', title='Ordinary Lanczos', status='placeholder')

    def page(self, path, body='Some authored prose.', **meta):
        (self.content / path).write_text('---\n' + yaml.safe_dump(meta) + '---\n' + body)

    def test_analysis_routes_and_model_backlinks(self):
        for algorithm in ['lanczos', 'lanczos-fa']:
            self.page('fa.md' if algorithm == 'lanczos-fa' else 'lanczos.md', '{{ generated:analyses }}', kind='algorithm', id=algorithm, title=algorithm)
            self.page(algorithm + '-exact.md', '{{ generated:analysis-applications }}', kind='analysis',
                      id='exact', algorithm=algorithm, title=algorithm + ' exact')
        self.page('ordinary.md', 'An implementation.', kind='implementation', id='ordinary',
                  algorithm='lanczos', title='Ordinary Lanczos', arithmetic_models=[
                      dict(id='exact', arithmetic='exact', analyses=['lanczos/exact']),
                      dict(id='other', title='Other model', requires_program='NLAlib.Other',
                           analyses=['lanczos/exact'])])
        explorer = Explorer(self.site, self.content)
        exact = explorer.pages['analysis:lanczos/exact']
        self.assertEqual(exact.url, '/explore/algorithms/lanczos/analyses/exact/')
        self.assertIn(exact.url, explorer.render_body(explorer.pages['algorithm:lanczos']))
        links = explorer.render_body(exact)
        self.assertIn('/implementations/ordinary/?model=exact', links)
        self.assertNotIn('?model=other', links)
        self.assertNotIn('ordinary', explorer.render_body(explorer.pages['analysis:lanczos-fa/exact']))

    def test_shared_analysis_tracks_canonical_statements_without_navigation(self):
        self.page('lanczos.md', '{{ generated:analyses }}', kind='algorithm', id='lanczos', title='Lanczos')
        self.page('ordinary.md', 'An implementation.', kind='implementation', id='ordinary',
                  algorithm='lanczos', title='Ordinary Lanczos', arithmetic_models=[
                      dict(id='exact', arithmetic='exact', analyses=['lanczos/exact'])])
        for count in (1, 2):
            statements = ''.join(f'::: theorem decl:N.bound name="Bound {i}"\nStatement {i}.\n:::\n\n'
                                 for i in range(count))
            self.page('exact.md', '## Bounds\n\nAssume positivity.\n\n' + statements +
                      '## Applications\n\n{{ generated:analysis-applications }}',
                      kind='analysis', id='exact', algorithm='lanczos', title='Exact')
            explorer = Explorer(self.site, self.content)
            canonical = explorer.render_body(explorer.pages['analysis:lanczos/exact'])
            link, preview = explorer.shared_analysis('lanczos/exact')
            self.assertIn('/analyses/exact/', link)
            self.assertIn('Assume positivity.', preview)
            self.assertIn('/implementations/ordinary/', canonical)
            self.assertNotIn('/implementations/ordinary/', preview)
            self.assertNotIn('id="section-', preview)
            self.assertEqual(preview.count('data-statement-id='), count)
            self.assertEqual(re.findall('data-statement-id="([^"]+)"', preview),
                             re.findall('data-statement-id="([^"]+)"', canonical))

    def test_unpublished_analysis_is_hidden_on_older_snapshots(self):
        self.page('lanczos.md', '{{ generated:analyses }}', kind='algorithm', id='lanczos', title='Lanczos')
        self.page('exact.md', '{{ generated:analysis-applications }}', kind='analysis', id='exact',
                  algorithm='lanczos', title='Exact Lanczos', requires_certificate='NLAlib.New.bound')
        self.page('ordinary.md', kind='implementation', id='ordinary', algorithm='lanczos',
                  title='Ordinary', arithmetic_models=[dict(id='exact', arithmetic='exact',
                                                           analyses=['lanczos/exact'])])
        explorer = Explorer(self.site, self.content)
        self.assertNotIn('analysis:lanczos/exact', explorer.pages)
        self.assertNotIn('/analyses/exact/', explorer.render_body(explorer.pages['algorithm:lanczos']))
        model = explorer.pages['implementation:lanczos/ordinary'].meta['arithmetic_models'][0]
        self.assertEqual(model['analyses'], [])

    def test_dependent_analysis_uses_qualified_identity(self):
        for parent, file in [('lanczos', 'lanczos.md'), ('lanczos-fa', 'fa.md')]:
            self.page(file, '{{ generated:analyses }}', kind='algorithm', id=parent, title=parent)
            self.page(parent + '-exact.md', '{{ generated:analysis-applications }}\n\n'
                      '{{ generated:analysis-dependencies }}\n\n{{ generated:analysis-dependents }}',
                      kind='analysis', id='exact', algorithm=parent, title=parent + ' exact',
                      analysis_dependencies=[] if parent == 'lanczos' else ['lanczos/exact'])
        explorer = Explorer(self.site, self.content)
        source = explorer.pages['analysis:lanczos/exact']
        consumer = explorer.pages['analysis:lanczos-fa/exact']
        self.assertIn(consumer.url, explorer.render_body(source))
        self.assertIn(source.url, explorer.render_body(consumer))
        self.assertNotIn(consumer.url, explorer.render_body(consumer))

    def test_analysis_dependencies_and_invalid_references(self):
        self.page('lanczos.md', '{{ generated:analyses }}', kind='algorithm', id='lanczos', title='Lanczos')
        def analysis(name, dependency):
            self.page(name + '.md', '{{ generated:analysis-applications }}\n\n{{ generated:analysis-dependencies }}',
                      kind='analysis', id=name, algorithm='lanczos', title=name,
                      analysis_dependencies=['lanczos/' + dependency])
        analysis('exact', 'other')
        with self.assertRaisesRegex(ValueError, 'unknown analysis_dependencies'):
            load_pages(self.content)
        analysis('other', 'exact')
        with self.assertRaisesRegex(ValueError, 'Cycle in analysis_dependencies'):
            load_pages(self.content)
        self.page('ordinary.md', kind='implementation', id='ordinary', algorithm='lanczos', title='Ordinary',
                  arithmetic_models=[dict(id='exact', arithmetic='exact', analyses=['lanczos/absent'])])
        with self.assertRaisesRegex(ValueError, 'invalid or duplicate analyses'):
            load_pages(self.content)

    def test_fixed_horizon_cg_bookmarks_return_to_method(self):
        self.page('cg.md', '{{ generated:implementations }}', kind='algorithm',
                  id='conjugate-gradient', title='Conjugate gradient')
        Explorer(self.site, self.content).build()
        method = self.site / 'algorithms/conjugate-gradient'
        for section in ('variants', 'implementations'):
            old = (method / section / 'batched-fixed/index.html').read_text()
            self.assertIn('location.replace("/explore/algorithms/conjugate-gradient/"+location.search+location.hash)', old)

    def test_replacement_redirect_depends_on_available_evidence(self):
        self.page('lanczos.md', '{{ generated:implementations }}', kind='algorithm',
                  id='lanczos', title='Lanczos')
        self.page('planned.md', kind='implementation', id='planned', title='Planned',
                  algorithm='lanczos', status='placeholder', superseded_by='ready')
        for available in (False, True):
            gate = {} if available else {'requires_certificate': 'NLAlib.Pending'}
            self.page('ready.md', kind='implementation', id='ready', title='Available',
                      algorithm='lanczos', status='ready', **gate)
            explorer = Explorer(self.site, self.content)
            explorer.build()
            method = self.site / 'algorithms/lanczos'
            self.assertEqual('/implementations/planned/' in (method / 'index.html').read_text(), not available)
            for prefix in ('implementations', 'variants'):
                old = (method / prefix / 'planned/index.html').read_text()
                self.assertEqual('/implementations/ready/' in old, available)
                if available:
                    self.assertIn('location.search+location.hash', old)

    def test_execution_switch_groups_recurrences_and_omits_unpublished_models(self):
        group = {'title': 'Ordinary recurrence', 'summary': 'One algorithm.',
                 'implementations': ['ordinary', 'batched'],
                 'execution_labels': {'ordinary': 'Vector calls', 'batched': 'Block calls'}}
        self.page('lanczos.md', '{{ generated:implementations }}', kind='algorithm', id='lanczos',
                  title='Lanczos', implementation_groups=[group])
        for key in group['implementations']:
            self.page(key + '.md', kind='implementation', id=key, algorithm='lanczos', title=key, status='ready')
        explorer = Explorer(self.site, self.content)
        page = explorer.pages['implementation:lanczos/ordinary']
        algorithm = explorer.pages['algorithm:lanczos']
        cards = explorer.render_body(algorithm)
        self.assertEqual(cards.count('explorer-card-title'), 1)
        self.assertIn('Block calls', cards)
        self.assertIn('aria-current="page">Vector calls', explorer.render_body(page))
        self.assertNotIn('related-implementations', explorer.render_body(page))
        del explorer.pages['implementation:lanczos/batched']
        self.assertNotIn('Block calls', explorer.render_body(algorithm))
        self.assertNotIn('execution-links', explorer.render_body(page))

    def test_related_implementations_follow_the_page_and_use_the_algorithm_groups(self):
        self.page('ordinary.md', kind='implementation', id='ordinary', algorithm='lanczos', title='Ordinary', status='ready')
        group = {'title': 'Radius selection', 'implementations': ['ordinary', 'automatic']}
        self.page('lanczos.md', '{{ generated:implementations }}', kind='algorithm', id='lanczos',
                  title='Lanczos', implementation_groups=[group])
        self.page('automatic.md', kind='implementation', id='automatic', algorithm='lanczos', title='Automatic')
        explorer = Explorer(self.site, self.content)
        algorithm = explorer.pages['algorithm:lanczos']
        self.assertIn('<h3 class="implementation-group-title">Radius selection</h3>', explorer.render_body(algorithm))
        for identifier in group['implementations']:
            page = explorer.pages['implementation:lanczos/' + identifier]
            nav = explorer.related_implementations(page)
            self.assertIn('Related implementations', nav)
            self.assertNotIn('href="' + page.url + '"', nav)
            self.assertTrue(explorer.render_body(page).endswith(nav))
            sibling, = set(group['implementations']) - {identifier}
            self.assertIn('/implementations/' + sibling + '/', nav)
        group['implementations'].append('missing')
        self.page('lanczos.md', kind='algorithm', id='lanczos', title='Lanczos', implementation_groups=[group])
        with self.assertRaisesRegex(ValueError, 'invalid grouped implementation missing'):
            Explorer(self.site, self.content)

    def test_overlapping_tasks_share_one_algorithm_and_compositions_link_back(self):
        explorer = Explorer(self.site, self.content)
        explorer.build()
        canonical = '/explore/algorithms/lanczos/'
        for task in ['eigenvalues', 'functions']:
            page = (self.site / 'tasks' / task / 'index.html').read_text()
            self.assertIn('href="' + canonical + '"', page)
        page = (self.site / 'algorithms/lanczos/index.html').read_text()
        self.assertIn('/algorithms/lanczos/implementations/ordinary/', page)
        self.assertIn('/algorithms/lanczos-fa/', page)
        self.assertIn('Placeholder', (self.site / 'algorithms/lanczos/implementations/ordinary/index.html').read_text())
        self.assertIn(canonical, (self.site / 'theory/spectral/index.html').read_text())

    def test_implementation_listing_waits_for_required_certificate(self):
        self.page('lanczos.md', '{{ generated:implementations }}', kind='algorithm', id='lanczos',
                  title='Lanczos', implementation_groups=[
                      {'title': 'Radius selection', 'implementations': ['ordinary', 'automatic']}])
        name = 'NLAlib.Lanczos.automatic_success'
        self.page('automatic.md', kind='implementation', id='automatic', algorithm='lanczos',
                  title='Automatic', requires_certificate=name)
        key = 'implementation:lanczos/automatic'
        explorer = Explorer(self.site, self.content)
        self.assertNotIn(key, explorer.pages)
        self.assertNotIn('/implementations/automatic/',
                         explorer.render_body(explorer.pages['algorithm:lanczos']))

        record = {'record': {'id': name, 'kind': 'theorem', 'module': 'NLAlib.Lanczos'}}
        (self.api / 'declarations' / (name + '.json')).write_text(json.dumps(record))
        explorer = Explorer(self.site, self.content)
        self.assertIn(key, explorer.pages)
        self.assertIn('/implementations/automatic/',
                      explorer.render_body(explorer.pages['algorithm:lanczos']))

    def test_authored_statement_uses_exact_library_evidence_and_rebuild_is_idempotent(self):
        body = '::: theorem result:bound name="Readable bound"\nThe editable bound is $n\\le n$.\n:::'
        self.page('statement.md', body, kind='theory', id='bound', title='A bound')
        for _ in range(2):
            Explorer(self.site, self.content).build()
        page = (self.site / 'theory/bound/index.html').read_text()
        self.assertIn('The editable bound', page)
        self.assertNotIn('N.bound (n : Nat) : n ≤ n', page)
        detail_url = __import__('re').search(r'href="(/explore/statements/[^"]+/)"', page)[1]
        detail = (self.site / detail_url.removeprefix('/explore/') / 'index.html').read_text()
        self.assertIn('N.bound (n : Nat) : n ≤ n', detail)
        self.assertIn('https://github.com/NLA-lib/nlalib', detail)
        entries = json.loads((self.api / 'search-index.json').read_text())['entries']
        lanczos = [e for e in entries if e['url'] == '/explore/algorithms/lanczos/']
        self.assertEqual(len(lanczos), 1)
        self.assertIn('spectral compression', lanczos[0]['search_text'])
        self.page('statement.md', body.replace('editable bound', 'revised prose'), kind='theory', id='bound', title='A bound')
        Explorer(self.site, self.content).build()
        self.assertIn('revised prose', (self.site / 'theory/bound/index.html').read_text())

    def test_unpublished_evidence_does_not_invent_a_github_revision(self):
        explorer = Explorer(self.site, self.content)
        declaration = dict(self.records['declarations']['N.bound'])
        declaration['source'] = {'url': None, 'path': 'N/Bound.lean'}
        evidence = explorer.evidence(declaration)
        self.assertIn('Source repository on GitHub', evidence)
        self.assertIn('N/Bound.lean', evidence)
        self.assertIn('unpublished working-tree snapshot', evidence)
        self.assertNotIn('/blob/', evidence)

    def test_result_browsing_shows_documentation_and_exact_evidence_without_duplicates(self):
        explorer = Explorer(self.site, self.content)
        page = explorer.pages['algorithm:lanczos']
        body = explorer.generated('results', page)
        self.assertIn('explorer-result-reference', body)
        self.assertIn('A useful bound.', body)
        self.assertNotIn('N.bound (n : Nat) : n ≤ n', body)
        detail = explorer.result_reference('bound')
        self.assertIn('N.bound (n : Nat) : n ≤ n', detail)
        self.assertIn('Full source on GitHub', detail)
        page.body += '\n::: theorem result:bound name="Reviewed explanation"\nA readable result.\n:::'
        self.assertEqual(explorer.generated('results', page), '')

    def test_result_browsing_does_not_call_definitions_or_admissions_theorems(self):
        explorer = Explorer(self.site, self.content)
        declaration = explorer.records['declarations']['N.bound']
        declaration['kind'] = 'def'
        self.assertIn('aria-label="Definition (A useful bound)"', explorer.result_reference('bound'))
        declaration['kind'] = 'theorem'
        declaration['admission_reported'] = True
        body = explorer.result_reference('bound')
        self.assertIn('aria-label="Statement (A useful bound)"', body)
        self.assertIn('reports an admission', body)
        self.assertNotIn('<strong>Theorem</strong>', body)

    def test_rebuild_replaces_exported_homepage_and_its_editor_identity(self):
        self.site.joinpath('index.html').write_text(
            '<main id="content" data-editor-page="home" data-editor-readonly="true">Old homepage</main>')
        Explorer(self.site, self.content).build()
        rendered = (self.site / 'algorithms/lanczos/implementations/ordinary/index.html').read_text()
        self.assertIn('Pseudocode will go here.', rendered)
        self.assertNotIn('Old homepage', rendered)
        self.assertNotIn('data-editor-page="home"', rendered)
        self.assertNotIn('data-editor-readonly', rendered)

    def test_markdown_rebuild_refreshes_asset_versions(self):
        self.site.joinpath('index.html').write_text('<html><head><link href="/explore/cg-pilot.css?v=old"></head><body class="explore-pages"><main id="content"></main></body></html>')
        Explorer(self.site, self.content).build()
        digest = hashlib.sha256((self.site / 'cg-pilot.css').read_bytes()).hexdigest()[:12]
        rendered = (self.site / 'algorithms/lanczos/index.html').read_text()
        self.assertIn('/explore/cg-pilot.css?v=' + digest, rendered)
        self.assertNotIn('cg-pilot.css?v=old', rendered)

    def test_markdown_rebuild_keeps_editorial_search_aliases(self):
        self.page('lanczos.md', kind='algorithm', id='lanczos', title='Lanczos', search_aliases=['special recurrence'])
        Explorer(self.site, self.content).build()
        entries = json.loads((self.api / 'search-index.json').read_text())['entries']
        entry = next(e for e in entries if e['id'] == 'algorithm:lanczos')
        self.assertEqual(entry['aliases'], ['special recurrence'])
        self.assertIn('special recurrence', entry['search_text'])

    def test_explorer_map_tracks_task_paths_models_and_analyses(self):
        self.page('map.md', '{{ generated:explorer-map }}', kind='index', id='map', title='Explorer map')
        self.page('eigenvalues.md', kind='task', id='eigenvalues', title='Eigenvalues', groups=[
            {'id': 'krylov', 'title': 'Krylov methods', 'algorithms': ['lanczos']}])
        self.page('lanczos.md', '{{ generated:analyses }}', kind='algorithm', id='lanczos', title='Lanczos',
                  tasks=['functions'])
        self.page('exact.md', '{{ generated:analysis-applications }}', kind='analysis', algorithm='lanczos',
                  id='exact', title='Exact Lanczos')
        self.page('ordinary.md', kind='implementation', id='ordinary', algorithm='lanczos', title='Ordinary',
                  status='ready', arithmetic_models=[dict(id='exact', arithmetic='exact'),
                      dict(id='future', title='Future', requires_program='NLAlib.Unavailable')])
        self.page('legacy.md', kind='implementation', id='legacy', algorithm='lanczos', title='Legacy',
                  status='placeholder', superseded_by='ordinary')
        self.page('child.md', kind='theory', id='child', title='Child', parents=['spectral'])
        explorer = Explorer(self.site, self.content)
        tree = explorer.render_body(explorer.pages['index:map'])
        self.assertEqual(tree.count('/algorithms/lanczos/implementations/ordinary/?model=exact'), 2)
        self.assertEqual(tree.count('/algorithms/lanczos/analyses/exact/'), 2)
        self.assertIn('1 implementation · 1 analysis page', tree)
        self.assertIn('Krylov methods', tree)
        self.assertNotIn('Legacy', tree)
        self.assertNotIn('model=future', tree)
        self.assertLess(tree.index('/theory/spectral/'), tree.index('/theory/child/'))

    def test_map_distinguishes_displayed_evidence_from_unused_selectors(self):
        self.page('lanczos.md', kind='algorithm', id='lanczos', title='Lanczos',
                  library_algorithm='lanczos', result_ids=['bound'])
        self.page('fa.md', '{{ generated:results }}', kind='algorithm', id='lanczos-fa',
                  title='Lanczos FA', result_ids=['bound'])
        tree = Explorer(self.site, self.content).explorer_map()
        self.assertIn('0 implementations · no results displayed', tree)
        self.assertIn('0 implementations · results on overview', tree)
        self.assertNotIn('0 analyses', tree)
        self.page('ordinary.md', '{{ generated:results }}', kind='implementation', id='ordinary',
                  algorithm='lanczos', title='Ordinary', status='ready', result_ids=['bound'])
        tree = Explorer(self.site, self.content).explorer_map()
        self.assertIn('1 implementation · results in implementations', tree)

    def test_coverage_review_lists_each_method_once_and_tracks_analysis_pages(self):
        pages = load_pages(Path(__file__).resolve().parents[1] / 'content')
        review = pages['index:coverage'].body
        def methods(text):
            return re.findall(r'\]\(/explore/algorithms/([^/]+)/\)', text)

        self.assertCountEqual(methods(review), [p.meta['id'] for p in pages.values()
                                                if p.kind == 'algorithm'])
        dedicated = review.split('## Dedicated mathematical analyses')[1].split('\n## ')[0]
        self.assertEqual(set(methods(dedicated)), {p.meta['algorithm'] for p in pages.values()
                                                   if p.kind == 'analysis'})

    def test_task_local_groups_share_canonical_methods_and_derive_membership(self):
        self.page('eigenvalues.md', '{{ generated:task-groups }}', kind='task', id='eigenvalues', title='Eigenvalues', groups=[
            {'id': 'krylov', 'title': 'Krylov eigenvalue methods', 'algorithms': ['lanczos'],
             'summaries': {'lanczos': 'Extract Ritz approximations.'}}])
        self.page('functions.md', '{{ generated:task-groups }}', kind='task', id='functions', title='Matrix functions', groups=[
            {'id': 'compression', 'title': 'Operator compression', 'algorithms': ['lanczos'],
             'summaries': {'lanczos': 'Compress before evaluating a function.'}}])
        self.page('lanczos.md', '{{ generated:task-membership }}', kind='algorithm', id='lanczos', title='Lanczos')
        explorer = Explorer(self.site, self.content)
        explorer.build()
        method = explorer.pages['algorithm:lanczos']
        self.assertEqual(set(method.meta['tasks']), {'eigenvalues', 'functions'})
        self.assertEqual(method.url, '/explore/algorithms/lanczos/')
        for task, summary in [('eigenvalues', 'Extract Ritz approximations.'), ('functions', 'Compress before evaluating a function.')]:
            body = (self.site / 'tasks' / task / 'index.html').read_text()
            self.assertIn('href="/explore/algorithms/lanczos/"', body)
            self.assertIn(summary, body)
        registry = json.loads((self.api / 'editorial-pages.json').read_text())['pages']
        self.assertEqual(sum(p['kind'] == 'algorithm' and p['id'] == 'lanczos' for p in registry), 1)

    def test_group_summary_stays_in_the_label_of_a_collapsed_group(self):
        groups = [{'id': 'krylov', 'title': 'Krylov methods', 'algorithms': ['lanczos'],
                   'summary': 'Compress the operator, as in [Lanczos](/explore/algorithms/lanczos/), for $k$ steps.'},
                  {'id': 'direct', 'title': 'Direct methods', 'algorithms': ['lanczos'], 'summary': 'First.\n\nSecond.'},
                  {'id': 'other', 'title': 'Other methods', 'algorithms': ['lanczos']}]
        self.page('eigenvalues.md', '{{ generated:task-groups }}', kind='task', id='eigenvalues', title='Eigenvalues',
                  sections_collapsed=True, groups=groups)
        self.page('lanczos.md', '', kind='algorithm', id='lanczos', title='Lanczos')
        Explorer(self.site, self.content).build()
        body = (self.site / 'tasks/eigenvalues/index.html').read_text()
        # Collapsed, with the heading and anchor unchanged and the summary inside the control.
        self.assertIn('<details class="explorer-section task-group" id="group-krylov"><summary><h2>Krylov methods</h2>'
                      '<span class="task-group-summary">Compress the operator, as in Lanczos, for '
                      '<span class="math">k</span> steps.</span></summary><div class="explorer-section-body">', body)
        self.assertEqual(body.count('Compress the operator'), 1)
        # Several paragraphs cannot be a label: they stay in the body, once.
        self.assertIn('id="group-direct"><summary><h2>Direct methods</h2></summary><div class="explorer-section-body"><p>First.</p>', body)
        self.assertEqual(body.count('First.'), 1)
        self.assertIn('id="group-other"><summary><h2>Other methods</h2></summary>', body)
        self.assertNotIn('task-group" open', body)
        self.page('eigenvalues.md', '{{ generated:task-groups }}', kind='task', id='eigenvalues', title='Eigenvalues', groups=groups)
        Explorer(self.site, self.content).build()
        body = (self.site / 'tasks/eigenvalues/index.html').read_text()
        self.assertIn('task-group" open id="group-krylov"><summary><h2>Krylov methods</h2><span class="task-group-summary">', body)
        self.assertEqual(body.count('Compress the operator'), 1)

    def test_task_groups_preserve_authored_order_and_validate_targets(self):
        self.page('another.md', kind='algorithm', id='another', title='A method')
        groups = [{'id': 'custom', 'title': 'Custom order', 'algorithms': ['lanczos', 'another']}]
        self.page('eigenvalues.md', '{{ generated:task-groups }}', kind='task', id='eigenvalues', title='Eigenvalues', groups=groups)
        explorer = Explorer(self.site, self.content)
        body = explorer.render_body(explorer.pages['task:eigenvalues'])
        self.assertLess(body.index('/algorithms/lanczos/'), body.index('/algorithms/another/'))
        for invalid, error in [
            ([{'id': 'x', 'title': 'X', 'algorithms': ['missing']}], 'unknown group algorithm'),
            (groups * 2, 'duplicate group id'),
            ([{'id': 'x', 'title': 'X', 'algorithms': ['lanczos'], 'summaries': {'another': 'Wrong'}}], 'group summaries'),
        ]:
            self.page('eigenvalues.md', kind='task', id='eigenvalues', title='Eigenvalues', groups=invalid)
            with self.assertRaisesRegex(ValueError, error):
                load_pages(self.content)

    def test_empty_generated_sections_are_omitted(self):
        self.page('empty.md', 'Introduction.\n\n## Implementations\n\n{{ generated:implementations }}\n\n## Statements\n\n{{ generated:results }}',
                  kind='algorithm', id='empty', title='Empty method')
        explorer = Explorer(self.site, self.content)
        self.assertEqual(explorer.render_body(explorer.pages['algorithm:empty']).strip(), '<p>Introduction.</p>')

    def test_arithmetic_models_share_resources_and_preserve_statement_link_context(self):
        body = '''## Operations and Storage

Shared operation counts.

## Accuracy

{{ generated:arithmetic-model-selector }}

::: model exact
::: theorem decl:N.bound name="Exact result" id=exact-result
Exact-model explanation.
:::
::: end-model

::: model rounded
::: theorem decl:N.bound name="Rounded result" id=rounded-result
Rounded-model explanation.
:::
::: end-model
'''
        self.page('ordinary.md', body, kind='implementation', id='ordinary', algorithm='lanczos',
                  title='Ordinary Lanczos', arithmetic_models=[
                      {'id': 'exact', 'title': 'Exact arithmetic'},
                      {'id': 'rounded', 'title': 'Rounded arithmetic'}])
        Explorer(self.site, self.content).build()
        rendered = (self.site / 'algorithms/lanczos/implementations/ordinary/index.html').read_text()
        self.assertLess(rendered.index('Shared operation counts.'), rendered.index('id="computation-model"'))
        self.assertIn('<option value="rounded">Rounded arithmetic</option>', rendered)
        self.assertIn('data-cg-model="exact"', rendered)
        self.assertIn('data-cg-model="rounded"', rendered)
        self.assertIn('id="exact-result"', rendered)
        self.assertIn('id="rounded-result"', rendered)
        self.assertNotIn('N.bound (n : Nat) : n ≤ n', rendered)
        links = set(__import__('re').findall(r'href="(/explore/statements/[^"]+/)"', rendered))
        self.assertEqual(len(links), 2)
        for url in links:
            self.assertIn('N.bound (n : Nat) : n ≤ n', (self.site / url.removeprefix('/explore/') / 'index.html').read_text())
        self.assertNotIn('EXPLORERGENERATEDBLOCK', rendered)

    def test_one_model_is_a_static_line_and_model_names_come_from_the_vocabulary(self):
        self.page('ordinary.md', '## Model of arithmetic\n\n{{ generated:arithmetic-model-selector }}\n\n## Accuracy\n\nOne model.',
                  kind='implementation', id='ordinary', algorithm='lanczos', title='Ordinary Lanczos',
                  arithmetic_models=[{'id': 'exact', 'arithmetic': 'exact'}])
        self.page('stored.md', '{{ generated:arithmetic-model-selector }}\n\n::: model exact\nExact.\n::: end-model\n\n'
                  '::: model stored-scalar\nFirst.\n::: end-model\n\n::: model stored-scalar\nSecond.\n::: end-model\n',
                  kind='implementation', id='stored', algorithm='lanczos', title='Stored Lanczos', arithmetic_models=[
                      {'id': 'exact', 'arithmetic': 'exact', 'program': 'blas-matvec'},
                      {'id': 'stored-scalar', 'arithmetic': 'standard', 'program': 'stored-scalar', 'aliases': ['scalar', 'old-id']}])
        self.page('lanczos.md', '{{ generated:implementations }}', kind='algorithm', id='lanczos', title='Lanczos')
        Explorer(self.site, self.content).build()
        single = (self.site / 'algorithms/lanczos/implementations/ordinary/index.html').read_text()
        # The same frame as a selector, without a control, and a link to the sibling program.
        self.assertIn('<section class="cg-model-picker"><p class="cg-model-label">All statements on this page are for</p>'
                      '<p class="cg-model-value">Exact arithmetic</p>', single)
        self.assertNotIn('<select id="computation-model"', single)
        # A program page names its algorithm above its own title.
        self.assertIn('<p class="eyebrow">Implementation of <a href="/explore/algorithms/lanczos/" data-model-link>Lanczos</a></p>', single)
        self.assertIn('data-peer-models="exact stored-scalar">Stored Lanczos</a>', single)
        several = (self.site / 'algorithms/lanczos/implementations/stored/index.html').read_text()
        # Retired ids travel with the option; the page script maps them to the model.
        self.assertIn('<option value="exact">Exact arithmetic · BLAS + matvec</option>'
                      '<option value="stored-scalar" data-aliases="scalar old-id">Standard rounding · stored scalar</option>', several)
        script = (Path(__file__).resolve().parents[1] / 'web/cg-pilot.js').read_text()
        self.assertIn("option.dataset.aliases", script)
        self.assertIn("models.includes(asked) ? asked : (targetModel || models[0])", script)
        # A model can have several blocks, for parts of the page that differ by model.
        self.assertEqual(several.count('data-cg-model="stored-scalar"'), 2)
        overview = (self.site / 'algorithms/lanczos/index.html').read_text()
        self.assertIn('<p class="explorer-card-note">Models: Exact arithmetic</p>', overview)
        self.assertIn('Models: Exact arithmetic · BLAS + matvec; Standard rounding · stored scalar', overview)
        for models in [[{'id': 'exact', 'arithmetic': 'precise'}], [{'id': 'exact', 'arithmetic': 'exact', 'program': 'dense'}],
                       [{'id': 'exact', 'arithmetic': 'exact', 'title': 'My own name'}], [{'id': 'exact'}],
                       [{'id': 'exact', 'title': 'Named', 'program': 'stored-scalar'}],
                       [{'id': 'exact', 'arithmetic': 'exact', 'aliases': ['exact']}],
                       [{'id': 'exact', 'arithmetic': 'exact', 'aliases': ['old']}, {'id': 'standard', 'arithmetic': 'standard', 'aliases': ['old']}],
                       [{'id': 'exact', 'arithmetic': 'exact', 'aliases': 'old'}]]:
            self.page('ordinary.md', '{{ generated:arithmetic-model-selector }}', kind='implementation', id='ordinary',
                      algorithm='lanczos', title='Ordinary Lanczos', arithmetic_models=models)
            with self.subTest(models=models), self.assertRaisesRegex(ValueError, 'arithmetic model'):
                Explorer(self.site, self.content)

    def test_implementation_theorems_group_cost_and_keep_model_choices_local(self):
        block = r'''
::: implementation-theorem
id: recurrence
label: Main theorem
title: The recurrence
input:
- name: $b$
  type: Starting vector
  details: Use the supplied buffer.
output:
- name: $x$
  type: Result vector
algorithm: Copy the vector.
algorithm_sources: [decl:N.bound]
assumptions: Separated buffers.
cost: Cost in recorded calls.
operations:
- name: Arithmetic
  count: $\leq 2n$
  guarantee: Returns decoded results.
  operations:
  - name: Addition
    count: $\leq n$
    guarantee: Computes the sum.
storage:
- name: Binary32
  count: $\leq 4n$ bytes
  parts:
  - name: Supplied storage
    count: $4n$ bytes
- name: Binary64
  count: $\leq 8$ bytes
  parts:
  - name: Scratch
    count: $8$ bytes
peak_memory: $\leq 4n+8$ bytes
models:
  exact:
    accuracy: Exact result.
    sources: [result:bound]
  standard:
    accuracy: Rounded result.
    sources: [decl:N.bound]
::: end-implementation-theorem
'''
        secondary = block.replace('id: recurrence', 'id: residual').replace('label: Main theorem\n', '')
        self.page('ordinary.md', block + secondary + '\n{{ generated:results }}',
                  kind='implementation', id='ordinary', algorithm='lanczos', title='Ordinary Lanczos',
                  library_algorithm='lanczos', arithmetic_models=[{'id': 'exact', 'arithmetic': 'exact'},
                                                                  {'id': 'standard', 'arithmetic': 'standard'}])
        explorer = Explorer(self.site, self.content)
        page = explorer.pages['implementation:lanczos/ordinary']
        body = statement_links(explorer.render_body(page))
        self.assertIn('<article class="explorer-card cg-result theorem-result" id="recurrence"', body)
        self.assertIn('<p class="result-kind" id="recurrence-title">Main theorem</p>'
                      '<h3 class="result-title" id="recurrence-subtitle">The recurrence</h3>', body)
        self.assertIn('<p class="result-kind" id="residual-title">Theorem</p>'
                      '<h3 class="result-title" id="residual-subtitle">The recurrence</h3>', body)
        self.assertIn('id="model-recurrence" data-theorem-picker', body)
        self.assertIn('id="model-residual" data-theorem-picker', body)
        self.assertIn('<div class="theorem-model-control"><fieldset hidden id="model-recurrence"', body)
        self.assertIn('<input class="visually-hidden" type="radio" name="model-recurrence" value="exact" checked><span>Exact arithmetic</span>', body)
        self.assertIn('<input class="visually-hidden" type="radio" name="model-recurrence" value="standard"><span>Standard rounding</span>', body)
        self.assertIn('<section class="theorem-field theorem-algorithm" id="recurrence-algorithm">', body)
        algorithm = body[body.index('id="recurrence-algorithm"'):body.index('<section class="theorem-field theorem-cost"')]
        self.assertRegex(algorithm, r'(?s)<h2>Algorithm</h2>.*class="theorem-interface".*>Input</h3>.*>Output</h3>.*>Pseudocode</h3>')
        self.assertNotIn('<details class="theorem-field ', algorithm)
        positions = [body.index(' id="' + anchor + '"') for anchor in (
            'recurrence-algorithm', 'recurrence-cost', 'recurrence-results', 'recurrence', 'recurrence-accuracy')]
        self.assertEqual(positions, sorted(positions))
        article = body[body.index('<article'):body.index('</article>')]
        self.assertNotIn('theorem-algorithm', article)
        self.assertNotIn('theorem-cost', article)
        guarantee = body[body.index('id="recurrence-accuracy"'):body.index('id="recurrence-sources"')]
        self.assertIn('id="recurrence-accuracy">', guarantee)
        self.assertRegex(guarantee, r'(?s)id="recurrence-assumptions"><p>Separated buffers\.</p>.*Exact result\.')
        self.assertNotIn('<h3>Assumptions</h3>', body)
        self.assertIn('<summary>Lean implementation</summary>', body)
        self.assertIn('<table aria-label="Input"><thead class="visually-hidden"><tr><th scope="col">Name</th><th scope="col">Description</th>', body)
        self.assertIn('<table aria-label="Output">', body)
        self.assertIn('<td><details><summary><span>Starting vector</span></summary>', body)
        self.assertIn('data-theorem-model="exact"><p class="theorem-model-name">Exact arithmetic', body)
        self.assertIn('id="recurrence-cost"><h2>Costs</h2>', body)
        self.assertIn('id="recurrence-operation-counts"><h3>Operations</h3>', body)
        self.assertIn('<table aria-label="Operation costs"><thead><tr><th scope="col">Operation</th><th scope="col">Count</th>', body)
        self.assertIn('<details class="theorem-cost-disclosure"><summary><em class="theorem-cost-name">Arithmetic</em>', body)
        self.assertIn('style="--cost-depth:1"><summary><span class="theorem-cost-name">Addition</span>', body)
        self.assertIn('id="recurrence-memory"><h3>Peak memory</h3>', body)
        self.assertIn('<th scope="col">Storage format</th><th scope="col">Storage bound</th>', body)
        self.assertIn('<details class="theorem-cost-disclosure" style="--cost-depth:1"><summary><em class="theorem-cost-name">Binary32</em>', body)
        self.assertIn('<details class="theorem-cost-disclosure" style="--cost-depth:1"><summary><em class="theorem-cost-name">Binary64</em>', body)
        self.assertIn('style="--cost-depth:2">Scratch</div>', body)
        self.assertIn(r'<p><span class="math">\leq 4n+8</span> bytes', body)
        self.assertIn('href="#recurrence"', body)
        self.assertNotIn('data-cg-model', body)
        self.assertNotIn('explorer-result-reference', body)
        self.assertNotIn('EXPLORERGENERATEDBLOCK', body)

        for invalid, error in [(block.replace('    accuracy: Rounded result.\n', ''), 'requires input'),
                               (block.replace('    guarantee: Computes the sum.\n', ''), 'each operation'),
                               (block.replace('decl:N.bound', 'decl:N.missing'), 'Missing or admitted'),
                               (block * 2, 'duplicate implementation theorem id')]:
            page.body = invalid
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                explorer.render_body(page)

    def test_program_can_publish_its_interface_and_costs_without_a_result(self):
        program = {
            'id': 'exposed-cap',
            'input': [{'name': '$k$', 'type': 'Supplied iteration cap'}],
            'computed_parameters': [{'name': '$j$', 'type': 'Index computed internally'}],
            'output': [{'name': '$x$', 'type': 'Final iterate'}],
            'algorithm': 'Run the loop up to the supplied cap.',
            'algorithm_sources': ['decl:N.bound'],
            'models': {'exact': {'cost': 'At most $k$ calls.'}, 'standard': {'cost': 'At most $2k$ instructions.'}},
            'cost_sources': ['decl:N.bound'],
        }
        self.page('ordinary.md', '::: implementation\n' + yaml.safe_dump(program) + '::: end-implementation\n',
                  kind='implementation', id='ordinary', algorithm='lanczos', title='Ordinary Lanczos',
                  arithmetic_models=[{'id': 'exact', 'arithmetic': 'exact'}, {'id': 'standard', 'arithmetic': 'standard'}])
        explorer = Explorer(self.site, self.content)
        page = explorer.pages['implementation:lanczos/ordinary']
        body = explorer.render_body(page)
        self.assertIn('<section class="theorem-input" id="exposed-cap-input"', body)
        self.assertIn('Computed internally', body)
        self.assertIn('Cost evidence', body)
        self.assertIn('data-theorem-picker', body)
        self.assertIn('data-theorem-model="standard"', body)
        self.assertNotIn('implementation-results', body)
        self.assertNotIn('theorem-result', body)
        page.body = page.body.replace('::: implementation\n', '::: implementation-theorem\n').replace(
            '::: end-implementation\n', '::: end-implementation-theorem\n')
        with self.assertRaisesRegex(ValueError, 'result needs a title'):
            explorer.render_body(page)

    def test_arithmetic_model_choices_reject_missing_or_unknown_statements(self):
        models = [{'id': 'exact', 'title': 'Exact arithmetic'}, {'id': 'rounded', 'title': 'Rounded arithmetic'}]
        for body, message in [
            ('{{ generated:arithmetic-model-selector }}\n', 'every arithmetic model'),
            ('::: model other\nUnknown.\n::: end-model\n', 'unknown arithmetic model'),
            ('::: model exact\nExact.\n::: end-model\n::: model rounded\nRounded.\n::: end-model\n', 'exactly one selector'),
        ]:
            self.page('ordinary.md', body, kind='implementation', id='ordinary', algorithm='lanczos',
                      title='Ordinary Lanczos', arithmetic_models=models)
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, message):
                explorer = Explorer(self.site, self.content)
                explorer.render_body(explorer.pages['implementation:lanczos/ordinary'])

    def test_theory_and_component_dependency_cycles_are_rejected(self):
        self.page('spectral.md', kind='theory', id='spectral', title='Spectral theory', parents=['spectral'])
        with self.assertRaisesRegex(ValueError, 'Cycle in parents'):
            load_pages(self.content)
        self.page('spectral.md', kind='theory', id='spectral', title='Spectral theory')
        self.page('lanczos.md', kind='algorithm', id='lanczos', title='Lanczos', uses=['lanczos'])
        with self.assertRaisesRegex(ValueError, 'Cycle in uses'):
            load_pages(self.content)

    def test_family_contains_methods_and_methods_own_implementations(self):
        self.page('family.md', '{{ generated:algorithms }}', kind='family', id='krylov',
                  title='Krylov methods', tasks=['eigenvalues'])
        self.page('eigenvalues.md', '{{ generated:families }}\n\n{{ generated:algorithms }}',
                  kind='task', id='eigenvalues', title='Eigenvalues')
        self.page('lanczos.md', '{{ generated:implementations }}\n\n{{ generated:families }}',
                  kind='algorithm', id='lanczos', title='Lanczos', families=['krylov'],
                  tasks=['eigenvalues', 'functions'])
        self.page('ordinary.md', '{{ generated:mathematical-method }}', kind='implementation',
                  id='ordinary', algorithm='lanczos', title='Ordinary Lanczos')
        Explorer(self.site, self.content).build()
        task = (self.site / 'tasks/eigenvalues/index.html').read_text()
        self.assertIn('/explore/families/krylov/', task)
        self.assertNotIn('/explore/algorithms/lanczos/', task)
        other_task = (self.site / 'tasks/functions/index.html').read_text()
        self.assertIn('/explore/algorithms/lanczos/', other_task)
        family = (self.site / 'families/krylov/index.html').read_text()
        self.assertIn('/explore/algorithms/lanczos/', family)
        self.assertNotIn('/implementations/', family)
        method = (self.site / 'algorithms/lanczos/index.html').read_text()
        self.assertIn('/algorithms/lanczos/implementations/ordinary/', method)
        implementation = (self.site / 'algorithms/lanczos/implementations/ordinary/index.html').read_text()
        self.assertIn('href="/explore/algorithms/lanczos/"', implementation)
        old = (self.site / 'algorithms/lanczos/variants/ordinary/index.html').read_text()
        self.assertIn('location.search+location.hash', old)

    def test_unknown_relationship_and_duplicate_route_are_rejected(self):
        self.page('bad.md', kind='algorithm', id='bad', title='Bad', tasks=['missing'])
        with self.assertRaisesRegex(ValueError, 'unknown tasks'):
            load_pages(self.content)
        (self.content / 'bad.md').unlink()
        self.page('duplicate.md', kind='algorithm', id='lanczos', title='Duplicate')
        with self.assertRaisesRegex(ValueError, 'duplicate identity or route'):
            load_pages(self.content)

    def test_unsourced_wrong_kind_admitted_and_unknown_statements_are_rejected(self):
        for block, error in [
            ('::: theorem name="Unproved"\nA claim.\n:::', 'must name a library'),
            ('::: definition decl:N.bound\nA definition.\n:::', 'kind disagrees'),
            ('::: theorem result:missing\nA claim.\n:::', 'Unknown result'),
        ]:
            self.page('bad.md', block, kind='theory', id='bad', title='Bad')
            with self.assertRaisesRegex(ValueError, error):
                Explorer(self.site, self.content).build()
        d = self.records['declarations']['N.bound']
        d['admission_reported'] = True
        (self.api / 'declarations/N.bound.json').write_text(json.dumps({'record': d}))
        self.page('bad.md', '::: theorem decl:N.bound\nA claim.\n:::', kind='theory', id='bad', title='Bad')
        with self.assertRaisesRegex(ValueError, 'admitted declaration'):
            Explorer(self.site, self.content).build()

    def test_markdown_supports_code_math_and_nested_lists(self):
        rendered = markdown('1. First\n   - Nested\n\n`$literal$` and $Ax=b$.')
        self.assertIn('<ol>', rendered)
        self.assertIn('<ul>', rendered)
        self.assertIn('<code>$literal$</code>', rendered)
        self.assertIn('Ax=b', rendered)
        self.assertNotIn('\\mathbf', rendered)
        self.assertIn(r'\mathbf U^{\mathsf H}', markdown(r'$\mathbf U^{\mathsf H}$'))
        self.assertNotIn(r'\mathsf \mathbf', markdown(r'$\mathbf U^{\mathsf H}$'))

    def test_statements_have_stable_links_and_distinguish_arithmetic_models(self):
        body = ''.join('<section data-cg-model="' + model + '"><article class="explorer-card cg-result" '
                       'aria-label="Theorem (Convergence)"><p>A bound.</p></article></section>'
                       for model in ['exact', 'relative'])
        linked = statement_links(body)
        for model in ['exact', 'relative']:
            identifier = model + '-theorem-convergence'
            self.assertIn('id="' + identifier + '"', linked)
            self.assertIn('href="?model=' + model + '#' + identifier + '"', linked)
        self.page('statement.md', '## Guarantees\n\n::: theorem result:bound name="Readable bound"\nA bound.\n:::',
                  kind='theory', id='bound', title='Bound')
        Explorer(self.site, self.content).build()
        page = (self.site / 'theory/bound/index.html').read_text()
        self.assertIn('<details class="explorer-section" open id="section-guarantees">', page)
        self.assertIn('id="theorem-bound"', page)
        self.assertRegex(page, r'<a href="/explore/statements/[^/]+/">Readable bound</a>')
        self.assertNotIn('View theorem', page)
        self.assertNotIn('Copy link', page)
