from pathlib import Path
import unittest

from content_pages import load_pages
from implementation_schema import dump, load, validate_layout, validate_models
from theorem_viewer import BLOCK
from refresh_implementation import refresh


class SchemaTests(unittest.TestCase):
    def test_all_ready_records_rebuild_without_drift(self):
        pages = load_pages(Path(__file__).resolve().parents[1] / 'content')
        for page in pages.values():
            if page.kind == 'implementation' and page.meta['status'] == 'ready':
                with self.subTest(page=page.key):
                    self.assertNotIn('renderer', page.meta)
                    self.assertNotIn('generated:cg-', page.body)
                    text = page.source.read_text()
                    self.assertEqual(refresh(text), text)

    def test_wrong_group_and_duplicate_keys(self):
        for invalid in ('work:\n  storage: []', 'models:\n  exact:\n    space:\n      operations: []',
                        'id: first\nid: second', 'result:\n  accuracy: one\n  accuracy: two'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                load('schema: implementation/v1\n' + invalid)

    def test_lossy_edits_rejected(self):
        with self.assertRaises(ValueError):
            dump({'id': 'sample', 'typo': 'text'})

    def test_conditionals_survive_reconstruction(self):
        data = {'id': 'test', 'models': {'exact': {'accuracy': {
            'if_declaration': 'NLAlib.Sample', 'present': 'verified', 'absent': 'pending'}}}}
        self.assertEqual(load(dump(data)), data)

    def test_only_secondary_programs_can_use_a_subset_of_models(self):
        data = {'models': {'exact': {}}}
        with self.assertRaises(ValueError):
            validate_models(data, {'exact', 'rounded'}, secondary=False)
        validate_models(data, {'exact', 'rounded'}, secondary=True)
        with self.assertRaises(ValueError):
            validate_models(data, {'rounded'}, secondary=True)

    def test_supplement_ownership(self):
        record = '::: implementation\nschema: implementation/v1\nid: main\n::: end-implementation\n'
        for extra in ('## Algorithm\n', '## @analysis Costs\n', '## @procedure\n## @procedure\n',
                      '## @variant Missing\n', record, '## @results\n' + record):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                validate_layout(record + extra, BLOCK)
        validate_layout(record + '## @variant Integer launch\n' + record, BLOCK)

    def test_shared_styles_are_independent_of_result_ids(self):
        web = Path(__file__).resolve().parents[1] / 'web'
        for sheet in web.glob('*.css'):
            with self.subTest(sheet=sheet.name):
                self.assertNotRegex(sheet.read_text(), r'\[data-result-id\s*=')
