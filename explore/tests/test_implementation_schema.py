from pathlib import Path
import unittest

from content_pages import load_pages
from implementation_schema import load, dump
from refresh_implementation import refresh


class SchemaTests(unittest.TestCase):
    def test_all_ready_records_rebuild_without_drift(self):
        pages = load_pages(Path(__file__).resolve().parents[1] / 'content')
        for page in pages.values():
            if page.kind == 'implementation' and page.meta['status'] == 'ready':
                with self.subTest(page=page.key):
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
