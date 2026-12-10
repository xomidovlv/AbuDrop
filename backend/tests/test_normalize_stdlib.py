"""Stdlib-only tests: run with `python -m tests.test_normalize_stdlib`.
These need no third-party packages, so they can run anywhere Python 3.12 exists."""
import json
import unittest
from pathlib import Path

from app.catalog.normalize import normalize_many, normalize_skin

FIX = Path(__file__).parent / "fixtures" / "skins_not_grouped.synthetic.json"


class NormalizeTests(unittest.TestCase):
    def setUp(self):
        self.records = json.loads(FIX.read_text(encoding="utf-8"))

    def test_valid_kept_invalid_rejected(self):
        ok, rejected = normalize_many(self.records)
        self.assertEqual([v.source_id for v in ok], ["skin-SYNTHETIC_1_0", "skin-SYNTHETIC_1_1", "skin-SYNTHETIC_2_0"])
        reasons = dict(rejected)
        self.assertEqual(reasons[3], "missing id")
        self.assertEqual(reasons[4], "missing id")
        self.assertTrue(reasons[5].startswith("min_float > max_float"))

    def test_nulls_stay_none(self):
        s = normalize_skin(self.records[2]).skin
        self.assertIsNone(s.weapon)
        self.assertIsNone(s.wear)
        self.assertIsNone(s.min_float)
        self.assertIsNone(s.image)

    def test_wear_and_stattrak(self):
        fn = normalize_skin(self.records[0]).skin
        mw = normalize_skin(self.records[1]).skin
        self.assertEqual((fn.wear, mw.wear), ("Factory New", "Minimal Wear"))
        self.assertTrue(mw.stattrak)
        self.assertFalse(fn.stattrak)
        self.assertEqual(fn.paint_index, "17")

    def test_grouped_wears_list(self):
        g = {"id": "skin-g", "name": "G", "wears": [{"name": "Factory New"}, {"name": "Field-Tested"}]}
        self.assertEqual(normalize_skin(g).skin.raw_wears, ["Factory New", "Field-Tested"])

    def test_non_object_rejected(self):
        self.assertIsNone(normalize_skin("oops").skin)


if __name__ == "__main__":
    unittest.main(verbosity=2)
