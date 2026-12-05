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
        self.assertEqual(family['title'], 'GETF2')
        self.assertIn('xGETF2', family['aliases'])
        source = entries['/explore/software/lapack/getf2/dgetf2/']
        self.assertIn('DGETF2', source['aliases'])
        self.assertNotIn('xGETF2', source['aliases'])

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
