"""Discovery, model completeness and published evidence for stored algorithms."""
import json
import os
import re
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory

import yaml

from content_pages import load_pages
from theorem_viewer import BLOCK, render, source_refs, theorem_data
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

    def test_colbrook_selector_uses_only_programs_in_the_extraction(self):
        page = self.pages['implementation:spectral-subdivision/colbrook']
        meta = page.meta['arithmetic_models']
        program = meta[1]['requires_program']
        body = BLOCK.search(page.body)[1]

        def evidence(ref):
            return {'id': ref}, '<code>' + ref + '</code>'

        dense_theorem = 'NLAlib.SpectralSubdivision.schurProgram_resources_of_execBounded'
        linked_theorem = 'NLAlib.SpectralSubdivision.runScalarTyped_resources'
        for available, bounded in ((False, False), (False, True), (True, True)):
            with self.subTest(linked=available, bounded=bounded):
                declarations = {dense_theorem: {'kind': 'theorem'}} if bounded else {}
                if available:
                    declarations.update({program: {'kind': 'def'}, linked_theorem: {'kind': 'theorem'}})
                output, _, _ = render(body, page, lambda s: '<p>' + s + '</p>', evidence, declarations)
                self.assertEqual('value="scalar-linked"' in output, available)
                self.assertEqual('is unavailable in this library snapshot' in output, not available)
                self.assertIn('Library signature · Dense Ops', output)
                self.assertNotIn('output check accepts', output)
                self.assertEqual('Real arithmetic' in output, available)
                refs = list(source_refs(page.body, declarations, meta))
                self.assertEqual(('decl', program) in refs, available)
                self.assertEqual(('decl', dense_theorem) in refs, bounded)
                self.assertEqual(('decl', linked_theorem) in refs, available)
                self.assertEqual('For every returned bounded run' in output, bounded)
                self.assertEqual('On every returned scalar-linked run' in output, available)

        for available in (False, True):
            decls = {'NLAlib.Ops.matrixTrsmFn': {'kind': 'def'}} if available else {}
            table = theorem_data(body, decls)['models']['dense-ops']['operations'][0]['operations']
            self.assertEqual(any(row['name'] == 'Right upper triangular solve' for row in table), available)
            direct = next(row for row in table if row['name'] == 'Direct scalar arithmetic')
            division = next(row for row in direct['operations'] if row['name'] == 'Division')
            self.assertEqual(division['count'], '$O(1)$' if available else '$O(n^2 b^2)$')

        only_linked = yaml.safe_load(body)
        del only_linked['models']['dense-ops']
        output, _, _ = render(yaml.safe_dump(only_linked), page, lambda s: '<p>' + s + '</p>',
                              evidence, {})
        self.assertIn('is unavailable in this library snapshot', output)
        self.assertNotIn('id="checked-subdivision-operation-counts"', output)
        with self.assertRaisesRegex(ValueError, 'must name a program definition'):
            render(body, page, lambda s: '<p>' + s + '</p>', evidence, {program: {'kind': 'theorem'}})

    def test_colbrook_displays_the_interface_and_worst_case_bounds(self):
        page = self.pages['implementation:spectral-subdivision/colbrook']
        body = BLOCK.search(page.body)[1]
        theorem = theorem_data(body)
        dense = theorem['models']['dense-ops']
        self.assertNotIn('## Worked example', page.body)
        self.assertNotIn('diagnostic tape', body)
        self.assertEqual(len(dense['output']), 3)
        for row in dense['input'] + dense['output']:
            self.assertTrue(row['name'] and row['type'])
        output, _, _ = render(body, page, lambda s: '<p>' + s + '</p>',
                              lambda ref: ({'id': ref}, '<code>' + ref + '</code>'))
        for label in ('Input', 'Output'):
            self.assertIn('<table aria-label="' + label + '">', output)
        self.assertIn('<th scope="col">Total work</th>', output)
        self.assertIn('<h5>Operation costs</h5>', output)
        total, = dense['operations']
        mul, qr, direct, overhead = total['operations']
        self.assertEqual(total['name'], 'Total work')
        self.assertEqual([row['name'] for row in direct['operations']],
                         ['Addition', 'Subtraction', 'Multiplication', 'Division', 'Negation', 'Square root'])
        self.assertIn('theorem-cost-disclosure" open>', output)
        self.assertEqual([mul['name'], qr['name']], ['Matrix multiplication', 'Full QR'])
        for kernel in (mul, qr):
            self.assertEqual(kernel['count'], r'$O(n^3 b^2)$')
        self.assertIn(r'C_{\rm mul}(1+\max\{a,e,d\}^3)', mul['guarantee'])
        self.assertIn(r'C_{\rm qr}(1+m^3)', qr['guarantee'])
        self.assertIn('300n^3+978n^2+117n', total['guarantee'])
        scalar = theorem['models']['scalar-linked']
        self.assertIn('Linked operations', scalar['algorithm'])
        self.assertIn('decl:NLAlib.SpectralSubdivision.scalarTable', scalar['algorithm_sources'])
        for variant, formats in ((dense, ['Scalar words', 'Unsigned index words', 'Kernel workspace']),
                                 (scalar, ['Scalar words', 'Unsigned index words'])):
            self.assertEqual([row['name'] for row in variant['peak_by_format']], formats)
            self.assertNotIn('storage', variant)
            self.assertNotIn('cost', variant)
        self.assertIn('Peak live storage by type', output)
        self.assertIn('Parameter definitions</summary>', output)
        for term in (r'L=2H', r'c=\ell', r'\gamma=\widehat', r'g=8\cdot'):
            self.assertIn(term, dense['parameter_definitions'])
        self.assertIn('Optional output certificate', page.body)
        self.assertIn('checkedRun', page.body)

    def test_colbrook_radius_guarantees_follow_the_model_and_snapshot(self):
        page = self.pages['implementation:spectral-subdivision/colbrook']
        body = BLOCK.search(page.body)[1]
        radius = 'NLAlib.SpectralSubdivision.schurWithRadius_success'
        relative = 'NLAlib.SpectralSubdivision.relativeSchur_success'
        old = theorem_data(body)
        self.assertIn('Worst-case work', old['title'])
        self.assertNotIn(r'1-p', old['models']['dense-ops']['accuracy'])
        self.assertNotIn('decl:' + radius, old['models']['dense-ops']['sources'])
        current = theorem_data(body, {radius, relative})
        dense = current['models']['dense-ops']
        self.assertIn('decl:' + radius, dense['sources'])
        self.assertIn('decl:' + relative, dense['sources'])
        self.assertIn(r'1-p', dense['accuracy'])
        self.assertIn(r'\delta R', dense['accuracy'])
        self.assertIn(r'\delta\|\mathbf A\|_2', dense['accuracy'])
        self.assertTrue(any(row['name'] == '$R$' for row in dense['input']))
        self.assertIn('L=204b', dense['assumptions'])
        self.assertIn('c=110b', dense['assumptions'])
        self.assertIn('accuracy contracts', current['models']['scalar-linked']['accuracy'])
        self.assertNotIn('open claim', page.body)
        scalar = current['models']['scalar-linked']
        self.assertFalse(any(row['name'] == '$R$' for row in scalar['input']))
        self.assertNotIn('parameter_definitions', scalar)

    def test_shah_separates_supplied_radius_and_automatic_scaling(self):
        page = self.pages['implementation:spectral-bisection/shah']
        body = BLOCK.search(page.body)[1]
        radius = 'NLAlib.SpectralBisection.bisectionWithRadius_success'
        relative = 'NLAlib.SpectralBisection.relativeBisection_success'
        current = theorem_data(body, {radius, relative})
        model = current['models']['float-machine']
        self.assertIn(r'2\delta R', current['accuracy'])
        self.assertIn(r'\delta/3', current['accuracy'])
        self.assertIn(r'\delta\|\mathbf{A}\|_2', model['accuracy'])
        self.assertIn('decl:' + radius, model['sources'])
        self.assertIn('decl:' + relative, model['sources'])
        old = theorem_data(body)['models']['float-machine']
        self.assertNotIn('accuracy', old)
        self.assertNotIn('decl:' + relative, old['sources'])
        total, = model['operations']
        self.assertEqual([row['name'] for row in total['operations'][:2]],
                         ['Matrix multiplication', 'Full QR'])
        self.assertEqual(len(model['peak_by_format']), 1)

    def test_main_theorem_requires_named_interfaces_and_sourced_pseudocode(self):
        page = self.pages['implementation:spectral-subdivision/colbrook']
        original = yaml.safe_load(BLOCK.search(page.body)[1])
        for field in ('input', 'output', 'algorithm', 'storage'):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'main theorem'):
                data = original.copy()
                if field in ('input', 'output'):
                    data['models'] = {name: {**model, field: 'Unstructured interface.'}
                                      for name, model in data['models'].items()}
                elif field == 'storage':
                    data['models'] = {'dense-ops': {k: v for k, v in data['models']['dense-ops'].items()
                                                    if k not in {'storage', 'memory_notes', 'peak_memory', 'peak_by_format'}}}
                else:
                    del data[field]
                    data['models'] = {name: {k: v for k, v in model.items() if k != field}
                                      for name, model in data['models'].items()}
                render(yaml.safe_dump(data), page, lambda s: '<p>' + s + '</p>',
                       lambda ref: ({'id': ref}, '<code>' + ref + '</code>'))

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

    def test_colbrook_inventory_matches_the_library_constructors(self):
        page = self.pages['implementation:spectral-subdivision/colbrook']
        variants = theorem_data(BLOCK.search(page.body)[1], self.declarations)['models']
        groups = ('MatrixOp', 'ScalarOp', 'IndexOp', 'SampleOp', 'CmpTst', 'IdxTst', 'Bookkeeping')
        constructors = {}
        for name in groups:
            decl = self.declarations['NLAlib.Ops.' + name]
            path = Path(os.environ['NLA_DENSE_SOURCE'], *decl['module'].split('.')).with_suffix('.lean')
            lines = path.read_text().splitlines()[decl['line'] - 1:decl['endLine'] + 1]
            members = re.findall(r'^\s*\| (\w+)', '\n'.join(lines), re.M)
            self.assertTrue(members, name)
            constructors[name] = {name + '.' + member for member in members}

        def references(rows):
            names = set()
            for row in rows:
                names.update(re.findall(r'`(\w+\.\w+)`', row['guarantee']))
                names.update(references(row.get('operations', [])))
            return names

        wanted = set().union(*(values for name, values in constructors.items() if name != 'MatrixOp'))
        self.assertEqual(references(variants['scalar-linked']['operations']), wanted)
        kernel_names = {row['name'] for row in variants['dense-ops']['operations'][0]['operations']}
        self.assertEqual('Right upper triangular solve' in kernel_names, 'MatrixOp.trsm' in constructors['MatrixOp'])
        self.assertIn('Matrix multiplication', [row['name'] for row in variants['dense-ops']['operations'][0]['operations']])
        self.assertIn('Full QR', [row['name'] for row in variants['dense-ops']['operations'][0]['operations']])

    def test_preferred_profiles_follow_the_library_snapshot(self):
        from content_pages import Explorer
        from types import SimpleNamespace
        registry = self.data.get('operationModels')
        with TemporaryDirectory() as folder:
            api = Path(folder)
            explorer = SimpleNamespace(api=api, records={'declarations': {
                name: {'url': '/explore/library/declarations/' + name + '/'} for name in self.declarations}})
            self.assertIn('predates', Explorer.operation_models(explorer))
            if registry is None:
                return
            (api / 'operation-models.json').write_text(json.dumps(registry))
            output = Explorer.operation_models(explorer)
        dense = registry['dense']
        self.assertEqual(set(dense['kernels']), set(registry['members'][dense['signature']]))
        self.assertIn('MatrixOp.qr', output)
        self.assertIn('IsQRErr', output)
        self.assertIn('Hermitian', output)
        for profile in registry['profiles'].values():
            self.assertIn(profile['title'], output)
            for name in profile['sources'] + profile['operations'] + profile['queries']:
                self.assertIn('/declarations/' + name + '/', output)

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
