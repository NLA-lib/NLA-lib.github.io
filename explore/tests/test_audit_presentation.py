import json
from pathlib import Path
import tempfile
import unittest

from audit_presentation import changes, review_candidates, snapshot


class PresentationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)
        self.registry = self.site / 'api/v1/editorial-pages.json'
        self.registry.parent.mkdir(parents=True)
        self.entry = dict(kind='implementation', uid='sample', url='/explore/algorithms/test/',
                          source='test.md', status='ready', source_sha256='abc',
                          resolved_body_sha256='abc')
        self.page = self.site / 'algorithms/test/index.html'
        self.page.parent.mkdir(parents=True)
        self.page.write_text('<h2>Costs</h2><section class="theorem-field theorem-operation-counts">'
                             '<div data-theorem-model="exact"><pre>value <b>A</b></pre></div>'
                             '</section><h2>Costs</h2>')

    def capture(self):
        self.registry.write_text(json.dumps({'schema_version': 1, 'pages': [self.entry]}))
        return snapshot(self.site)

    def test_layout_and_evidence_can_change_without_source_edits(self):
        before = self.capture()
        self.assertEqual(before['pages']['sample']['headings'], ['Costs', 'Costs'])
        self.assertEqual(before['pages']['sample']['rendered_model_ids'], ['exact'])
        self.assertEqual(list(changes(before, self.capture())), [])
        self.page.write_text(self.page.read_text().replace('section', 'details')
                             .replace('>A<', '>B<'))
        after = self.capture()
        self.assertEqual(after['pages']['sample']['work_sections'], ['disclosure'])
        self.assertEqual(list(changes(before, after)),
                         ['/explore/algorithms/test/  work_sections, preformatted_text'])

    def test_saved_snapshot_detects_shared_changes_and_missing_pages(self):
        before = json.loads(json.dumps(self.capture(), sort_keys=True))
        self.entry['resolved_body_sha256'] = 'def'
        (self.site / 'explore.css').write_text('h2 { color: blue; }')
        self.assertEqual(list(changes(before, self.capture())), [
            'Shared asset changed  explore.css',
            '/explore/algorithms/test/  resolved_body_sha256'])
        self.page.unlink()
        with self.assertRaises(FileNotFoundError):
            self.capture()

    def test_review_flags_only_related_placeholders_and_repeated_headings(self):
        self.entry['algorithm'] = 'test'
        report = self.capture()
        report['pages']['other'] = dict(report['pages']['sample'], status='placeholder',
                                        headings=[], url='/other/')
        self.assertEqual(list(review_candidates(report)), [
            'Repeated heading  /explore/algorithms/test/  Costs (2)',
            'Placeholder with ready sibling  /other/'])
        report['pages']['other']['algorithm'] = 'different'
        self.assertEqual(len(list(review_candidates(report))), 1)

    def test_route_without_uid_and_redirect_review(self):
        self.entry.pop('uid')
        before = self.capture()
        self.assertIn(self.entry['url'], before['pages'])
        self.assertEqual(list(changes(before, dict(before, pages={}))),
                         ['Removed  /explore/algorithms/test/'])
        self.entry['url'] = '/explore/../outside/'
        with self.assertRaises(ValueError):
            self.capture()
