"""Regression checks for upstream hierarchy, family identity and variant provenance."""

import json
from collections import defaultdict
from pathlib import Path
import unittest
import zipfile

from software_data import update_catalog as index


class UpstreamCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((index.HERE / "catalog.json").read_text())
        cls.groups = cls.catalog["groups"]
        cls.routines = cls.catalog["routines"]

    def test_every_published_topic_in_order(self):
        with zipfile.ZipFile(index.INDEX) as z:
            published = index.TopicIndex()
            published.feed(z.read("topics.html").decode())
        rows = {}

        def walk(group_id, path):
            group = self.groups[group_id]
            rows[path] = (group_id, group["url"].removeprefix(index.NETLIB))
            for i, child in enumerate(group["children"]):
                walk(child, path + (i,))

        for i, root in enumerate(self.catalog["roots"]):
            walk(root, (i,))
        self.assertEqual(rows, published.rows)
        self.assertEqual(len(self.groups), 700)
        self.assertEqual(len(rows), len(self.groups))

    def test_every_indexed_function_bound_to_exact_group(self):
        expected = defaultdict(list)
        with zipfile.ZipFile(index.INDEX) as z:
            for symbol, group, url, filename in index.documented_functions(z):
                expected[group].append(symbol)
                routine = self.routines[symbol]
                self.assertEqual(routine["url"], url)
                self.assertEqual(Path(routine["source"]).name, filename)
                self.assertGreater(routine["line"], 0)
        for group_id, group in self.groups.items():
            self.assertEqual(group["routines"], sorted(expected[group_id]))
        self.assertEqual({symbol for members in expected.values() for symbol in members}, self.routines.keys())
        self.assertEqual(len(self.routines), 2206)

    def test_generic_name_is_separate_from_variant(self):
        family = self.groups["getf2"]
        self.assertIn("xGETF2", family["aliases"])
        self.assertEqual(family["routines"], ["cgetf2", "dgetf2", "sgetf2", "zgetf2"])
        self.assertEqual(self.routines["dgetf2"]["source"], "SRC/dgetf2.f")
        self.assertEqual(self.routines["cgetf2"]["precision"], "Single complex")
        self.assertIn("A**T * X = B", self.routines["dtrtrs"]["summary"])

    def test_irregular_and_unavailable_families(self):
        self.assertEqual(self.groups["gesv_mixed"]["routines"], ["dsgesv", "zcgesv"])
        self.assertEqual(self.groups["gesv_mixed"]["aliases"], [])
        self.assertNotIn("precision", self.routines["dsgesv"])
        self.assertEqual(self.groups["iamax"]["routines"], ["icamax", "idamax", "isamax", "izamax"])
        self.assertIn("xSYTRF", self.groups["hetrf"]["aliases"])
        self.assertEqual(self.groups["pfsv"]["routines"], [])
        self.assertEqual(self.groups["gesv_comp"]["kind"], "divider")
        self.assertEqual(self.groups["la_constants"]["resources"][0]["kind"], "Fortran module")
        self.assertNotIn("la_constants", self.routines)

    def test_sources_with_multiple_symbols_or_alternative_copies(self):
        self.assertEqual(self.routines["dlamc3"]["source"], "INSTALL/dlamch.f")
        self.assertGreater(self.routines["dlamc3"]["line"], self.routines["dlamch"]["line"])
        self.assertEqual(self.routines["dtplqt"]["source"], "SRC/dtplqt.f")
        self.assertEqual(self.routines["lsame"]["source"], "INSTALL/lsame.f")
