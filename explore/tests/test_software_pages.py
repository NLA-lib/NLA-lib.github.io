"""Regression tests for the upstream family vs. concrete evidence boundary."""
import copy
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from software_pages import SoftwareCatalog
from content_pages import Explorer
from statement_sources import load_statements


class SoftwarePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.software = SoftwareCatalog.load()
        # Exercise the native statement renderer with the same registry as production,
        # including certificates absent from the rolling extraction.
        cls.explorer = Explorer.__new__(Explorer)
        cls.explorer.software = cls.software
        cls.explorer.records = {'declarations': {}, 'results': {}}
        shared = load_statements(Path(__file__).resolve().parents[1] / 'content')
        cls.explorer.shared_statements = shared
        cls.explorer.shared_blocks = {item.block: item for item in shared.values()}
        cls.software.bind_statements(shared, cls.explorer.statement_overview)

    def test_family_and_exact_symbol_have_distinct_search_targets(self):
        entries = {entry['url']: entry for entry in self.software.search_entries()}
        family = entries['/explore/software/lapack/getf2/']
        self.assertEqual(family['title'], 'xGETF2')
        self.assertIn('GETF2', family['aliases'])
        self.assertIn('xGETF2', family['aliases'])
        source = entries['/explore/software/lapack/getf2/dgetf2/']
        self.assertIn('DGETF2', source['aliases'])
        self.assertNotIn('xGETF2', source['aliases'])

    def test_generic_browse_and_concrete_proof_identity(self):
        software = self.software
        self.assertIn('>xGETF2</span>', software.group('lapack_top', 'gesv_comp_grp'))
        self.assertIn('>xGETF2</a>', software.breadcrumb('lapack_top', 'getf2', include_self=True))
        self.assertIn('Triangular factor panel, level 2', software.group('lapack_top', 'getf2'))
        self.assertEqual(software.title('trsm'), 'xTRSM')
        self.assertEqual(software.title('hetrf'), 'xHETRF / xSYTRF')
        for gid, name in [('gesv_mixed', 'GESV'), ('iamax', 'IAMAX'), ('xerbla', 'XERBLA'), ('dot', 'DOT')]:
            self.assertEqual(software.title(gid), name)
        self.assertIn('DSGESV', software.group('lapack_top', 'gesv_mixed'))
        self.assertIn('data-statement-id=', software.imported_implementation('lapack_top', 'getf2', 'dgetf2'))
        self.assertIn('DGETF2(M, N, A, LDA, IPIV, INFO)', software.routine('lapack_top', 'dgetf2'))

    def test_blas_directory_links_every_level_and_family_in_upstream_order(self):
        software = self.software
        directory = software.group('blas_top', 'blas_top')
        top = software.groups['blas_top']
        expected = [gid for level in top['children'] for gid in [level, *software.groups[level]['children']]]
        actual = re.findall(r'href="/explore/software/blas/([^/"]+)/"', directory)
        self.assertEqual([gid for gid in actual if gid != 'checked'], expected)
        self.assertEqual(sum(software.groups[gid]['kind'] == 'family' for gid in actual if gid != 'checked'), 38)
        self.assertNotIn('/implementations/', directory)
        self.assertNotIn('/explore/statements/', directory)
        self.assertIn('No Reference BLAS source variant has a recorded proof', software.group('blas_top', 'blas_top', True))
        self.assertNotIn('/blas/#nlalib-implementations', software.home())
        self.assertIn('id="nlalib-implementations"', directory)

    def test_browse_filter_preserves_specific_variant_evidence(self):
        normal = self.software.group('lapack_top', 'getf2')
        checked = self.software.group('lapack_top', 'getf2', checked=True)
        for symbol in ('CGETF2', 'SGETF2', 'ZGETF2'):
            self.assertIn(symbol, normal)
            self.assertNotIn(symbol, checked)
        self.assertIn('DGETF2', checked)
        self.assertIn('Rounded guarantee', checked)
        self.assertNotIn('LuRoundedCertificate.lean', self.software.routine('lapack_top', 'sgetf2'))

    def test_source_variant_links_cross_package_without_transferring_proof(self):
        dgetrs = self.software.routine('lapack_top', 'dgetrs')
        self.assertIn('/explore/software/blas/trsm/dtrsm/', dgetrs)
        claim = self.software.evidence['DGETRS']['claims'][0]
        self.assertIn(self.software.theorem_url(claim['theorem']), dgetrs)
        self.assertIn('SolveCertificate.lean#L55', self.software.pins[claim['theorem']]['source']['url'])
        dtrsm = self.software.routine('blas_top', 'dtrsm')
        self.assertIn('no proof record for this source variant', dtrsm)
        self.assertIn('/explore/software/lapack/getrs/', dtrsm)

    def test_incorrect_source_identity_fails_build(self):
        evidence = copy.deepcopy(self.software.evidence)
        evidence['DGETF2']['source_url'] = self.software.source('sgetf2')
        with self.assertRaisesRegex(ValueError, 'pinned source'):
            SoftwareCatalog(self.software.catalog, {'variants': evidence, 'snapshot': self.software.snapshot,
                                                     'implementations': self.software.implementations})

    def test_pin_is_scoped_to_its_shared_statement(self):
        claim = self.software.evidence['DGETF2']['claims'][0]
        name = claim['theorem']
        item = self.software.statement_items[name]
        pinned = self.explorer.statement_declaration(name, item.block)
        self.assertEqual(pinned['signature'], claim['signature'])
        self.assertEqual(pinned['source']['sha256'], claim['file_sha256'])
        self.assertEqual(pinned['source']['revision'], self.software.snapshot['commit'])
        self.assertNotIn('sorryAx', pinned['axioms'])
        self.assertIsNone(self.explorer.statement_declaration(name, 'another editorial statement'))

    def test_unknown_revision_or_missing_statement_fails_closed(self):
        snapshot = dict(self.software.snapshot, commit='0' * 40)
        other = SoftwareCatalog(self.software.catalog, dict(variants=self.software.evidence,
                                implementations=self.software.implementations, snapshot=snapshot))
        with self.assertRaisesRegex(ValueError, 'axiom audit'):
            other.bind_statements(self.explorer.shared_statements, self.explorer.statement_overview)
        other.snapshot = self.software.snapshot
        with self.assertRaisesRegex(ValueError, 'Missing authored'):
            other.bind_statements({}, self.explorer.statement_overview)

    def test_direct_proofs_and_source_are_visible_without_opening_details(self):
        software = self.software
        proof = software.evidence['DGETF2']['claims'][0]
        target = software.theorem_url(proof['theorem'])
        for markup in [software.home(), software.group('lapack_top', 'getf2'),
                       software.group('lapack_top', 'getf2', True), software.routine('lapack_top', 'dgetf2')]:
            visible = re.sub(r'<details\b.*?</details>', '', markup, flags=re.S)
            self.assertIn(target, visible)
        self.assertNotIn(target, software.routine('lapack_top', 'sgetf2'))
        source = software.routine('lapack_top', 'dgetf2')
        self.assertIn('Fortran source</a>', source)
        self.assertIn('Dgetf2.lean#L25">Generated Lean routine</a>', source)

    def test_blas_caller_proof_and_contract_sources_have_distinct_scope(self):
        software = self.software
        for markup in [software.group('blas_top', 'trsm'), software.routine('blas_top', 'dtrsm')]:
            self.assertIn(software.theorem_url('NLAlib.Fortran.Lu.Solve.linked_solve_residual'), markup)
            self.assertIn('SolveAccuracy.lean#L43">Triangular residual</a>', markup)
            self.assertIn('SolveLink.lean#L72">External call and memory</a>', markup)
            self.assertIn('has no proof', markup)
            self.assertNotIn('Singular.lean', markup)
        self.assertIn('this call is skipped', software.routine('blas_top', 'dtrsm'))
        self.assertNotIn('SolveCertificate.lean', software.routine('blas_top', 'strsm'))

    def test_theorem_search_resolves_to_its_proof_section(self):
        software = self.software
        entries = list(software.search_entries())
        for symbol, record in software.evidence.items():
            rid = software.symbol_ids[symbol.casefold()]
            gid = software.homes['lapack_top', rid][0]
            page = software.imported_implementation('lapack_top', gid, rid)
            for claim in record['claims']:
                name = claim['theorem']
                target = software.theorem_url(name)
                self.assertIn('id="proof-' + name.split('.')[-1] + '"', page)
                self.assertIn(target, page)
                self.assertTrue(any(e['url'] == target and name in e['aliases'] for e in entries))

    def test_family_displays_program_claim_and_actual_source_variants(self):
        family = self.software.group('lapack_top', 'getf2')
        self.assertIn('Dgetf2.lean#L25">Generated Lean routine', family)
        detail = self.software.imported_implementation('lapack_top', 'getf2', 'dgetf2')
        self.assertIn('/explore/software/lapack/getf2/implementations/xgetf2/', family)
        self.assertIn('xGETF2 · Unblocked LU', family)
        self.assertIn('statement-overview', detail)
        self.assertIn('Componentwise backward error', detail)
        self.assertNotIn('statement-overview', family)
        for prefix in 'sdcz':
            self.assertIn(f'/SRC/{prefix}getf2.f#L', family)

    def test_blas_programs_are_scoped_to_their_families(self):
        software = self.software
        directory = software.group('blas_top', 'blas_top')
        for gid, target in [('trsm', 'Trsm.lean#L111'), ('dot', 'Dot.lean#L126'), ('axpy', 'Level1.lean#L110')]:
            record = software.implementations['families'][gid]
            path = '/explore/' + software.implementation_path('blas_top', gid, record) + '/'
            self.assertNotIn(path, directory)
            self.assertIn(f'id="implementation-{gid}"><a href="/explore/software/blas/{gid}/"', directory)
            family = software.group('blas_top', gid)
            self.assertIn(f'id="implementation-{gid}"', family)
            detail = software.blas_implementation(gid)
            self.assertIn(target, detail)
            self.assertIn(path, family)
            self.assertNotIn('id="computation-model"', family)
            self.assertNotIn('id="computation-model"', detail)
            self.assertIn('data-theorem-picker', detail)
            for section in ('Algorithm', 'Costs'):
                self.assertIn(f'<h2>{section}</h2>', detail)
            self.assertIn('>Results</h2>', detail)
            self.assertIn('<h4>Lean statements and details</h4>', detail)
            self.assertIn('<h2>Used by</h2>', detail)
            self.assertIn('data-theorem-model="exact"', detail)
            self.assertIn('data-theorem-model="standard"', detail)
            if gid != 'trsm':
                self.assertIn(software.theorem_url('NLAlib.Ops.Blas.seq_certifies_exact'), detail)
        dtrsm = software.routine('blas_top', 'dtrsm')
        self.assertIn('/explore/software/blas/trsm/implementations/scalar/', dtrsm)
        tri = software.blas_implementation('trsm')
        for name in ['NLAlib.Blas.Trsm.solveColumns_standard', 'NLAlib.Blas.Trsm.solveColumns_exact']:
            self.assertIn(software.theorem_url(name), tri)
            self.assertIn('theorem ' + name.split('.')[-1], software.pins[name]['signature'])
        self.assertIn(r'\alpha=1', tri)
        self.assertNotIn('TrsmFactorSolve.lean', software.routine('blas_top', 'ctrsm'))
        self.assertEqual(software.group_members['blas_top'] & software.checked_ids, set())

    def test_gemm_schur_update_models_caller_and_source_identity(self):
        software = self.software
        path = '/explore/software/blas/gemm/implementations/schur-update/'
        family = software.group('blas_top', 'gemm')
        self.assertIn(path, family)
        self.assertNotIn(path, software.group('blas_top', 'blas_top'))
        for symbol in ['dgemm','sgemm','cgemm','zgemm']:
            self.assertIn(f'/explore/software/blas/gemm/{symbol}/', family)
            source = software.routine('blas_top', symbol)
            self.assertIn('no proof record for this source variant', source)
            self.assertEqual(path in source, symbol == 'dgemm')
        detail = software.blas_implementation('gemm')
        self.assertIn(r'\alpha=-1', detail)
        self.assertIn(r'\beta=1', detail)
        self.assertIn('/SRC/dgetrf2.f#L239-L245', detail)
        for model, name in [('exact', 'NLAlib.Blas.Gemm.run_exact'),
                            ('standard', 'NLAlib.Blas.Gemm.run_roundoff')]:
            self.assertRegex(detail, re.compile(f'data-theorem-model="{model}"(?:(?!data-theorem-model).)*?'
                                                + re.escape(software.theorem_url(name)), re.S))
            self.assertIn('GemmBound.lean', software.pins[name]['source']['path'])
        caller = 'NLAlib.Fortran.Dgetrf2Panel.run_standard'
        self.assertIn(software.theorem_url(caller), detail.split('<h2>Used by</h2>')[1])
        self.assertNotIn(software.theorem_url(caller), detail.split('<h2>Supporting statements</h2>')[0])

    def test_model_and_program_evidence_stay_scoped(self):
        software = copy.copy(self.software)
        software.headlines = copy.deepcopy(self.software.headlines)
        record = software.implementations['families']['gemm']
        lane = software.headlines['gemm']['models']['exact']
        for name in ['NLAlib.Blas.Gemm.run_roundoff', 'NLAlib.Fortran.Dgetrf2Panel.run_standard',
                     'NLAlib.Ops.Blas.seq_certifies_exact']:
            lane['sources'] = ['decl:' + name]
            with self.assertRaisesRegex(ValueError, 'gemm/exact: unsupported source'):
                software.blas_implementation('gemm')
        software.headlines['dot']['models']['exact']['sources'] = ['decl:NLAlib.Ops.Blas.level1_accounts']
        with self.assertRaisesRegex(ValueError, 'dot/exact: missing a primary theorem'):
            software.blas_implementation('dot')
        del software.headlines['gemm']
        self.assertNotIn('theorem-viewer', software.headline('gemm', record))
        self.assertNotIn('theorem-viewer', software.group('blas_top', 'gemmtr'))

    def test_resource_sources_have_checked_pins_and_searchable_bookmarks(self):
        software = self.software
        for gid, suffixes in [('dot', ['seq_cost_dot', 'level1_accounts', 'sumSeq_accounts']),
                              ('axpy', ['seq_cost_axpy', 'level1_accounts'])]:
            detail = software.blas_implementation(gid)
            for suffix in suffixes:
                name = 'NLAlib.Ops.Blas.' + suffix
                pin = software.resource_pins[name]
                self.assertNotIn(name, software.statement_items)
                self.assertIn(pin['source']['url'], detail)
                self.assertIn('theorem ' + suffix, pin['signature'])
                self.assertIn('id="lean-' + suffix + '"', detail)
        self.assertEqual(len(software.statement_items), 24)
        self.assertEqual(len(software.resource_pins), 4)

    def test_each_implementation_has_its_own_page_and_search_target(self):
        software = self.software
        entries = list(software.search_entries())
        for gid, record in software.implementations['families'].items():
            path = '/explore/' + software.implementation_path('blas_top', gid, record) + '/'
            self.assertIn(path, software.group('blas_top', gid))
            detail = software.blas_implementation(gid)
            for source in record['sources']:
                name = source['name']
                anchor = '' if source['role'] == 'program' else '#lean-' + name.split('.')[-1]
                target = software.theorem_url(name) if name in software.statement_items else path + anchor
                self.assertTrue(any(e['url'] == target and name in e['aliases'] for e in entries))
                if anchor:
                    self.assertIn('id="' + anchor[1:] + '"', detail)
        for symbol, record in software.evidence.items():
            rid = software.symbol_ids[symbol.casefold()]
            gid = software.homes['lapack_top', rid][0]
            path = '/explore/' + software.implementation_path('lapack_top', gid, record) + '/'
            self.assertIn(path, software.group('lapack_top', gid))
            self.assertTrue(any(e['url'] == path and record['declaration'] in e['aliases'] for e in entries))
            detail = software.imported_implementation('lapack_top', gid, rid)
            self.assertIn('<section class="theorem-pseudocode"', detail)
            self.assertEqual('data-theorem-picker' in detail, symbol in {'DGETF2', 'DGETRS'})
            self.assertIn('Lean implementation', detail)

if __name__ == '__main__':
    unittest.main()
