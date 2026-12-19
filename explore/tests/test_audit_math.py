"""Named-math coverage must follow rendered evidence and documented source changes."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from audit_math import audit_math
from audit_routines import report as routine_report


class MathCoverageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name)
        (self.source / 'NLAlib').mkdir()
        (self.source / 'NLAlib.lean').write_text('import NLAlib.Alpha\n')
        (self.source / 'NLAlib/Alpha.lean').write_text('/-- A bound.\nResult: bound\n-/\n/-- A method.\nAlgorithm: sample-method\n-/\n')
        paths = ['NLAlib.lean', 'NLAlib/Alpha.lean']
        self.data = {'commit': 'a' * 40, 'modules': [{'name': p[:-5].replace('/', '.'), 'path': p} for p in paths],
                     'sourceHashes': {p: hashlib.sha256((self.source / p).read_bytes()).hexdigest() for p in paths},
                     'decls': [{'name': 'N.bound', 'doc': 'A bound.\nResult: bound', 'signature': 'N.bound : True'},
                               {'name': 'N.method', 'doc': 'A method.\nAlgorithm: sample-method', 'signature': 'N.method : Nat'}]}
        self.page = SimpleNamespace(kind='algorithm', meta={'id': 'sample', 'library_algorithm': 'sample-method'},
                                    body='{{ generated:results }}', url='/explore/algorithms/sample/')
        records = {'results': {'bound': {'primary': 'N.bound'}},
                   'declarations': {'N.bound': {'results': ['bound']}, 'N.method': {'results': []}},
                   'modules': {'NLAlib': {}, 'NLAlib.Alpha': {}}}
        self.explorer = SimpleNamespace(pages={'algorithm:sample': self.page}, records=records, selection=lambda p: (['bound'], []))

    def test_routine_audit_counts_distinct_results_owned_by_analyses(self):
        data = {'commit': self.data['commit'], 'decls': [dict(self.data['decls'][0], kind='theorem')]}
        analysis = SimpleNamespace(kind='analysis', meta={'algorithm': 'sample', 'id': 'exact'},
                                   body='::: theorem result:bound name="Bound"\nA bound.\n:::')
        pages = {'algorithm:sample': self.page, 'analysis:sample/exact': analysis}
        text, _ = routine_report(data, pages)
        self.assertIn('index.md) | 1 | `N.bound`', text)
        analysis.body = '{{ generated:results }}'
        analysis.meta['result_prefixes'] = ['bound']
        self.assertEqual(routine_report(data, pages)[0], text)
        self.page.meta['result_ids'] = ['bound']
        self.assertEqual(routine_report(data, pages)[0], text)

    def test_section_links_resolve_the_rendered_page_and_fragment(self):
        from audit_organization import section_issues
        (self.source / 'index.html').write_text(
            '<a href="/explore/method/?model=exact#cost">Cost</a>'
            '<a href="#retired">Old bookmark</a><a href="https://example.org/#external">Site</a>')
        (self.source / 'method').mkdir()
        (self.source / 'method/index.html').write_text('<h2 id="cost">Cost</h2>')
        explorer = SimpleNamespace(site=self.source, pages={
            'home': SimpleNamespace(path='', key='home'),
            'method': SimpleNamespace(path='method', key='method')})
        self.assertEqual(list(section_issues(explorer)), ['home: missing section #retired'])

    def test_unused_metadata_does_not_count_as_visible_math(self):
        self.assertEqual(audit_math(self.explorer, self.data, self.source)['issues'], [])
        self.page.body = 'An introduction with no results section.'
        result = audit_math(self.explorer, self.data, self.source)
        self.assertIn('unplaced named results', {i['check'] for i in result['issues']})

    def test_source_bound_component_accounts_for_a_tagged_method(self):
        self.page.meta.pop('library_algorithm')
        self.page.body += '\n::: definition decl:N.method name="Component"\nA checked interface.\n:::'
        self.assertEqual(audit_math(self.explorer, self.data, self.source)['issues'], [])

    def test_model_scoped_viewer_evidence_counts_as_placement_and_binding(self):
        self.page.meta.pop('library_algorithm')
        self.page.body = """::: implementation-theorem
algorithm_sources: [decl:N.method]
models:
  exact:
    sources: [result:bound]
::: end-implementation-theorem"""
        baseline = {'decls': [dict(d, signature='old') for d in self.data['decls']]}
        result = audit_math(self.explorer, self.data, self.source, baseline=baseline)
        self.assertEqual(result['issues'], [])
        self.assertEqual(result['continuity']['authored_bindings_with_changed_signature'],
                         ['N.bound', 'N.method'])

    def test_linked_statement_must_render_the_extracted_signature(self):
        self.explorer.site = self.source / 'site'
        self.explorer.records['declarations']['N.bound']['signature'] = 'N.bound : a < b'
        placement = self.explorer.site / 'algorithms/sample/index.html'
        placement.parent.mkdir(parents=True)
        detail = self.explorer.site / 'statements/bound/index.html'
        detail.parent.mkdir(parents=True)
        placement.write_text('<a href="/explore/statements/bound/">The bound</a>')
        detail.write_text('<pre><code>N.bound : <a href="/definition">a</a> &lt; b</code></pre>')
        self.assertEqual(audit_math(self.explorer, self.data, self.source)['issues'], [])
        detail.write_text('<p>N.bound : a &lt; b</p><pre>N.bound : a ≤ b</pre>')
        self.assertEqual(audit_math(self.explorer, self.data, self.source)['issues'],
                         [{'check': 'missing rendered theorem evidence', 'items': ['bound']}])

    def test_disappearing_declaration_requires_a_resolved_rename(self):
        baseline = {'commit': 'b' * 40, 'decls': [{'name': 'N.old', 'doc': 'Result: bound', 'signature': 'N.old : True'}]}
        result = audit_math(self.explorer, self.data, self.source, baseline=baseline)
        self.assertIn('unaccounted removed declaration', {i['check'] for i in result['issues']})
        renames = self.source / 'renames'
        renames.mkdir()
        (renames / 'math.json').write_text(json.dumps({'renames': [{'old': 'N.old', 'new': 'N.bound'}], 'statementChanged': ['N.bound']}))
        result = audit_math(self.explorer, self.data, self.source, baseline=baseline, renames=renames)
        self.assertEqual(result['issues'], [])
        self.assertTrue(result['continuity']['renamed_declarations'][0]['statement_changed'])

    def test_published_results_require_explicit_retirement_evidence(self):
        published = self.source / 'published'
        api = published / 'api/v1'
        (api / 'declarations').mkdir(parents=True)
        (api / 'results').mkdir()
        (api / 'manifest.json').write_text(json.dumps({'snapshot': {'commit': 'b' * 40}}))
        (api / 'declarations/N.legacy.json').write_text(json.dumps({'record': {
            'id': 'N.legacy', 'module': 'NLAlib.Legacy', 'kind': 'theorem'}}))
        (api / 'results/old-runtime.json').write_text(json.dumps({'record': {
            'id': 'old-runtime', 'declarations': ['N.legacy']}}))
        renames = self.source / 'renames'
        renames.mkdir()
        mapping = renames / '2026-11-ops-modules.json'
        mapping.write_text(json.dumps({'from_commit': 'b' * 40, 'retired_modules': ['NLAlib.Legacy']}))
        result = audit_math(self.explorer, self.data, self.source, renames=renames, published_baseline=published)
        self.assertEqual(result['issues'], [])
        self.assertEqual(len(result['published_baseline']['retired_execution_result_groups']), 1)
        mapping.write_text(json.dumps({'from_commit': 'b' * 40, 'retired_modules': []}))
        result = audit_math(self.explorer, self.data, self.source, renames=renames, published_baseline=published)
        self.assertIn('unaccounted published result IDs', {i['check'] for i in result['issues']})
