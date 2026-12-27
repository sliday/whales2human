"""Synthetic unit tests for norway-nyquist-threshold-and-tails."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import score


class TestThresholdAndTails(unittest.TestCase):
    def test_step_vs_linear_lodo_recovery(self):
        rng = np.random.default_rng(7)
        n = 1200
        days = np.array([f"d{i % 12:02d}" for i in range(n)])
        w = np.ones(n) / n
        depth = rng.uniform(0.1, 0.9, size=n)
        log_ici = rng.normal(-3.7, 0.1, size=n)
        # Pure step at 0.50 km
        y_step = -0.5 * (depth >= 0.50).astype(float) + 0.05 * rng.standard_normal(n)
        res_s = score.compare_lodo_models(y_step, depth, log_ici, days, w, with_ici=True)
        self.assertEqual(res_s["best_step_40_60"], "0.50")
        self.assertGreater(res_s["step_vs_lin_day_ci95"][0], 0.0)
        # Pure linear slope
        y_lin = -0.8 * depth + 0.05 * rng.standard_normal(n)
        res_l = score.compare_lodo_models(y_lin, depth, log_ici, days, w, with_ici=True)
        self.assertLess(res_l["m1_linear"]["mse"], min(v["mse"] for v in res_l["m2_steps"].values()))

    def test_weighted_median_and_winsor_mean(self):
        vals = np.array([-100.0, 1.0, 2.0, 3.0, 4.0])
        w_eq = np.ones(5) / 5.0
        self.assertAlmostEqual(score.weighted_quantile(vals, w_eq, 0.5), 2.0, places=6)
        self.assertGreater(score.weighted_winsor_mean(vals, w_eq, 0.2, 0.8), float(np.mean(vals)))
        # Heavy weight on 4.0 shifts weighted median to 4.0
        w_skew = np.array([0.05, 0.05, 0.05, 0.05, 0.80])
        self.assertGreater(score.weighted_quantile(vals, w_skew, 0.5), 3.5)

    def test_outlier_vs_consistent_tail_polarity(self):
        n = 400
        days = np.array([f"2017_0{i % 8}" for i in range(n)])
        tags = np.array([f"t{i % 8}" for i in range(n)])
        rstarts = np.arange(n, dtype=np.int64)
        mamp = np.ones(n) * 0.4
        # Outlier case: 390 windows at +0.05, 10 windows at -10.0 -> mean < 0, median > 0
        dp = np.full(n, 0.05)
        dp[:10] = -10.0
        ds_ = dp.copy()
        phi = np.full(n, 0.10)
        b_out = score.summarize_tail_bin(dp, ds_, phi, mamp, days, tags, rstarts, np.ones(n, dtype=bool))
        self.assertLess(b_out["dp_mean"], 0.0)
        self.assertGreater(b_out["dp_median"], 0.0)
        # Consistent echo case
        dp2 = np.full(n, -0.5)
        phi2 = np.full(n, -0.3)
        b_ech = score.summarize_tail_bin(dp2, dp2, phi2, mamp, days, tags, rstarts, np.ones(n, dtype=bool))
        self.assertLess(b_ech["dp_day_ci95"][1], 0.0)
        self.assertLess(b_ech["dp_median"], 0.0)
        self.assertAlmostEqual(b_ech["frac_echo_pol"], 1.0, places=12)

    def test_lodo_zero_leakage_invariance(self):
        rng = np.random.default_rng(19)
        n = 300
        days = np.array([f"d{i % 6}" for i in range(n)])
        w = np.ones(n) / n
        x = rng.standard_normal((n, 1))
        y = 0.7 * x[:, 0] + 0.1 * rng.standard_normal(n)
        # Adding a huge constant offset to one day changes nothing in within-day LODO MSE
        m0, se0, _ = score.lodo_within_day_mse(y, x, days, w)
        y2 = y.copy()
        y2[days == "d0"] += 999.0
        m1, se1, _ = score.lodo_within_day_mse(y2, x, days, w)
        self.assertAlmostEqual(m0, m1, places=10)
        np.testing.assert_allclose(se0, se1, atol=1e-10)


if __name__ == "__main__":
    unittest.main()
