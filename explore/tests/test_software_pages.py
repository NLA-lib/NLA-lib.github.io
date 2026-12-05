"""Regression tests for the upstream family vs. concrete evidence boundary."""
import copy
from pathlib import Path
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
        self.assertIn('unit roundoff u as a parameter', software.routine('lapack_top', 'dgetf2'))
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
            SoftwareCatalog(self.software.catalog, {'variants': evidence, 'snapshot': self.software.snapshot})

if __name__ == '__main__':
    unittest.main()
