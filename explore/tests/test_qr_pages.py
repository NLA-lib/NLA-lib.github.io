"""Discovery and source boundaries for the QR coverage pass.

Optional evidence checks use the same matching snapshot as the dense page tests.
"""
import json
import os
from pathlib import Path
import unittest

from content_pages import load_pages, MODEL_BLOCK
from statement_sources import STATEMENT


CONTENT = Path(__file__).resolve().parents[1] / 'content'
METHODS = {'qr', 'gram-schmidt', 'householder-qr', 'givens-hessenberg-qr'}
OLD_UIDS = {
    'algorithm:qr': '5ef0210b-79e1-51fb-8b4a-e3af2ab9dd4c',
    'implementation:gram-schmidt/classical': '1ff7dad6-8f30-56f4-9dbc-fd7d1b049af1',
    'implementation:gram-schmidt/modified': 'b1de29e7-6914-5ba0-8297-0b309905a35a',
    'implementation:gram-schmidt/two-pass-basis-extension': 'de2c07b8-baa8-51a2-9367-3e18260f4814',
}


def qr_pages(pages):
    return [page for page in pages.values()
            if (page.kind == 'algorithm' and page.meta['id'] in METHODS)
            or (page.kind == 'implementation' and page.meta.get('algorithm') in METHODS)]


class QrDiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = load_pages(CONTENT)

    def test_existing_identities_and_factorization_discovery(self):
        for identity, uid in OLD_UIDS.items():
            self.assertEqual(self.pages[identity].meta['uid'], uid)
        task = self.pages['task:matrix-factorizations']
        discovered = {name for group in task.meta['groups'] for name in group['algorithms']}
        self.assertLessEqual(METHODS, discovered)
        for name in METHODS:
            self.assertIn('matrix-factorizations', self.pages['algorithm:' + name].meta['tasks'])

    def test_all_offered_models_have_populated_blocks(self):
        for page in qr_pages(self.pages):
            models = page.meta.get('arithmetic_models', [])
            if len(models) <= 1:
                continue
            with self.subTest(page=page.key):
                blocks = list(MODEL_BLOCK.finditer(page.body))
                self.assertEqual({model['id'] for model in models}, {block[1] for block in blocks})
                self.assertTrue(all(block[2].strip() for block in blocks))


@unittest.skipUnless(os.environ.get('NLA_DENSE_DATA') and os.environ.get('NLA_DENSE_SOURCE'),
                     'set NLA_DENSE_DATA and NLA_DENSE_SOURCE for published-evidence checks')
class QrPublishedEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from build import validate_sources, whole_definitions
        cls.data = json.loads(Path(os.environ['NLA_DENSE_DATA']).read_text())
        if not validate_sources(cls.data, Path(os.environ['NLA_DENSE_SOURCE'])):
            raise AssertionError('QR evidence requires fingerprint-verified sources')
        whole_definitions(cls.data['decls'], Path(os.environ['NLA_DENSE_SOURCE']))
        cls.declarations = {declaration['name']: declaration for declaration in cls.data['decls']}
        cls.pages = load_pages(CONTENT)

    def test_listings_are_verified_definitions_and_statements_are_not_admitted(self):
        for page in qr_pages(self.pages):
            for name in page.meta.get('implementation_declarations', []):
                with self.subTest(page=page.key, listing=name):
                    declaration = self.declarations[name]
                    self.assertNotEqual(declaration['kind'], 'theorem')
                    self.assertFalse(declaration['sorry'])
                    self.assertTrue(declaration['_definition_source_verified'])
                    self.assertIn(':=', declaration['statement'])
            for match in STATEMENT.finditer(page.body):
                if match[2] != 'decl':
                    continue
                with self.subTest(page=page.key, evidence=match[3]):
                    declaration = self.declarations[match[3]]
                    self.assertFalse(declaration['sorry'])
                    if match[1] == 'theorem':
                        self.assertEqual(declaration['kind'], 'theorem')


if __name__ == '__main__':
    unittest.main()
