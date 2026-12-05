"""Discovery, model completeness and published evidence for stored algorithms."""
import json
import os
from pathlib import Path
import unittest

from content_pages import load_pages, MODEL_BLOCK
from statement_sources import STATEMENT


CONTENT = Path(__file__).resolve().parents[1] / 'content'
IMPLEMENTATIONS = {
    'hessenberg-reduction/bottom-up',
    'hessenberg-reduction/with-accumulator',
    'golub-kahan/full-reorthogonalization',
    'newton-schulz-sign/capped',
    'preconditioned-conjugate-gradient/stored-rounded-zero-start',
}


class ExtendedImplementationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = load_pages(CONTENT)

    def test_implementations_are_discoverable_under_existing_methods(self):
        for identity in IMPLEMENTATIONS:
            with self.subTest(implementation=identity):
                page = self.pages['implementation:' + identity]
                method = self.pages['algorithm:' + page.meta['algorithm']]
                self.assertIn('{{ generated:implementations }}', method.body)
                self.assertTrue(method.meta['tasks'])
                self.assertIn('{{ generated:implementation-source }}', page.body)
                self.assertTrue(page.meta['implementation_declarations'])

    def test_multi_model_pages_populate_every_offered_model(self):
        for identity in IMPLEMENTATIONS:
            page = self.pages['implementation:' + identity]
            models = page.meta['arithmetic_models']
            if len(models) > 1:
                with self.subTest(implementation=identity):
                    blocks = list(MODEL_BLOCK.finditer(page.body))
                    self.assertEqual({m['id'] for m in models}, {b[1] for b in blocks})
                    self.assertTrue(all(b[2].strip() for b in blocks))


@unittest.skipUnless(os.environ.get('NLA_DENSE_DATA') and os.environ.get('NLA_DENSE_SOURCE'),
                     'set NLA_DENSE_DATA and NLA_DENSE_SOURCE for published-evidence checks')
class ExtendedPublishedEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from build import validate_sources, whole_definitions
        cls.data = json.loads(Path(os.environ['NLA_DENSE_DATA']).read_text())
        source = Path(os.environ['NLA_DENSE_SOURCE'])
        if not validate_sources(cls.data, source):
            raise AssertionError('Stored algorithm evidence requires matching sources')
        whole_definitions(cls.data['decls'], source)
        cls.declarations = {d['name']: d for d in cls.data['decls']}
        cls.pages = load_pages(CONTENT)

    def test_source_disclosures_and_statement_kinds(self):
        for identity in IMPLEMENTATIONS:
            page = self.pages['implementation:' + identity]
            for name in page.meta['implementation_declarations']:
                with self.subTest(implementation=identity, definition=name):
                    declaration = self.declarations[name]
                    self.assertNotEqual(declaration['kind'], 'theorem')
                    self.assertFalse(declaration['sorry'])
                    self.assertTrue(declaration['_definition_source_verified'])
                    self.assertRegex(declaration['statement'], r'(?m):=|^\s*\|[^\n]*=>')
            for match in STATEMENT.finditer(page.body):
                if match[2] != 'decl':
                    continue
                with self.subTest(implementation=identity, evidence=match[3]):
                    declaration = self.declarations[match[3]]
                    self.assertFalse(declaration['sorry'])
                    if match[1] == 'theorem':
                        self.assertEqual(declaration['kind'], 'theorem')


if __name__ == '__main__':
    unittest.main()
