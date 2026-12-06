"""Discovery, model completeness and published evidence for stored algorithms."""
import json
import os
from pathlib import Path
import unittest

import yaml

from content_pages import load_pages
from theorem_viewer import BLOCK, render, source_refs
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

    def test_finite_statement_and_source_follow_the_selected_extraction(self):
        page = self.pages['implementation:newton-schulz-sign/capped']
        data = {
            'id': 'sample', 'title': 'Sample', 'input': 'Input', 'output': 'Output',
            'assumptions': 'Hypotheses', 'accuracy': 'Base guarantee', 'cost': 'Cost',
            'sources': ['decl:Base'], 'finite_execution': {
                'source': 'decl:Finite', 'statement': 'Fits the heap and instruction limits.'},
        }
        body = yaml.safe_dump(data)
        block = '::: implementation-theorem\n' + body + '::: end-implementation-theorem'
        def evidence(ref):
            name = ref.split(':')[1]
            return {'id': name}, '<code>' + name + '</code>'

        for available in (False, True):
            declarations = {'Finite': {'kind': 'theorem'}} if available else {}
            output, _, sources = render(body, page, lambda text: '<p>' + text + '</p>', evidence,
                                        declarations)
            self.assertIn('Base guarantee', output)
            self.assertEqual('Fits the heap' in output, available)
            self.assertEqual('Finite' in sources, available)
            self.assertEqual(('decl', 'Finite') in list(source_refs(block, declarations)), available)
        data['finite_execution'] = [data['finite_execution'], {'source': 'decl:Other', 'statement': 'Second bound'}]
        output, _, sources = render(yaml.safe_dump(data), page, lambda text: '<p>' + text + '</p>',
                                    evidence, {'Other': {'kind': 'theorem'}})
        self.assertIn('Second bound', output)
        self.assertNotIn('Fits the heap', output)
        self.assertEqual(sources, {'Base', 'Other'})
        with self.assertRaisesRegex(ValueError, 'must cite a theorem'):
            render(body, page, lambda text: '<p>' + text + '</p>', evidence, {'Finite': {'kind': 'def'}})

    def test_implementations_are_discoverable_under_existing_methods(self):
        for identity in IMPLEMENTATIONS:
            with self.subTest(implementation=identity):
                page = self.pages['implementation:' + identity]
                method = self.pages['algorithm:' + page.meta['algorithm']]
                self.assertIn('{{ generated:implementations }}', method.body)
                self.assertTrue(method.meta['tasks'])
                self.assertIn('{{ generated:implementation-source }}', page.body)
                self.assertTrue(page.meta['implementation_declarations'])

    def test_ready_implementation_headlines_cover_the_declared_models(self):
        for page in self.pages.values():
            if page.kind != 'implementation' or page.meta.get('status') != 'ready':
                continue
            with self.subTest(page=page.key):
                viewers = [yaml.safe_load(match[1]) for match in BLOCK.finditer(page.body)]
                self.assertTrue(viewers, 'ready implementation needs a headline theorem')
                self.assertEqual(viewers[0].get('label'), 'Main theorem')
                preamble = page.body.split('::: implementation-theorem', 1)[0]
                self.assertNotRegex(preamble, r'(?m)^## ')
                models = {model['id'] for model in page.meta['arithmetic_models']}
                presented = {model for viewer in viewers for model in viewer.get('models', {})}
                if len(models) > 1 or presented:
                    self.assertEqual(presented, models)
                for viewer in viewers:
                    for variant in viewer.get('models', {}).values() or [{}]:
                        self.assertTrue(variant.get('sources') or viewer.get('sources'))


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
