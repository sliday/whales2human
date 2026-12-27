"""Unit tests for Azores sw17_196a Nyquist mechanism script."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class TestAzoresNyquistMechanism(unittest.TestCase):
    def test_has_extra_click_2ms_boundary(self):
        ref = np.array([1.0, 2.0, 3.0, 4.0])
        self.assertEqual(score.has_extra_click(np.array([1.001, 1.999, 3.002]), ref, tol=0.002), 0)
        self.assertEqual(score.has_extra_click(np.array([1.0, 2.0021, 3.0]), ref, tol=0.002), 1)
        self.assertEqual(score.has_extra_click(np.array([1.0, 2.5]), ref, tol=0.002), 1)

    def test_extract_kinematics_exact_linear_ramps(self):
        fs = 25.0
        t = np.arange(0, 1000) / fs
        depth = 1.5 * t  # constant 1.5 m/s
        pitch = 10.0 * t  # constant 10.0 deg/s
        lpr, vs = score.extract_kinematics(5.0, 7.0, 0.0, fs, depth, pitch)
        self.assertAlmostEqual(vs, 1.5, places=12)
        self.assertAlmostEqual(lpr, float(np.log(10.0 + 1e-4)), places=12)

    def test_nyquist_spike_recovery(self):
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.15 * x)
        gaps = trend * np.exp(0.12 * (-1.0) ** np.arange(33))
        m = score.quad_metrics_batch(gaps[None, :])[0]
        self.assertGreater(m[0], 13.0)  # nyquist_spike
        self.assertLess(m[1], 0.5)      # s2 near 0
        self.assertGreater(m[2], 0.90)  # quad_lag_contrast

    def test_within_cluster_slope_recovery(self):
        rng = np.random.default_rng(7)
        n_cl, n_per = 20, 30
        cl = np.repeat(np.arange(n_cl), n_per)
        rn = np.arange(n_cl * n_per)
        cl_eff_x = rng.normal(0.0, 5.0, n_cl)[cl]
        cl_eff_y = -10.0 * cl_eff_x  # opposite between-cluster confound!
        x = cl_eff_x + rng.normal(0.0, 1.0, len(cl))
        y = cl_eff_y + 2.5 * (x - cl_eff_x) + rng.normal(0.0, 0.1, len(cl))
        w = score.make_weights_az(cl, rn, np.ones(len(cl), dtype=bool))
        res_within = score.cluster_slope(y, x, cl, w, within=True)
        res_between = score.cluster_slope(y, x, cl, w, within=False)
        self.assertAlmostEqual(res_within["beta"], 2.5, delta=0.05)
        self.assertLess(res_between["beta"], -5.0)


if __name__ == "__main__":
    unittest.main()
