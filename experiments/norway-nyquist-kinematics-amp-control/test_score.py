"""Unit tests for Norway S101B x S243C Nyquist kinematics & amplitude mediation."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class TestNorwayNyquistMediation(unittest.TestCase):
    def test_match_interval_exact(self):
        rows = [(10.0, 20.0, 0.01), (30.0, 40.0, 0.02)]
        st = np.array([10.0, 30.0])
        self.assertEqual(score.match_interval(15.0, rows, st)[2], 0.01)
        self.assertIsNone(score.match_interval(25.0, rows, st))
        self.assertEqual(score.match_interval(30.0, rows, st)[2], 0.02)
        self.assertIsNone(score.match_interval(40.1, rows, st))

    def test_amplitude_mediated_plant_attenuates_under_cv(self):
        rng = np.random.default_rng(1)
        n_runs, wpr = 60, 8
        n = n_runs * wpr
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.15 * x)
        rkeys = [(f"t{r // 10}", r) for r in range(n_runs) for _ in range(wpr)]
        gaps = np.zeros((n, 33))
        p = np.zeros((n, 34))
        s = np.zeros((n, 34))
        for i in range(n):
            calm = (i // wpr) % 2 == 0
            ph = rng.integers(2)
            hi = ((-1) ** (np.arange(34) + ph)) > 0
            amp = 1.0 if calm else 0.0  # pure amplitude alternation in calm runs
            p[i] = np.where(hi, amp, -amp) + rng.normal(0.0, 0.05, 34)
            s[i] = np.where(hi, amp, -amp) + rng.normal(0.0, 0.05, 34)
            shift = np.where(hi[:-1], -0.0015 * amp, 0.0015 * amp) + np.where(hi[1:], 0.0015 * amp, -0.0015 * amp)
            gaps[i] = np.clip(trend + shift + rng.normal(0.0, 0.0005, 33), 0.012, 0.100)
        nyq_raw, _ = score.quad_nyquist_and_s2(gaps)
        adj, _ = score.fit_predict_6x6_cv(gaps, p[:, :-1], s[:, :-1], p[:, 1:], s[:, 1:], rkeys)
        nyq_cv, _ = score.quad_nyquist_and_s2(adj)
        calm_mask = np.array([(i // wpr) % 2 == 0 for i in range(n)])
        raw_diff = float(nyq_raw[calm_mask].mean() - nyq_raw[~calm_mask].mean())
        cv_diff = float(nyq_cv[calm_mask].mean() - nyq_cv[~calm_mask].mean())
        self.assertGreater(raw_diff, 4.0)
        self.assertLess(abs(cv_diff), 0.5)

    def test_amplitude_independent_plant_survives_cv(self):
        rng = np.random.default_rng(2)
        n_runs, wpr = 60, 8
        n = n_runs * wpr
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.15 * x)
        rkeys = [(f"t{r // 10}", r) for r in range(n_runs) for _ in range(wpr)]
        gaps = np.zeros((n, 33))
        p = rng.normal(0.0, 0.04, (n, 34))
        s = rng.normal(0.0, 0.04, (n, 34))
        for i in range(n):
            calm = (i // wpr) % 2 == 0
            ph = rng.integers(2)
            a = 0.10 if calm else 0.0
            gaps[i] = np.clip(trend * np.exp(a * (-1.0) ** (np.arange(33) + ph)) + rng.normal(0.0, 0.0005, 33), 0.012, 0.100)
        nyq_raw, _ = score.quad_nyquist_and_s2(gaps)
        adj, _ = score.fit_predict_6x6_cv(gaps, p[:, :-1], s[:, :-1], p[:, 1:], s[:, 1:], rkeys)
        nyq_cv, _ = score.quad_nyquist_and_s2(adj)
        calm_mask = np.array([(i // wpr) % 2 == 0 for i in range(n)])
        self.assertGreater(float(nyq_raw[calm_mask].mean() - nyq_raw[~calm_mask].mean()), 8.0)
        self.assertGreater(float(nyq_cv[calm_mask].mean() - nyq_cv[~calm_mask].mean()), 7.0)

    def test_within_day_slope_beats_between_day_confound(self):
        rng = np.random.default_rng(3)
        n_d, n_per = 15, 40
        days = np.repeat([f"d{i:02d}" for i in range(n_d)], n_per)
        d_x = rng.normal(0.0, 5.0, n_d).repeat(n_per)
        d_y = +10.0 * d_x  # opposite between-day confound
        x = d_x + rng.normal(0.0, 1.0, len(days))
        y = d_y - 1.5 * (x - d_x) + rng.normal(0.0, 0.05, len(days))
        w = np.ones(len(days)) / len(days)
        res = score.within_day_slope(y, x, days, w)
        self.assertAlmostEqual(res["beta"], -1.5, delta=0.05)


if __name__ == "__main__":
    unittest.main()
