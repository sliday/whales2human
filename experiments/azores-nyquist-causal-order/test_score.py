"""Synthetic unit tests for azores-nyquist-causal-order."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import score


class TestAzoresCausalOrder(unittest.TestCase):
    def test_slice_box_exact_bounds(self):
        fs = 25.0
        arr = np.arange(500, dtype=float)
        # [10.0 - 0.5, 10.0 + 0.5] = [9.5, 10.5] -> indices 238..262 inclusive (25 samples)
        seg = score.slice_box(arr, 10.0, 0.0, fs, 0.5)
        self.assertIsNotNone(seg)
        self.assertEqual(len(seg), 25)
        self.assertEqual(seg[0], 238.0)
        self.assertEqual(seg[-1], 262.0)
        # Out of bounds returns None
        self.assertIsNone(score.slice_box(arr, 0.2, 0.0, fs, 0.5))
        # NaN inside returns None
        arr_nan = arr.copy()
        arr_nan[250] = np.nan
        self.assertIsNone(score.slice_box(arr_nan, 10.0, 0.0, fs, 0.5))

    def test_within_buzz_center_zero_mean(self):
        vals = np.array([1.0, 3.0, 5.0, 10.0, 12.0, np.nan])
        bz = np.array([0, 0, 0, 1, 1, 1])
        rel = score.within_buzz_center(vals, bz)
        np.testing.assert_allclose(rel[:3], [-2.0, 0.0, 2.0], atol=1e-12)
        np.testing.assert_allclose(rel[3:5], [-1.0, 1.0], atol=1e-12)
        self.assertTrue(np.isnan(rel[5]))

    def test_lead_vs_simultaneous_paired_diff(self):
        rng = np.random.default_rng(13)
        n = 600
        dives = np.array([i % 12 for i in range(n)], dtype=np.int64)
        w = np.ones(n) / n
        x_m1 = rng.standard_normal(n)
        x_p1 = rng.standard_normal(n)
        # True signal comes strictly from x_m1 (steady glide first)
        y = -0.5 * x_m1 + 0.05 * rng.standard_normal(n)
        p = score.paired_lag_diff(y, x_m1, x_p1, dives, w)
        self.assertLess(p["dive_ci95"][1], -0.35)

    def test_joint_3lag_ols_recovery(self):
        rng = np.random.default_rng(29)
        n = 800
        dives = np.array([i % 16 for i in range(n)], dtype=np.int64)
        w = np.ones(n) / n
        X = rng.standard_normal((n, 3))
        # Correlated lags
        X[:, 1] = 0.5 * X[:, 0] + 0.8 * rng.standard_normal(n)
        X[:, 2] = 0.5 * X[:, 1] + 0.8 * rng.standard_normal(n)
        y = -0.4 * X[:, 1] + 0.05 * rng.standard_normal(n) + 2.0 * dives
        res = score.within_dive_ols(y, X, dives, w, ("lag_m1", "lag_0", "lag_p1"))
        self.assertAlmostEqual(res["coefs"]["lag_0"]["beta"], -0.4, delta=0.02)
        self.assertLess(abs(res["coefs"]["lag_m1"]["beta"]), 0.02)
        self.assertLess(abs(res["coefs"]["lag_p1"]["beta"]), 0.02)


if __name__ == "__main__":
    unittest.main()
