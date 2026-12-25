"""Unit tests for experiments/lateness-dose-response/score.py."""
import math
import pathlib
import sys
import unittest
from collections import Counter

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


def make_series(gaps: list[float], z0: float = 500.0) -> tuple[list[float], list[float]]:
    t = [0.0]
    for g in gaps:
        t.append(t[-1] + g)
    return t, [z0] * len(t)


class TestLatenessDoseResponse(unittest.TestCase):
    def test_ll_last_and_ll_prev_indexing(self):
        # g[e-2] = 0.8 (early), g[e-1] = 1.2 (late), med_pre = 1.0, med_prev = 1.0
        gaps = [1.0] * 23 + [0.8, 1.2, 5.0] + [1.0] * 6 + [5.0, 1.0]
        t, z = make_series(gaps)
        ev = score.extract_tag("sw99a", t, z, Counter())
        self.assertEqual(len(ev), 1)
        self.assertAlmostEqual(ev[0]["ll_last"], math.log(1.2), places=10)
        self.assertAlmostEqual(ev[0]["ll_prev"], math.log(0.8), places=10)
        self.assertEqual(ev[0]["bin"], "announced")
        self.assertEqual(ev[0]["end_kind"], "pause")

    def test_bin_labels(self):
        self.assertEqual(score.bin_label(0.90), "early")
        self.assertEqual(score.bin_label(1.00), "even")
        self.assertEqual(score.bin_label(1.04), "mild_late")
        self.assertEqual(score.bin_label(1.20), "announced")
        self.assertEqual(score.bin_label(1.80), "very_late")
        self.assertEqual(score.bin_label(2.20), "extreme_late")

    def test_fit_ols_recovers_exact_partial_slopes(self):
        rng = np.random.default_rng(11)
        n = 150
        ll = rng.uniform(-0.5, 0.5, n)
        lp = rng.uniform(-0.5, 0.5, n)
        lr = rng.uniform(3.0, 5.0, n)
        lg = rng.uniform(1.1, 3.0, n)
        y = 4.0 - 0.6 * ll + 0.0 * lp + 0.25 * lr + 0.3 * lg
        X = np.column_stack([np.ones(n), ll, lp, lr, lg])
        b = score.fit_ols(X, y)
        self.assertIsNotNone(b)
        self.assertAlmostEqual(float(b[1]), -0.6, places=10)
        self.assertAlmostEqual(float(b[2]), 0.0, places=10)
        self.assertAlmostEqual(float(b[1] - b[2]), -0.6, places=10)
        self.assertAlmostEqual(float(b[3]), 0.25, places=10)
        self.assertAlmostEqual(float(b[4]), 0.3, places=10)


if __name__ == "__main__":
    unittest.main()