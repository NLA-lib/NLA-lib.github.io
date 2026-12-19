"""Discovery, model completeness and published evidence for stored algorithms."""
import json
import os
import re
import subprocess
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory

import yaml

from content_pages import load_pages
from theorem_viewer import BLOCK, model_available, render, selector_model_label, spectral_oracle_signature, source_refs, theorem_data, validate_inventory
from statement_sources import STATEMENT


CONTENT = Path(__file__).resolve().parents[1] / 'content'
IMPLEMENTATIONS = {
    'hessenberg-reduction/bottom-up',
    'hessenberg-reduction/with-accumulator',
    'golub-kahan/full-reorthogonalization',
    'matrix-sign-newton-schulz/capped',
    'preconditioned-conjugate-gradient/stored-rounded-zero-start',
}


class ExtendedImplementationTests(unittest.TestCase):
    def test_additive_bounds_follow_the_certificate_in_each_snapshot(self):
        from theorem_viewer import certified_bounds
        alg = 'N.algorithm'
        bounded = 'NLAlib.Ops.Algorithm.BoundedBy'
        records = {alg: {'statement_callers': ['flops', 'reads', 'other', 'helper', 'correct']},
                   'flops': {'kind': 'theorem', 'statement_dependencies': [alg, bounded]},
                   'reads': {'kind': 'theorem', 'statement_dependencies': [bounded, alg]},
                   'other': {'kind': 'theorem', 'statement_dependencies': ['N.other', bounded]},
                   'helper': {'kind': 'def', 'statement_dependencies': [alg, bounded]},
                   'correct': {'kind': 'theorem', 'statement_dependencies': [alg]}}
        self.assertEqual(certified_bounds(alg, records), ['flops', 'reads'])
        self.assertEqual(certified_bounds(alg, {alg: {}}), [])
        block = ("::: implementation-theorem\n"
                 "certified_model: {profile: exact, algorithm: N.algorithm}\n"
                 "::: end-implementation-theorem")
        self.assertEqual(list(source_refs(block, records)),
                         [('decl', alg), ('decl', 'flops'), ('decl', 'reads')])
        self.assertEqual(list(source_refs(block, records, legacy_profiles=set())), [])

    @classmethod
    def setUpClass(cls):
        cls.pages = load_pages(CONTENT)

    def test_batched_signature_requires_the_library_operations_and_tape(self):
        core = 'NLAlib.Ops.RealKernels.DenseSpectralOracleOp'
        access = 'NLAlib.Ops.RealKernels.denseSpectralOracle'
        tape = 'NLAlib.LowRank.Gaussian.Operation'
        routine = 'NLAlib.LowRank.Gaussian.rsvdFactors'
        records = {
            core: {'proof_or_value_dependencies': ['NLAlib.Ops.BatchedOperatorOp',
                                                   'NLAlib.Ops.RealKernels.DenseSpectralOp']},
            access: {'signature': 'model : Ops.AccessModel Ops.RealKernels.DenseSpectralOracleOp Ops.CmpTst P'},
            tape: {'proof_or_value_dependencies': [core, 'NLAlib.Ops.SampleOp']},
            routine: {'kind': 'def', 'signature': 'f : Ops.Routine LowRank.Gaussian.Operation Ops.CmpTst'},
        }
        self.assertEqual(spectral_oracle_signature(routine, records), (tape, access))
        records[tape]['proof_or_value_dependencies'].pop()
        with self.assertRaisesRegex(ValueError, 'signature'):
            spectral_oracle_signature(routine, records)
        records[routine]['signature'] = 'f : Ops.Routine Ops.RealKernels.DenseSpectralOracleOp Ops.CmpTst'
        self.assertEqual(spectral_oracle_signature(routine, records), (core, access))
        records[core]['proof_or_value_dependencies'].remove('NLAlib.Ops.BatchedOperatorOp')
        with self.assertRaisesRegex(ValueError, 'signature'):
            spectral_oracle_signature(routine, records)

    def test_tape_certificate_needs_both_constructors_and_the_actual_routine(self):
        from theorem_viewer import certified_profile
        core = 'NLAlib.Ops.RealKernels.SpectralPrices.model'
        extension = 'NLAlib.Ops.AccessModel.withSamples'
        supplied = 'NLAlib.LowRank.Oracle.rsvdFactors'
        sampled = 'NLAlib.LowRank.Gaussian.rsvdFactors'
        binding = {'profile': 'sampled', 'algorithm': 'NLAlib.Gaussian.algorithm'}
        record = {'kind': 'def', 'statement_dependencies': [core, extension, sampled],
                  'signature': 'Gaussian.algorithm : Ops.Algorithm ((price.model inputs A).withSamples draw) S'}
        records = {binding['algorithm']: record,
                   core: {'certificate_profiles': {'base': ('Base', (core,))}},
                   extension: {'certificate_profiles': {'sampled': ('Sampling', (extension, core))}}}
        sources = ['decl:' + sampled, 'decl:' + supplied]
        self.assertEqual(certified_profile(binding, records, sources), ('sampled', 'Sampling'))
        from theorem_viewer import model_evidence
        data = {'models': {'tape': {'certified_model': binding, 'algorithm_sources': sources,
                                    'finite_execution': {'source': 'decl:Run', 'statement': 'Terminates.'}}}}
        record['statement_callers'] = ['Price']
        records['Price'] = {'kind': 'theorem', 'statement_dependencies': [
            binding['algorithm'], 'NLAlib.Ops.Algorithm.BoundedBy']}
        self.assertEqual(model_evidence(data, {'id': 'tape'}, records), 'sampled · additive bound')
        records['Run'] = {'kind': 'theorem'}
        self.assertEqual(model_evidence(data, {'id': 'tape'}, records),
                         'sampled · additive bound · finite execution')
        self.assertEqual(model_evidence(data, {'id': 'other'}, records), '')
        with self.assertRaises(ValueError):
            certified_profile(binding, records, sources[::-1])
        with self.assertRaises(ValueError):
            certified_profile({**binding, 'profile': 'base'}, records, sources)
        record['statement_dependencies'].remove(extension)
        with self.assertRaises(ValueError):
            certified_profile(binding, records, sources)

    def test_krylov_links_add_accounting_only_to_the_exact_model(self):
        for family, name, old, routine in [
            ('conjugate-gradient', 'ordinary', 'batched', 'cg'),
            ('conjugate-gradient', 'full-reorthogonalization', 'batched-reorthogonalization', 'reorthCG'),
            ('preconditioned-conjugate-gradient', 'standard', 'batched', 'PCG.solve'),
            ('lanczos', 'ordinary', 'batched', 'lanczos'),
            ('lanczos', 'full-reorthogonalization', 'batched-reorthogonalization', 'reorthLanczos'),
        ]:
            with self.subTest(routine=routine):
                key = 'implementation:' + family + '/'
                self.assertEqual(self.pages[key + old].meta['superseded_by'], name)
                self.assertNotIn('implementation_groups', self.pages['algorithm:' + family].meta)
                body = BLOCK.search(self.pages[key + name].body)['body']
                original = theorem_data(body)
                self.assertNotIn('resource_bounds', original.get('models', {}).get('exact', original))
                source = 'NLAlib.Krylov.Oracle.' + routine
                data = theorem_data(body, {source + '_oracleCost'})
                exact = data.get('models', {}).get('exact', data)
                self.assertIn('decl:' + source + '_meets', exact['sources'])
                self.assertIn('decl:' + source + '_oracleCost', exact['cost_sources'])
                self.assertIn('decl:' + source, exact['algorithm_sources'])
                counts = {r['name']: r['count'] for r in exact['resource_bounds']}
                products = '$k$' if family == 'lanczos' else '$k+1$'
                self.assertEqual(counts['Forward products'], products)
                self.assertEqual(counts['Adjoint products'], '$0$')
                self.assertIn('Local arithmetic', counts)
                if routine == 'PCG.solve':
                    self.assertEqual(counts['Passes over the system matrix'], '$k+1$')
                    self.assertEqual(counts['Preconditioner passes'], '$k+1$')
                else:
                    self.assertEqual(counts['Passes'], products)
                for model, fields in data.get('models', {}).items():
                    if model != 'exact':
                        self.assertNotIn('resource_bounds', fields)
                self.assertTrue({'Output entries', 'Peak scratch entries'} <= {r['name'] for r in exact['storage']})

    def test_matrix_oracle_pages_link_execution_and_separate_passes_from_products(self):
        cases = {
            'arnoldi/ordinary': ('k', 'k', '0'),
            'gmres/batched': ('k', 'k', '0'),
            'minres/full-orthogonalization': ('k', 'k', '0'),
            'golub-kahan/batched': ('2q', 'qb', 'qb'),
            'hutchpp/batched': ('2', r'2k+\ell', '0'),
            'girard-hutchinson/batched': ('N', 'N', '0'),
        }
        for key, expected in cases.items():
            with self.subTest(page=key):
                page = self.pages['implementation:' + key]
                routine = page.meta['implementation_declarations'][0]
                certificate = routine + '_oracleCost'
                self.assertEqual(page.meta['requires_certificate'], certificate)
                data = theorem_data(BLOCK.search(page.body)['body'])
                exact = data['models']['exact']
                self.assertIn('decl:' + routine + '_meets', exact['sources'])
                self.assertIn('decl:' + certificate, exact['cost_sources'])
                counts = {op['name']: op['count'] for op in exact['operations']}
                passes = 'Passes'
                if key.startswith('preconditioned-'):
                    passes = 'Passes over the system matrix'
                    self.assertEqual(counts['Preconditioner passes'], '$k+1$')
                for name, value in zip((passes, 'Forward products', 'Adjoint products'), expected):
                    self.assertEqual(counts[name], '$' + value + '$')
                self.assertIn('Local arithmetic', counts)
                self.assertEqual({row['name'] for row in exact['storage']}, {'Output entries', 'Peak scratch entries'})

    def test_automatic_shah_resources_follow_the_selected_program(self):
        page = self.pages['implementation:hermitian-spectral-bisection/shah-eigh-automatic-scaling']
        data = theorem_data(BLOCK.search(page.body)['body'])
        for key, variant in data['models'].items():
            with self.subTest(model=key):
                total, = variant['operations']
                self.assertTrue(total['total'])
                selected = next(m for m in page.meta['arithmetic_models'] if m['id'] == key)
                validate_inventory(variant['operations'], selected['operation_signature'])
                self.assertEqual(total['unit'], 'ops')
                self.assertIn(r'{n+\log_2(1/\varepsilon)}{\delta}', total['count'])
                self.assertIn('cells', variant['peak_memory'])
                self.assertIn('4n^2+O(n)', variant['storage'][0]['count'])
                self.assertEqual('E(n)' in variant['peak_memory'], key == 'supplied-kernels')
                self.assertEqual('T(n)' in total['count'], key == 'supplied-kernels')

    def test_automatic_shah_charges_setup_and_uses_the_adaptive_resource_theorem(self):
        page = self.pages['implementation:hermitian-spectral-bisection/shah-eigh-automatic-scaling']
        data = theorem_data(BLOCK.search(page.body)['body'])
        self.assertEqual(len(data['input']), 3)
        self.assertIn('For each request', data['algorithm'])
        self.assertIn(r'2\sqrt{k}\,c_N u', data['precision_conditions'])
        self.assertNotIn(r'\Omega', data['precision_conditions'])
        self.assertIn('$L=n+4a+32$', data['models']['supplied-kernels']['parameter_definitions'])
        for model, variant in data['models'].items():
            theorem = 'adaptiveScalar_resources' if model == 'classical-dense' else 'adaptiveDense_resources'
            self.assertIn('decl:NLAlib.SpectralBisection.RelativeAutomatic.' + theorem, variant['cost_sources'])
            self.assertIn('58+13(i+j)', variant['work_breakdown_note'])
            self.assertIn('two scratch cells', variant['storage'][1]['details'])
            self.assertIn('zero branch', variant['work_breakdown_note'])
            self.assertEqual(variant['corollary']['source'].split('.')[-1], theorem.replace('resources', 'zero'))
        kernel = data['models']['supplied-kernels']
        kernels = kernel['operations'][0]['operations'][0]
        qr = next(row for row in kernels['operations'] if row['primitive'] == 'full-qr')
        self.assertIn('sum', qr['calls']['aggregate_work'])
        self.assertIn('T(i)+T(j)', kernel['cost'])

    def test_automatic_shah_precision_and_scoped_counts(self):
        page = self.pages['implementation:hermitian-spectral-bisection/shah-eigh-automatic-scaling']
        data = theorem_data(BLOCK.search(page.body)['body'])
        headline = (r'\log_2(1/u)\ge 86+4\log_2(1/\varepsilon)+3\log_2(1/\delta)'
                    r'+9\log_2(2n+4L+72)+\log_2 K')
        self.assertIn(headline, data['assumptions'])
        self.assertNotIn('2n+A+B+64', data['assumptions'])
        self.assertNotIn('146n', data['assumptions'])
        self.assertIn('24(n+1)^2+48n^2', data['models']['classical-dense']['precision_bound'])
        self.assertNotIn(r'\mu_M', data['assumptions'])
        supplied = data['models']['supplied-kernels']
        self.assertIn(headline, supplied['assumptions'])
        self.assertIn(r'\mu_M(n)+\mu_Q(n)', supplied['assumptions'])
        self.assertIn('Hermitian completion', supplied['parameter_definitions'])
        for variant in data['models'].values():
            self.assertIn(r'\rceil+74+\log_2(KS^3/\delta)', variant['precision_bound'])
            self.assertIn('decl:NLAlib.SpectralBisection.RelativeAutomatic.precisionBits_le_log_request',
                          variant['sources'])
        def leaves(rows):
            for row in rows:
                if 'operations' in row:
                    yield from leaves(row['operations'])
                else:
                    yield row
        for model, variant in data['models'].items():
            ops = {row['primitive']: row for row in leaves(variant['operations'])}
            self.assertIn('2 subtractions', ops['subtraction']['phase_count'])
            self.assertIn(r'n^2', ops['gaussian-draws']['count'])
            self.assertNotIn(r'n^2', ops['uniform-draws']['count'])
            self.assertEqual(ops['tape-draw']['count'], '$0$')
            if model == 'supplied-kernels':
                self.assertIn('2s_k', ops['full-qr']['calls']['multiplicity'])
            self.assertTrue(any(ref.endswith('_sketchTape') for ref in variant['sources']))

    def test_shah_model_selector_origin_follows_the_linked_program_check(self):
        page = self.pages['implementation:hermitian-spectral-bisection/shah-eigh']
        supplied, scalar = page.meta['arithmetic_models']
        self.assertIn('aria-label="Custom model"', selector_model_label(supplied, {}))
        self.assertEqual(selector_model_label(scalar, {}), 'Standard real scalar arithmetic')
        source = scalar['library_model']
        declarations = {name: {} for name in source.values()}
        declarations[source['program']] = {'kind': 'def', 'signature': source['program'] + ' : Ops.Program Op Tst 3 5'}
        conclusion = f'Ops.StdModel.checkCalls {source["program"]} Ops.StdModel.CallGroups.sampled'
        declarations[source['check']] = {'kind': 'theorem', 'signature':
            f'{source["check"]} : {conclusion} = true'}
        self.assertIn('>Library</span>', selector_model_label(scalar, declarations))
        for invalid in (f'{source["check"]} : {conclusion} = false',
                        f'{source["check"]} (h : False) : {conclusion} = true'):
            with self.subTest(signature=invalid):
                declarations[source['check']]['signature'] = invalid
                with self.assertRaisesRegex(ValueError, 'must certify standard scalar calls'):
                    selector_model_label(scalar, declarations)

    def test_automatic_driver_uses_relative_arithmetic(self):
        page = self.pages['implementation:hermitian-spectral-bisection/shah-eigh-automatic-scaling']
        scalar, kernels = page.meta['arithmetic_models']
        self.assertEqual(scalar['library_model']['declaration'], 'NLAlib.Ops.StdModel')
        self.assertEqual(scalar['library_model']['program'], scalar['requires_program'])
        self.assertEqual(kernels['requires_program'], 'NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense')
        self.assertNotIn('BinaryPrograms', page.body)
        for theorem in ('adaptiveScalar_sketchTape', 'adaptiveDense_sketchTape', 'ParameterPrecision',
                        'ParameterPrecision.crossings', 'requestSetup_work', 'requestDriver'):
            self.assertIn('RelativeAutomatic.' + theorem, page.body)
        source = scalar['library_model']
        declarations = {name: {} for name in source.values()}
        declarations[source['program']] = {
            'kind': 'def', 'signature': source['program'] + ' : Ops.AdaptiveProgram Op Tst 1 5'}
        sig = f'{source["check"]} : Ops.StdModel.checkAdaptiveCalls {source["program"]} .sampled = true'
        declarations[source['check']] = {'kind': 'theorem', 'signature': sig}
        self.assertIn('>Library</span>', selector_model_label(scalar, declarations))
        declarations[source['check']]['signature'] = sig.replace('checkAdaptiveCalls', 'checkCalls')
        with self.assertRaisesRegex(ValueError, 'must certify standard scalar calls'):
            selector_model_label(scalar, declarations)
        self.assertNotIn('success probability are open', page.body)

    def test_algorithm_certificate_binds_model_guarantee_and_implementation(self):
        from theorem_viewer import certified_profile
        binding = {'profile': 'scalar-index-exact', 'algorithm': 'NLAlib.LU.Test.algorithm'}
        cert = {'kind': 'def', 'signature': 'LU.Test.algorithm : Ops.Algorithm (LU.Test.model M) S',
                'statement_dependencies': ['NLAlib.Ops.ExactModel'],
                'proof_or_value_dependencies': ['NLAlib.LU.factor']}
        alias = {'proof_or_value_dependencies': ['NLAlib.Ops.ScalarIndex.model']}
        profile = {'catalog_profiles': {'scalar-index-exact': ('Exact scalar arithmetic and indices.', 'NLAlib.Ops.ExactModel')}}
        records = {binding['algorithm']: cert, 'NLAlib.LU.Test.model': alias,
                   'NLAlib.Ops.ScalarIndex.model': profile}
        source = ['decl:NLAlib.LU.factor']
        self.assertEqual(certified_profile(binding, records, source)[0], binding['profile'])
        self.assertIsNone(certified_profile(binding, records, source, legacy_profiles={'scalar-index'}))
        with self.assertRaisesRegex(ValueError, 'cited implementation'):
            certified_profile(binding, records, ['decl:NLAlib.LU.factorPartial'])
        with self.assertRaisesRegex(ValueError, 'registered model'):
            certified_profile({**binding, 'profile': 'exact-blas'}, records, source)
        cert['statement_dependencies'] = []
        with self.assertRaisesRegex(ValueError, 'ExactModel'):
            certified_profile(binding, records, source)

    def test_operation_models_page_lists_only_the_library_registry(self):
        body = self.pages['index:operation-models'].body
        self.assertEqual(re.findall(r'{{ generated:([^} ]+) }}', body), ['operation-models'])

    def test_analysis_requires_checked_evidence_for_the_selected_model(self):
        from copy import deepcopy
        page = deepcopy(self.pages['implementation:matrix-sign-newton-schulz/capped'])
        model = page.meta['arithmetic_models'][0]
        page.meta['arithmetic_models'] = [model]
        model['analyses'] = ['method/exact', 'method/background']
        binding = {'source': 'decl:Bridge', 'application': 'Use step m.'}
        model['analysis_bindings'] = {'method/exact': binding}
        body = yaml.safe_dump({
            'id': 'sample', 'title': 'Sample', 'input': 'Input', 'output': 'Output',
            'assumptions': 'Hypotheses', 'accuracy': 'Base guarantee', 'cost': 'Cost',
            'sources': ['decl:Bridge'],
        })
        def show(record):
            return render(body, page, str, lambda ref: ({'id': ref[5:]}, 'proof'),
                          {'Bridge': record, 'Other': {'kind': 'theorem'}},
                          shared_analysis=lambda ref: (ref, 'Shared results'))[0]

        output = show({'kind': 'theorem'})
        self.assertEqual(output.count('Shared results'), 2)
        self.assertEqual(output.count('Use step m.'), 1)
        self.assertEqual(output.count('Related theory.'), 1)
        for record in [{'kind': 'def'}, {'kind': 'theorem', 'admission_reported': True}]:
            with self.assertRaisesRegex(ValueError, 'checked theorem'):
                show(record)
        binding['source'] = 'decl:Other'
        with self.assertRaisesRegex(ValueError, 'checked theorem'):
            show({'kind': 'theorem'})

    def test_cg_identification_and_specialized_bounds(self):
        page = self.pages['implementation:conjugate-gradient/ordinary']
        models = theorem_data(BLOCK.search(page.body)['body'])['models']
        self.assertNotIn('Chebyshev', models['exact']['accuracy'])
        self.assertNotIn(r'\sqrt', models['exact']['accuracy'])
        for key in ('relative', 'stored-scalar'):
            self.assertIn('12000', models[key]['accuracy'])
            self.assertIn('135', models[key]['accuracy'])
        self.assertIn('Attainable true-residual accuracy', str(models['stored-scalar']['finite_execution']))
        for name in ['ordinary', 'full-reorthogonalization']:
            page = self.pages['implementation:conjugate-gradient/' + name]
            exact = next(m for m in page.meta['arithmetic_models'] if m['id'] == 'exact')
            self.assertIn('conjugate-gradient/exact', exact['analysis_bindings'])

    def test_finite_statement_and_source_follow_the_selected_extraction(self):
        page = self.pages['implementation:matrix-sign-newton-schulz/capped']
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
        page = self.pages['implementation:complex-schur-spectral-subdivision/colbrook-schur']
        meta = page.meta['arithmetic_models']
        program = meta[1]['requires_program']
        body = BLOCK.search(page.body)['body']

        def evidence(ref):
            return {'id': ref}, '<code>' + ref + '</code>'

        dense_theorem = 'NLAlib.SpectralSubdivision.schurProgram_resources_of_execBounded'
        linked_theorem = 'NLAlib.SpectralSubdivision.runScalarTyped_resources'
        for available, bounded in ((False, False), (False, True), (True, True)):
            with self.subTest(linked=available, bounded=bounded):
                declarations = {dense_theorem: {'kind': 'theorem'}} if bounded else {}
                if available:
                    declarations.update({program: {'kind': 'def', 'signature': program + ' : Ops.Program Op Tst 3 5'}, linked_theorem: {'kind': 'theorem'}})
                output, _, _ = render(body, page, lambda s: '<p>' + s + '</p>', evidence, declarations)
                self.assertEqual('value="scalar-linked"' in output, available)
                self.assertEqual('is unavailable in this library snapshot' in output, not available)
                self.assertIn('Adversarial relative real scalar arithmetic with supplied matrix kernels', output)
                self.assertNotIn('output check accepts', output)
                self.assertEqual('Real scalar arithmetic' in output, available)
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
        with self.assertRaisesRegex(ValueError, r'must name an Ops\.Program or Ops\.AdaptiveProgram definition'):
            render(body, page, lambda s: '<p>' + s + '</p>', evidence, {program: {'kind': 'theorem'}})

    def test_colbrook_displays_the_interface_and_worst_case_bounds(self):
        page = self.pages['implementation:complex-schur-spectral-subdivision/colbrook-schur']
        body = BLOCK.search(page.body)['body']
        theorem = theorem_data(body)
        dense = theorem['models']['dense-ops']
        self.assertNotIn('## Worked example', page.body)
        self.assertNotIn('diagnostic tape', body)
        self.assertEqual([row['name'] for row in dense['output']], [r'$\mathbf Q,\mathbf T$', '$f$'])
        for row in dense['input'] + dense['output']:
            self.assertTrue(row['name'] and row['type'])
        output, _, _ = render(body, page, lambda s: '<p>' + s + '</p>',
                              lambda ref: ({'id': ref}, '<code>' + ref + '</code>'))
        for label in ('Input', 'Output'):
            self.assertIn('<table aria-label="' + label + '">', output)
        self.assertIn('Work per call', output)
        self.assertIn('<h3>Total work</h3>', output)
        total, = dense['operations']
        mul, qr, direct, overhead = total['operations']
        self.assertEqual(total['name'], 'Total work')
        self.assertEqual([row['name'] for row in direct['operations']],
                         ['Addition', 'Subtraction', 'Multiplication', 'Division', 'Negation', 'Square root'])
        self.assertIn('<div class="theorem-total-work"><p>', output)
        self.assertIn('<details class="theorem-section-breakdown"><summary>Breakdown</summary>', output)
        self.assertEqual([mul['name'], qr['name']], ['Matrix multiplication', 'Full QR'])
        for kernel in (mul, qr):
            self.assertEqual(kernel['count'], r'$O(n^3 b^2)$')
        self.assertIn(r'C_{\rm mul}(1+\max\{a,e,d\}^3)', mul['guarantee'])
        self.assertIn(r'C_{\rm qr}(1+m^3)', qr['guarantee'])
        self.assertIn('300n^3+978n^2+117n', total['guarantee'])
        scalar = theorem['models']['scalar-linked']
        self.assertIn('Linked operations', scalar['algorithm'])
        self.assertIn('decl:NLAlib.SpectralSubdivision.scalarTable', scalar['algorithm_sources'])
        for variant, formats in ((dense, ['Resident buffers', 'Program scratch', 'Supplied kernel workspace']),
                                 (scalar, ['Resident buffers', 'Program scratch'])):
            self.assertEqual([row['name'] for row in variant['storage']], formats)
            self.assertIn('$b=', variant['cost'])
        self.assertIn(r'36n^2+4n+21+E', dense['peak_memory'])
        self.assertIn(r'52n^2+6n+105', scalar['peak_memory'])
        self.assertIn('<h3>Peak memory</h3>', output)
        self.assertIn('Optional output certificate', page.body)
        self.assertIn('checkOutput', page.body)

    def test_colbrook_native_schedule_and_verified_givens(self):
        page = self.pages['implementation:complex-schur-spectral-subdivision/colbrook-schur']
        body = BLOCK.search(page.body)['body']
        native = 'NLAlib.SpectralSubdivision.conservativeSchur_success'
        givens = 'NLAlib.SpectralSubdivision.conservativeSchur_givens_success'
        old = theorem_data(body)['models']['dense-ops']
        self.assertNotIn(r'1-p', old['accuracy'])
        self.assertNotIn('decl:' + native, old['sources'])
        current = theorem_data(body, {native, givens})['models']
        dense = current['dense-ops']
        self.assertIn('decl:' + native, dense['sources'])
        self.assertIn('decl:' + givens, dense['sources'])
        self.assertIn(r'1-p', dense['accuracy'])
        self.assertIn(r'\mathbf A_0', dense['accuracy'])
        self.assertIn(r'b=\lceil\log_2(64n/(\delta p))\rceil', dense['assumptions'])
        self.assertIn('L=204b', dense['assumptions'])
        self.assertIn('c=110b', dense['assumptions'])
        self.assertFalse(any(row['name'] == '$R$' for row in dense['input']))
        self.assertIn('2nLc+6nL+2L', dense['operations'][0]['operations'][1]['calls']['multiplicity'])
        scalar = current['scalar-linked']
        self.assertIn('fully linked scalar program remains open', scalar['accuracy'])
        self.assertIn(r'\mu_{\rm qr}(d)', scalar['accuracy'])
        self.assertEqual(scalar['input'], dense['input'])
        scalar_theorem = 'NLAlib.SpectralSubdivision.conservativeSchur_scalar_success'
        linked = theorem_data(body, {native, givens, scalar_theorem})['models']['scalar-linked']
        self.assertIn(r'1-p', linked['accuracy'])
        self.assertIn('product and checked-solve contracts are hypotheses', linked['accuracy'])
        self.assertIn('decl:' + scalar_theorem, linked['sources'])

    def test_shah_separates_supplied_radius_and_automatic_scaling(self):
        page = self.pages['implementation:hermitian-spectral-bisection/shah-eigh']
        body = BLOCK.search(page.body)['body']
        radius = 'NLAlib.SpectralBisection.bisectionWithRadius_success'
        relative = 'NLAlib.SpectralBisection.relativeBisection_success'
        current = theorem_data(body, {radius, relative})
        model = current['models']['float-machine']
        partitioned = 'NLAlib.SpectralBisection.partitionedBisectionAlgorithm'
        sharp = theorem_data(body, {partitioned})['models']
        abstract_total, = sharp['float-machine']['operations']
        self.assertIn('T(n)', abstract_total['count'])
        self.assertIn('10^6', abstract_total['guarantee'])
        self.assertIn('n^3', model['operations'][0]['count'])
        self.assertIn('n^3', sharp['classical-dense']['operations'][0]['count'])
        self.assertIn('(n+1)^2', sharp['float-machine']['work_breakdown_note'])
        for variant in sharp.values():
            self.assertIn('decl:' + partitioned, variant['cost_sources'])
        self.assertIn(r'2\delta R', current['accuracy'])
        self.assertIn(r'\delta/3', current['accuracy'])
        inputs = [entry['name'] for entry in current['input']]
        self.assertIn('$L,c$', inputs)
        self.assertIn(r'$\beta$', inputs)
        supplied_work = model['operations'][0]['count']
        self.assertIn('L+1', supplied_work)
        self.assertIn('c+1', supplied_work)
        self.assertNotIn(r'\log', supplied_work)
        self.assertNotIn('corollary', model)
        group, = self.pages['algorithm:hermitian-spectral-bisection'].meta['implementation_groups']
        self.assertEqual(group['implementations'], [page.meta['id'], 'shah-eigh-automatic-scaling'])
        output = render(body, page, lambda text: '<p>' + text + '</p>',
                        lambda ref: ({'id': ref}, '<code>' + ref + '</code>'), {radius, relative})[0]
        statement = output.split('id="counted-diagonalization-accuracy"', 1)[1].split('id="counted-diagonalization-sources"', 1)[0]
        self.assertNotIn('Automatic scaling', statement)
        self.assertLess(statement.index('Newton–Schulz cap'), statement.index('With probability at least'))
        for section in ('input', 'output', 'pseudocode'):
            self.assertIn(f'<section class="theorem-{section}"', output)
        self.assertIn('<h3>Operation contracts</h3>', output)
        self.assertNotIn('relativeBisection_success', output)
        self.assertIn('decl:' + radius, model['sources'])
        old = theorem_data(body)['models']['float-machine']
        self.assertNotIn('accuracy', old)
        self.assertNotIn('decl:' + relative, old['sources'])
        total, = model['operations']
        self.assertEqual([row['name'] for row in total['operations'][:2]],
                         ['Matrix multiplication', 'Full QR'])
        self.assertIn('machine-word cells', model['peak_memory'])
        self.assertEqual([row['name'] for row in model['storage']], ['Input and output buffers', 'Peak scratch'])
        contracts = output.split('id="counted-diagonalization-operation-guarantees"', 1)[1].split('id="counted-diagonalization-accuracy"', 1)[0]
        self.assertIn(r'\mathbf{A}\mathbf{B}-\mathbf{C}', contracts)
        self.assertLess(output.index('id="counted-diagonalization-operation-guarantees"'),
                        output.index('id="counted-diagonalization-algorithm"'))
        costs = output.split('id="counted-diagonalization-operation-counts"', 1)[1].split('id="counted-diagonalization-memory"', 1)[0]
        self.assertIn('<h3>Total work</h3>', costs)
        self.assertIn('<summary>Breakdown</summary>', costs)
        self.assertIn('<summary><span>Addition</span>', costs)
        self.assertIn('<strong>Work per call</strong> 1 op</p>', costs)
        memory = output.split('id="counted-diagonalization-memory"', 1)[1].split('id="counted-diagonalization-cost-sources"', 1)[0]
        self.assertIn('<h3>Peak memory</h3>', memory)
        self.assertLess(memory.index('machine-word cells'), memory.index('<summary>Breakdown</summary>'))


    def test_kernel_call_counts_and_weighted_work(self):
        page = self.pages['implementation:hermitian-spectral-bisection/shah-eigh']
        data = theorem_data(BLOCK.search(page.body)['body'])
        def output():
            return render(yaml.safe_dump(data), page, lambda text: '<p>' + text + '</p>',
                          lambda ref: ({'id': ref}, '<code>' + ref + '</code>'))[0]

        html = output()
        self.assertNotIn('aria-label="Abstract calls by operand shape"', html)
        total, = data['models']['float-machine']['operations']
        prices = re.findall(r'<p><strong>Work per call</strong> (.*?)</p>', html)
        for charge, symbol in zip(total['operations'][:2], (r'T_{\rm MM}', r'T_{\rm QR}')):
            self.assertIn(symbol, charge['count'])
            self.assertIn(charge['calls']['price'], prices)
            self.assertIn(symbol, charge['calls']['price'])
            self.assertIn(charge['calls']['multiplicity'], html.split('<summary>Breakdown</summary>', 1)[1])
        self.assertNotIn('Use in this routine', html)
        self.assertNotIn(r'w_{\rm MM}', html)
        self.assertNotIn('$H=', html)
        self.assertIn('<summary><span>Addition</span>', html)
        self.assertIn('<span class="theorem-breakdown-count">$1$</span>', html)
        for model in data['models'].values():
            subtotal, = model['operations']
            for entry in [subtotal, *subtotal['operations']]:
                self.assertEqual(entry['unit'], 'ops')
                self.assertNotIn('amounts', entry)
        self.assertIn(r'\sum_i k_i^2\le n^2', total['guarantee'])
        dense = data['models']['classical-dense']
        self.assertNotIn('T_', dense['operations'][0]['count'])
        self.assertNotIn('E(n)', dense['peak_memory'])
        self.assertFalse(any('calls' in entry for entry in dense['operations'][0]['operations']))
        total['unit'] = 'flops'
        with self.assertRaisesRegex(ValueError, 'single total in ops'):
            output()
        total['unit'] = 'ops'
        other = self.pages['implementation:complex-schur-spectral-subdivision/colbrook-schur']
        other_html = render(BLOCK.search(other.body)['body'], other, lambda text: '<p>' + text + '</p>',
                            lambda ref: ({'id': ref}, '<code>' + ref + '</code>'))[0]
        self.assertIn(r't_{\rm mul}(a,e,d)', other_html)
        self.assertIn(r'C_{\rm mul}', other_html)
        self.assertIn('Work across calls', other_html)
        kernel = total['operations'][1]
        for key in ('shape', 'multiplicity', 'price'):
            with self.subTest(key=key):
                saved = kernel['calls'].pop(key)
                with self.assertRaises(ValueError):
                    output()
                kernel['calls'][key] = saved
        kernel['charge'] = 'instructions'
        with self.assertRaisesRegex(ValueError, 'kernel charges'):
            output()
        kernel['charge'] = 'kernel'
        total['operations'].reverse()
        with self.assertRaisesRegex(ValueError, 'before instruction charges'):
            output()

        page = self.pages['implementation:lanczos/ordinary']
        data = theorem_data(BLOCK.search(page.body)['body'])
        axpy = data['models']['oracle-blas']['operations'][1]['operations'][1]
        self.assertIn('One length-$n$ AXPY', output())
        self.assertIn(axpy['count'], output())
        self.assertIn(r'$\leq k$ matvec calls · ', output())
        self.assertIn('>Other work</em>', output())

        page = self.pages['implementation:conjugate-gradient/ordinary']
        data = theorem_data(BLOCK.search(page.body)['body'])
        cg = output()
        self.assertIn(r'$\leq k$ matvec calls · $\leq 7k+3$ vector calls · $O(k+1)$ scalar and control instructions', cg)
        self.assertIn(r'$\leq k+1$ matvec calls · $\leq 7k+4$ vector calls', cg)
        self.assertIn(r'$\leq 3k$ AXPY calls', cg)

    def test_main_theorem_requires_named_interfaces_and_sourced_pseudocode(self):
        page = self.pages['implementation:complex-schur-spectral-subdivision/colbrook-schur']
        original = theorem_data(BLOCK.search(page.body)['body'])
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

    def test_low_rank_factor_outputs_and_resource_evidence(self):
        variants = {
            'generalized-nystrom', 'randomized-svd', 'rbki-sum', 'rbki', 'rsi',
            'nystrom', 'nyssi', 'nystrom-bki', 'early-truncated-generalized-nystrom',
            'early-truncated-rsvd', 'early-and-late-truncated-rsvd',
            'late-truncated-generalized-nystrom', 'late-truncated-rsvd',
            'late-truncated-rsi', 'late-truncated-rbki', 'late-truncated-nyssi',
            'late-truncated-nystrom-bki',
        }
        seen = {key: set() for key in variants}
        for page in self.pages.values():
            key = page.meta.get('algorithm')
            if page.kind != 'implementation' or key not in variants:
                continue
            with self.subTest(page=page.key):
                routine = page.meta['implementation_declarations'][0]
                self.assertTrue(routine.endswith('Factors'))
                sampled = routine.startswith('NLAlib.LowRank.Gaussian.')
                core = routine.replace('.Gaussian.', '.Oracle.')
                gate = '_gaussian' if sampled else '_resources'
                self.assertEqual(page.meta['requires_certificate'], routine + gate)
                data = theorem_data(BLOCK.search(page.body)['body'])
                model = data['models']['exact']
                self.assertEqual([field['name'] for field in data['output']],
                                 [r'$\mathbf{U}$', r'$\mathbf{V}^{\mathsf{T}}$'])
                self.assertIn('decl:' + routine + '_writes', model['sources'])
                for suffix in ('_oracleCost', '_resources'):
                    self.assertIn('decl:' + core + suffix, model['cost_sources'])
                rows = {row['name']: row['count'] for row in model['operations']}
                late = 'late-truncated' in key or page.meta['id'] in ('truncated-batched', 'truncated-gaussian')
                space = {row['name']: row['count'] for row in model['storage']}
                self.assertEqual(space['Output entries'], '$(m+n)h$' if late else '$(m+n)b$')
                self.assertEqual(late, r'\mathsf{C}' in rows['Local arithmetic'])
                self.assertIn('Peak scratch entries', space)
                if key in {'early-truncated-rsvd', 'early-and-late-truncated-rsvd'}:
                    self.assertEqual(rows['Adjoint products'], '$b$')
                seen[key].add(late)
        for key in variants:
            expected = {False, True} if key in {'nystrom', 'rbki-sum'} else {'late-truncated' in key}
            self.assertEqual(seen[key], expected, key)

    def test_krylov_execution_and_recurrence_evidence(self):
        for key, passes, forward, adjoint in [
            ('fom/basis', 'k', 'k', '0'),
            ('block-conjugate-gradient/batched', 'k', r'k\ell', '0'),
            ('minres/short-recurrence', 'k', 'k', '0'),
            ('lsqr/batched', '2k+1', 'k', 'k+1'),
            ('lsmr/batched', '2k+1', 'k', 'k+1'),
        ]:
            with self.subTest(page=key):
                page = self.pages['implementation:' + key]
                routine = page.meta['implementation_declarations'][0]
                model = theorem_data(BLOCK.search(page.body)['body'])['models']['exact']
                evidence = {'fom': 'fom_meets', 'block-conjugate-gradient': 'blockState_correction',
                            'minres': 'shortState_eq', 'lsqr': 'qrState_eq_pinv_iff',
                            'lsmr': 'mrState_eq_pinv_iff'}
                name = evidence[key.split('/')[0]]
                source = 'decl:NLAlib.Krylov.OracleSolvers.' + name
                meta = page.meta['arithmetic_models'][0]
                ref = meta['analyses'][0]
                self.assertIn(meta['analysis_bindings'][ref]['source'], model['sources'])
                if key.startswith(('lsqr/', 'lsmr/', 'block-conjugate-gradient/')):
                    self.assertIn(source, self.pages['analysis:' + ref].body)
                    self.assertNotIn(source, model['sources'])
                else:
                    self.assertIn(source, model['sources'])
                self.assertNotIn('remains open', model['accuracy'])
                self.assertEqual(page.meta['status'], 'ready')
                self.assertEqual(page.meta['requires_certificate'], routine + '_meets')
                self.assertIn('decl:' + routine + '_meets', model['sources'])
                for suffix in ['_oracleCost', '_localWork',
                               '_stmtPeak_le' if 'block-conjugate' in key else '_stmtPeak']:
                    self.assertIn('decl:' + routine + suffix, model['cost_sources'])
                counts = {o['name']: o['count'].strip('$') for o in model['operations']}
                self.assertEqual([counts[row] for row in
                                  ['Passes', 'Forward products', 'Adjoint products']],
                                 [passes, forward, adjoint])

    def test_gaussian_oracle_starts_share_core_costs_and_charge_their_windows(self):
        count = 0
        for key, page in self.pages.items():
            if page.kind != 'implementation' or not page.meta['id'].endswith('gaussian'):
                continue
            alg = page.meta['algorithm']
            if not page.meta.get('requires_certificate', '').startswith('NLAlib.LowRank.Gaussian.'):
                continue
            count += 1
            with self.subTest(page=key):
                groups = self.pages['algorithm:' + alg].meta['implementation_groups']
                group, = (g for g in groups if g['implementations'][0] == page.meta['id'])
                core = self.pages['implementation:' + alg + '/' + group['implementations'][1]]
                routine = page.meta['implementation_declarations'][0]
                self.assertEqual(routine.replace('.Gaussian.', '.Oracle.'),
                                 core.meta['implementation_declarations'][0])
                data = theorem_data(BLOCK.search(page.body)['body'])
                model = data['models']['exact']
                self.assertIn('decl:' + routine + '_budget', model['cost_sources'])
                self.assertIn('decl:NLAlib.LowRank.Gaussian.Budget.exec', model['cost_sources'])
                self.assertIn('decl:' + routine + '_gaussian', model['sources'])
                name = routine.rsplit('.', 1)[1]
                self.assertTrue(any('.integral_' in ref and '_' + name + '_' in ref
                                    for ref in model['sources']))
                if name in {'lateGNFactors', 'lateRSVDFactors', 'lateNystromFactors'}:
                    self.assertIn('decl:NLAlib.LowRank.Gaussian.natCast_div_lt_of_' + name,
                                  model['sources'])
                inputs = {item['name'] for item in data['input']}
                self.assertIn(r'$\tau$', inputs)
                self.assertFalse(inputs & {r'$\mathbf{X}$', r'$\mathbf{P}$', r'$\mathbf{S}$'})
                charges = {x['name']: x['count'] for x in model['operations'] + model['storage']}
                deterministic = theorem_data(BLOCK.search(core.body)['body'])['models']['exact']
                previous = {x['name']: x['count'] for x in deterministic['operations'] + deterministic['storage']}
                draws = r'n\ell'
                if 'generalized-nystrom' in alg:
                    draws += '+mp'
                elif alg == 'rbki-sum':
                    draws += '+np'
                self.assertEqual('decl:NLAlib.LowRank.Gaussian.indepFun_blocks' in model['sources'],
                                 '+' in draws)
                self.assertEqual(charges.pop('Gaussian draws'), '$' + draws + '$')
                self.assertEqual(charges.pop('Peak scratch entries'),
                                 '$' + draws + '+' + previous.pop('Peak scratch entries')[1:])
                self.assertEqual(charges, previous)
        self.assertEqual(count, 19)

    def test_ready_implementation_headlines_cover_the_declared_models(self):
        for page in self.pages.values():
            if page.kind != 'implementation' or page.meta.get('status') != 'ready':
                continue
            blocks = list(BLOCK.finditer(page.body))
            self.assertTrue(blocks, 'ready implementation needs a program description')
            # Check the program before and after conditional certificates are published.
            names = set(re.findall(r"if_declaration:\s+(NLAlib[.\w']+)", page.body))
            for declarations in (set(), names) if names else (set(),):
                with self.subTest(page=page.key, declarations=declarations):
                    viewers = [theorem_data(match['body'], declarations) for match in blocks]
                    self.assertNotRegex(page.body[:blocks[0].start()], r'(?m)^## ')
                    if blocks[0]['kind'] == 'implementation-theorem' or 'label' in viewers[0]:
                        self.assertEqual(viewers[0].get('label'), 'Main theorem')
                    models = {model['id'] for model in page.meta['arithmetic_models']}
                    presented = {model for viewer in viewers for model in viewer.get('models', {})}
                    if len(models) > 1 or presented:
                        self.assertEqual(presented, models)
                    for viewer in viewers:
                        for variant in viewer.get('models', {}).values() or [{}]:
                            effective = viewer | variant
                            field = 'sources' if 'label' in viewer or 'accuracy' in effective else 'algorithm_sources'
                            self.assertTrue(effective.get(field))
                            for required in ('input', 'output', 'algorithm', 'algorithm_sources',
                                             'cost', 'operations', 'storage', 'cost_sources'):
                                self.assertTrue(effective.get(required), (viewer['id'], required))
                            if binding := effective.get('certified_model'):
                                self.assertTrue(effective.get('finite_execution'), binding['algorithm'])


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

    def test_batched_bounds_follow_each_selected_certificate(self):
        if 'NLAlib.HutchPlusPlus.Oracle.Certification.arithmetic' not in self.declarations:
            self.skipTest('Snapshot predates the two-pass estimator arithmetic theorem')
        bounds = set()
        for record in self.declarations.values():
            deps = record.get('typeDeps', [])
            if record['kind'] == 'theorem' and 'NLAlib.Ops.Algorithm.BoundedBy' in deps:
                bounds.update(deps)
        for page in self.pages.values():
            if page.kind != 'implementation' or page.meta.get('status') != 'ready':
                continue
            data = theorem_data(BLOCK.search(page.body)['body'], self.declarations)
            for variant in data.get('models', {}).values() or [{}]:
                effective = data | variant
                binding = effective.get('certified_model', {})
                if 'batched' in binding.get('profile', ''):
                    with self.subTest(page=page.key):
                        self.assertIn(binding['algorithm'], bounds)
                        finite = effective['finite_execution']['source'].removeprefix('decl:')
                        self.assertIn(binding['algorithm'], self.declarations[finite]['typeDeps'])

    def test_spectral_implementation_resources_are_visible_in_each_model(self):
        families = {'hermitian-spectral-bisection', 'complex-schur-spectral-subdivision', 'qr-iteration'}
        for page in self.pages.values():
            if page.kind != 'implementation' or page.meta.get('algorithm') not in families:
                continue
            for block in BLOCK.finditer(page.body):
                data = theorem_data(block['body'], self.declarations)
                for model, variant in data['models'].items():
                    with self.subTest(page=page.key, statement=data['id'], model=model):
                        effective = {**data, **variant}
                        total, = effective['operations']
                        self.assertTrue(total['total'])
                        self.assertEqual(total['unit'], 'ops')
                        self.assertTrue(total['operations'])
                        self.assertTrue(effective['peak_memory'])
                        self.assertTrue(effective.get('storage') or effective.get('peak_by_format'))

    def test_shah_adaptive_certificates_match_published_programs(self):
        page = self.pages['implementation:hermitian-spectral-bisection/shah-eigh-automatic-scaling']
        if page.meta['requires_certificate'] not in self.declarations:
            self.skipTest('This snapshot predates the adaptive Shah implementation')
        for model in page.meta['arithmetic_models']:
            self.assertTrue(model_available(model, self.declarations))
        scalar, _ = page.meta['arithmetic_models']
        self.assertIn('>Library</span>', selector_model_label(scalar, self.declarations))
        variant_refs = source_refs(page.body, self.declarations, page.meta['arithmetic_models'])
        for kind, name in variant_refs:
            with self.subTest(name=name):
                self.assertEqual(kind, 'decl')
                self.assertIn(name, self.declarations)

    def test_colbrook_inventory_matches_the_library_constructors(self):
        page = self.pages['implementation:complex-schur-spectral-subdivision/colbrook-schur']
        variants = theorem_data(BLOCK.search(page.body)['body'], self.declarations)['models']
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
            details = {}
            explorer.write = lambda path, title, body, *args: details.update({path: body})
            explorer.reference_list = lambda kind, sources: ' '.join(sources)
            Explorer.write_operation_model_pages(explorer)
        self.assertNotIn('<details', output)
        for group in registry.get('profile_groups', []):
            self.assertIn('<h1 class="model-section-title">' + group['title'] + '</h1>', output)
        families = {option: family for family, interface in registry.get('interfaces', {}).items()
                    for option in interface['guarantees']}
        expected_cards = {families.get(key, key) for key in registry['profiles']}
        self.assertCountEqual(re.findall(r'id="profile-([^"]+)"', output), expected_cards)
        for key, profile in registry['profiles'].items():
            path = 'operation-models/' + families.get(key, key)
            self.assertIn('href="/explore/' + path + '/"', output)
            detail = details[path]
            if key in families:
                self.assertIn('location.replace', details['operation-models/' + key])
                detail = detail.split('data-guarantee-panel id="' + key + '"', 1)[1].split('data-guarantee-panel', 1)[0]
            self.assertIn(profile['sources'][0], detail)
            if 'contracts' in profile:
                expected = sum(len(registry['members'][family]) for family in profile['contracts'])
                self.assertEqual(detail.count('<section class="explorer-card model-operation">'), expected)
                self.assertNotIn('<details', detail)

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
