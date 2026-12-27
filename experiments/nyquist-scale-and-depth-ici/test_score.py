"""Unit tests for Azores pitch scale test & Norway joint depth x ICI decomposition."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class TestScaleAndDepthIci(unittest.TestCase):
    def test_buzz_log_pitch_var_rad_exact(self):
        fs = 25.0
        deg = np.tile([0.0, 180.0 / np.pi], 50)  # [0, 1] rad -> var = 0.25
        v = score.buzz_log_pitch_var(0.0, 3.96, 0.0, fs, deg)
        self.assertAlmostEqual(v, float(np.log(0.25 + 1e-4)), places=10)

    def test_within_buzz_centering_invariant(self):
        rng = np.random.default_rng(1)
        x = rng.normal(0.0, 1.0, 100)
        bz = np.repeat(np.arange(10), 10)
        offsets = rng.normal(0.0, 20.0, 10)
        rel = np.zeros_like(x)
        rel_off = np.zeros_like(x)
        for bi in range(10):
            m = bz == bi
            rel[m] = x[m] - x[m].mean()
            xo = x[m] + offsets[bi]
            rel_off[m] = xo - xo.mean()
        np.testing.assert_allclose(rel, rel_off, atol=1e-12)

    def test_joint_within_day_ols_recovers_true_coefs(self):
        rng = np.random.default_rng(2)
        n_d, per = 20, 60
        days = np.repeat([f"d{i:02d}" for i in range(n_d)], per)
        n = len(days)
        z = rng.normal(0.0, 1.0, n)
        X = np.column_stack((
            0.5 * z + rng.normal(0.0, 0.4, n),   # depth_km
            -0.6 * z + rng.normal(0.0, 0.4, n),  # log_ici (collinear!)
            rng.normal(0.0, 1.0, n),
            rng.normal(0.0, 1.0, n),
        ))
        day_eff = rng.normal(0.0, 5.0, n_d).repeat(per)
        true_b = np.array([-0.40, +0.30, +0.05, -0.10])
        y = day_eff + X @ true_b + rng.normal(0.0, 0.02, n)
        w = np.ones(n) / n
        res = score.joint_within_day_ols(y, X, days, w)
        for j, name in enumerate(score.PRED_NAMES):
            self.assertAlmostEqual(res["coefs"][name]["beta"], true_b[j], delta=0.03)

    def test_depth_bin_edges_partition_cleanly(self):
        vals = np.array([0.1, 0.25, 0.49, 0.50, 0.79, 0.80, 1.5])
        counts = [int(np.count_nonzero((vals >= lo) & (vals < hi))) for _, lo, hi in score.DEPTH_BINS]
        self.assertEqual(counts, [1, 2, 2, 2])
        self.assertEqual(sum(counts), len(vals))


if __name__ == "__main__":
    unittest.main()
