"""Unit tests for experiments/dive-stage-next-length/score.py."""
import math
import pathlib
import sys
import unittest
from collections import Counter

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


def make_series(gaps: list[float], z0: float = 600.0, t0: float = 0.0) -> tuple[list[float], list[float]]:
    t = [t0]
    for g in gaps:
        t.append(t[-1] + g)
    z = [z0] * len(t)
    return t, z


class TestDiveStageNextLength(unittest.TestCase):
    def test_bottom_bounds_and_truncation(self):
        # Enter bottom at index 1 (z=500), pause after 25 usual clicks + late gap 1.2s,
        # short next series of 5 clicks that ends strictly inside bottom zone,
        # then a shallow click ending the dive.
        gaps = [1.0] * 24 + [1.2, 5.0] + [1.0] * 5 + [10.0, 1.0]
        t, z = make_series(gaps, z0=500.0)
        z[0] = 100.0  # descent before bottom
        z[-1] = 20.0  # shallow end triggers new dive
        ev = score.extract_tag("sw99a", t, z, Counter())
        self.assertEqual(len(ev), 1)
        e = ev[0]
        self.assertTrue(e["ann"])
        self.assertFalse(e["abr"])
        self.assertEqual(int(e["run_pre"]), 25)
        self.assertAlmostEqual(e["next_len"], math.log(5))
        self.assertTrue(e["next_in_bottom"])
        self.assertFalse(e["next_trunc_dive"])
        self.assertAlmostEqual(e["elapsed_bot"], t[25] - t[1])
        self.assertAlmostEqual(e["rem_bot"], t[-2] - t[25])
        self.assertTrue(0.0 < e["bot_frac"] < 1.0)

    def test_truncated_by_dive_end(self):
        # Next series runs right up to the end of the dive (last click before gap=400s).
        gaps = [1.0] * 24 + [1.0, 5.0] + [1.0] * 4 + [400.0]
        t, z = make_series(gaps, z0=500.0)
        ev = score.extract_tag("sw99b", t, z, Counter())
        self.assertEqual(len(ev), 1)
        self.assertTrue(ev[0]["abr"])
        self.assertFalse(ev[0]["next_in_bottom"])
        self.assertTrue(ev[0]["next_trunc_dive"])

    def test_match_nd_exact_and_tolerance(self):
        dims = [("run_pre", score.RUN_TOL, True), ("z_e", score.Z_TOL, False), ("bot_frac", score.FRAC_TOL, False)]
        ann = [
            {"run_pre": 30.0, "z_e": 500.0, "bot_frac": 0.40, "next_len": 2.0},
            {"run_pre": 30.0, "z_e": 700.0, "bot_frac": 0.40, "next_len": 9.0},  # too far in z
            {"run_pre": 32.0, "z_e": 520.0, "bot_frac": 0.45, "next_len": 3.0},
        ]
        abr = [
            {"run_pre": 30.0, "z_e": 505.0, "bot_frac": 0.41, "next_len": 2.5},
            {"run_pre": 30.0, "z_e": 500.0, "bot_frac": 0.90, "next_len": 1.0},  # too far in bot_frac
        ]
        pairs = score.match_nd(ann, abr, dims)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0][0]["next_len"], 2.0)
        self.assertEqual(pairs[0][1]["next_len"], 2.5)

    def test_match_nd_recovers_zero_under_depth_confound(self):
        # Synthetic world: next_len depends purely on z_e, NOT on ann/abr.
        rng = np.random.default_rng(7)
        ann, abr = [], []
        for _ in range(120):
            z = float(rng.uniform(450, 700))
            ann.append({"run_pre": 30.0, "z_e": z, "bot_frac": 0.5, "next_len": 4.0 - 0.004 * z})
        for _ in range(120):
            z = float(rng.uniform(350, 600))
            abr.append({"run_pre": 30.0, "z_e": z, "bot_frac": 0.5, "next_len": 4.0 - 0.004 * z})
        dims = [("run_pre", score.RUN_TOL, True), ("z_e", 10.0, False), ("bot_frac", score.FRAC_TOL, False)]
        unmatched = sum(x["next_len"] for x in ann) / len(ann) - sum(y["next_len"] for y in abr) / len(abr)
        pairs = score.match_nd(ann, abr, dims)
        matched = sum(x["next_len"] - y["next_len"] for x, y in pairs) / len(pairs)
        self.assertLess(unmatched, -0.3)
        self.assertLess(abs(matched), 0.05)


if __name__ == "__main__":
    unittest.main()