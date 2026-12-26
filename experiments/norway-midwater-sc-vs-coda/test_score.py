"""Unit tests for experiments/norway-midwater-sc-vs-coda/score.py."""
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


class TestNorwayMidwaterSCvsCODA(unittest.TestCase):
    def test_merge_and_overlap_seconds(self):
        m = score.merge_intervals([(10.0, 14.0), (12.0, 16.0), (18.0, 20.0)])
        self.assertEqual(m, [(10.0, 16.0), (18.0, 20.0)])
        self.assertAlmostEqual(score.overlap_seconds(m, 10.0, 20.0), 8.0, places=12)
        self.assertAlmostEqual(score.overlap_seconds(m, 0.0, 5.0), 0.0, places=12)

    def test_sc_only_vs_coda_only_and_buzz_exclusion(self):
        tl = np.array([0.0, 10.0, 20.0, 30.0, 40.0])
        ml = np.ones(len(tl), dtype=bool)
        ann = {
            "buzz": [(23.0, 24.0)],
            "sc": [(2.0, 3.0), (22.0, 23.0)],
            "coda": [(12.0, 13.0)],
            "sc_on": [2.0, 22.0],
            "coda_on": [12.0],
        }
        r = score.leg_metrics(tl, ml, ann, tol=1.0)
        self.assertAlmostEqual(r["sc_gap"], 10.0 / 40.0, places=12)  # [20,30] excluded by buzz
        self.assertAlmostEqual(r["coda_gap"], 10.0 / 40.0, places=12)
        self.assertAlmostEqual(r["sc_only"], 10.0 / 40.0, places=12)
        self.assertAlmostEqual(r["coda_only"], 10.0 / 40.0, places=12)
        self.assertAlmostEqual(r["both_gap"], 0.0, places=12)
        self.assertAlmostEqual(r["sc_rate"], 2.0 / (40.0 / 3600.0), places=9)
        self.assertAlmostEqual(r["coda_rate"], 1.0 / (40.0 / 3600.0), places=9)

    def test_double_boundary_crossing_excludes_excursion_onsets(self):
        tl = np.array([0.0, 10.0, 20.0, 30.0, 40.0])
        ml = np.array([True, True, False, True, True])
        # Mark sits inside excluded [10, 30] excursion -> must NOT be counted
        ann = {"buzz": [], "sc": [(15.0, 18.0)], "coda": [], "sc_on": [15.0], "coda_on": []}
        r = score.leg_metrics(tl, ml, ann, tol=1.0)
        self.assertEqual(r["span"], 20.0)
        self.assertEqual(r["sc_rate"], 0.0)
        self.assertEqual(r["sc_occ"], 0.0)
        self.assertEqual(r["sc_gap"], 0.0)


if __name__ == "__main__":
    unittest.main()
