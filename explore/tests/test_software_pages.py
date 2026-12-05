"""Regression tests for the upstream family vs. concrete evidence boundary."""
import copy
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from software_pages import SoftwareCatalog


class SoftwarePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.software = SoftwareCatalog.load()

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
        self.assertIn('unit roundoff u as a parameter', software.imported_implementation('lapack_top', 'getf2', 'dgetf2'))
        self.assertIn('DGETF2(M, N, A, LDA, IPIV, INFO)', software.routine('lapack_top', 'dgetf2'))

    def test_blas_page_distinguishes_interface_source_and_nlalib_programs(self):
        blas = self.software.group('blas_top', 'blas_top')
        self.assertIn('Reference BLAS implementation', blas)
        self.assertIn('/NLAlib/Ops/Blas/Dot.lean', blas)
        self.assertIn('call BLAS through contracts', blas)
        self.assertIn('/explore/software/lapack/getrs/dgetrs/', blas)
        self.assertIn('/explore/software/blas/trsm/dtrsm/', blas)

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
        self.assertIn('SolveCertificate.lean', dgetrs)
        snapshot = self.software.snapshot
        claim = self.software.evidence['DGETRS']['claims'][0]
        source = f"{snapshot['repository']}/blob/{snapshot['commit']}/{claim['file']}#L{claim['line']}"
        self.assertIn(f'href="{source}"', dgetrs)
        dtrsm = self.software.routine('blas_top', 'dtrsm')
        self.assertIn('no proof record for this source variant', dtrsm)
        self.assertIn('/explore/software/lapack/getrs/dgetrs/', dtrsm)

    def test_incorrect_source_identity_fails_build(self):
        evidence = copy.deepcopy(self.software.evidence)
        evidence['DGETF2']['source_url'] = self.software.source('sgetf2')
        with self.assertRaisesRegex(ValueError, 'pinned source'):
            SoftwareCatalog(self.software.catalog, {'variants': evidence, 'snapshot': self.software.snapshot,
                                                     'implementations': self.software.implementations})

    def test_direct_proofs_and_source_are_visible_without_opening_details(self):
        software = self.software
        proof = software.evidence['DGETF2']['claims'][0]
        target = proof['file'] + '#L' + str(proof['line'])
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
            self.assertIn('SolveCertificate.lean#L55">Caller proof in Lean</a>', markup)
            self.assertIn('SolveAccuracy.lean#L43">Triangular residual</a>', markup)
            self.assertIn('SolveLink.lean#L72">External call and memory</a>', markup)
            self.assertIn('has no proof', markup)
            self.assertNotIn('Singular.lean', markup)
        self.assertIn('this call is skipped', software.routine('blas_top', 'dtrsm'))
        self.assertNotIn('SolveCertificate.lean', software.routine('blas_top', 'strsm'))

    def test_theorem_search_resolves_to_its_proof_section(self):
        software = self.software
        hits = {entry['url']: entry for entry in software.search_entries() if '#proof-' in entry['url']}
        self.assertEqual(len(hits), sum(len(record['claims']) for record in software.evidence.values()))
        for symbol, record in software.evidence.items():
            rid = software.symbol_ids[symbol.casefold()]
            gid = software.homes['lapack_top', rid][0]
            page = software.imported_implementation('lapack_top', gid, rid)
            for claim in record['claims']:
                short = claim['theorem'].split('.')[-1]
                url = '/explore/' + software.implementation_path('lapack_top', gid, record) + '/#proof-' + short
                self.assertIn(f'id="proof-{short}"', page)
                self.assertEqual(hits[url]['title'], short)
                self.assertIn(claim['theorem'], hits[url]['aliases'])

    def test_family_displays_program_claim_and_actual_source_variants(self):
        family = self.software.group('lapack_top', 'getf2')
        self.assertIn('Dgetf2.lean#L25">Generated Lean routine for DGETF2', family)
        detail = self.software.imported_implementation('lapack_top', 'getf2', 'dgetf2')
        self.assertIn('/explore/software/lapack/getf2/implementations/dgetf2/', family)
        self.assertIn('unit roundoff u as a parameter', detail)
        self.assertIn('every entry of QA − LU', family)
        self.assertIn('Full Lean statement', detail)
        self.assertNotIn('Full Lean statement', family)
        for prefix in 'sdcz':
            self.assertIn(f'/SRC/{prefix}getf2.f#L', family)

    def test_blas_programs_are_scoped_to_their_families(self):
        software = self.software
        directory = software.group('blas_top', 'blas_top')
        for gid, target in [('trsm', 'Trsm.lean#L111'), ('dot', 'Dot.lean#L126'), ('axpy', 'Level1.lean#L110')]:
            record = software.implementations['families'][gid]
            path = '/explore/' + software.implementation_path('blas_top', gid, record) + '/'
            self.assertIn(path, directory)
            self.assertIn(target, directory)
            family = software.group('blas_top', gid)
            self.assertIn(target, family)
            self.assertIn(f'id="implementation-{gid}"', family)
            detail = software.blas_implementation(gid)
            self.assertIn(path, family)
            self.assertNotIn('id="computation-model"', family)
            self.assertIn('id="computation-model"', detail)
            for section in ['Algorithm', 'Operations and storage', 'Model of arithmetic', 'Accuracy', 'Used by']:
                self.assertIn(f'<h2>{section}</h2>', detail)
            self.assertIn('data-cg-model="exact"', detail)
            self.assertIn('data-cg-model="standard"', detail)
            if gid != 'trsm':
                self.assertIn('BlasCert.lean#L137', detail)
                self.assertIn('Linked.lean#L44', detail)
        dtrsm = software.routine('blas_top', 'dtrsm')
        self.assertIn('/explore/software/blas/trsm/implementations/scalar/', dtrsm)
        tri = software.blas_implementation('trsm')
        self.assertIn('TrsmFactorSolve.lean#L120', tri)
        self.assertIn('TrsmMemory.lean#L138', tri)
        self.assertIn('TrsmCertificate.lean#L37', tri)
        self.assertIn('TrsmCertificate.lean#L53', tri)
        self.assertIn('α = 1', tri)
        self.assertNotIn('TrsmFactorSolve.lean', software.routine('blas_top', 'ctrsm'))
        self.assertEqual(software.group_members['blas_top'] & software.checked_ids, set())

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
                self.assertTrue(any(e['url'] == path + anchor and name in e['aliases'] for e in entries))
                if anchor:
                    self.assertIn('id="' + anchor[1:] + '"', detail)
        for symbol, record in software.evidence.items():
            rid = software.symbol_ids[symbol.casefold()]
            gid = software.homes['lapack_top', rid][0]
            path = '/explore/' + software.implementation_path('lapack_top', gid, record) + '/'
            self.assertIn(path, software.group('lapack_top', gid))
            self.assertTrue(any(e['url'] == path and record['declaration'] in e['aliases'] for e in entries))
            detail = software.imported_implementation('lapack_top', gid, rid)
            self.assertIn('class="cg-pseudocode"', detail)
            self.assertEqual('id="computation-model"' in detail, symbol in {'DGETF2', 'DGETRS'})

if __name__ == '__main__':
    unittest.main()
