"""Unit tests for Norway vs Azores T-2513 lag-contrast decomposition."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class TestLagDecomposition(unittest.TestCase):
    def test_pure_period2_alternating(self):
        rng = np.random.default_rng(1)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.25 * x)
        rows = []
        for _ in range(400):
            gaps = trend * np.exp(0.12 * (-1.0) ** (np.arange(33) + rng.integers(2)))
            times = np.r_[0.0, np.cumsum(gaps)] + rng.uniform(-0.0005, 0.0005, 34)
            obs = np.diff(times)
            if score.fast(obs):
                rows.append(score.metrics_for_window(obs))
        m = np.asarray(rows).mean(axis=0)
        self.assertGreaterEqual(m[0], 0.95)  # primary
        self.assertGreaterEqual(m[2], 0.90)  # cross_half_prod
        self.assertLessEqual(m[2], 1.0)
        self.assertGreaterEqual(m[3], 0.90)  # lag_contrast
        # r2 > 0, r3 < 0, r4 > 0, r5 < 0, r6 > 0
        self.assertGreater(m[5], 0.8)
        self.assertLess(m[6], -0.8)
        self.assertGreater(m[7], 0.8)
        self.assertLess(m[8], -0.8)
        self.assertGreater(m[9], 0.8)

    def test_local_reset_has_lag_but_zero_primary(self):
        rng = np.random.default_rng(2)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.20 * x)
        rows = []
        for _ in range(1_200):
            p1, p2 = rng.integers(2), rng.integers(2)
            mult = np.empty(33)
            mult[:16] = np.exp(0.12 * (-1.0) ** (np.arange(16) + p1))
            mult[16] = 1.0
            mult[17:] = np.exp(0.12 * (-1.0) ** (np.arange(16) + p2))
            gaps = trend * mult
            times = np.r_[0.0, np.cumsum(gaps)] + rng.uniform(-0.0005, 0.0005, 34)
            obs = np.diff(times)
            if score.fast(obs):
                rows.append(score.metrics_for_window(obs))
        m = np.asarray(rows).mean(axis=0)
        self.assertLess(abs(m[0]), 0.10)  # primary near 0
        self.assertLess(abs(m[2]), 0.10)  # cross_half_prod near 0
        self.assertGreaterEqual(m[3], 0.85)  # lag_contrast stays high

    def test_period4_r4_positive_r2_negative(self):
        rng = np.random.default_rng(3)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.10 * x)
        rows = []
        for _ in range(500):
            phi = rng.choice([0.0, 0.5 * np.pi, np.pi, 1.5 * np.pi])
            gaps = trend * np.exp(0.12 * np.cos(0.5 * np.pi * np.arange(33) + phi))
            obs = gaps * np.exp(rng.normal(0.0, 0.01, 33))
            if score.fast(obs):
                rows.append(score.metrics_for_window(obs))
        m = np.asarray(rows).mean(axis=0)
        self.assertGreater(m[7], 0.5)   # r4 > 0
        self.assertLess(m[5], -0.5)     # r2 < 0
        self.assertGreater(m[3], 0.10)  # lag_contrast falsely positive!

    def test_cv6x6_removes_planted_amp_step_preserves_flat_period2(self):
        rng = np.random.default_rng(4)
        n_runs = 60
        wins_per_run = 8
        n = n_runs * wins_per_run
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.20 * x)

        # Plant A: pure amplitude-driven 3 ms alternating shift (bimodal p/s)
        run_ids = np.repeat(np.arange(n_runs), wins_per_run)
        gaps_a = np.tile(trend, (n, 1))
        p_a = np.zeros((n, 34))
        s_a = np.zeros((n, 34))
        for i in range(n):
            ph = rng.integers(2)
            hi = ((-1) ** (np.arange(34) + ph)) > 0
            p_a[i] = np.where(hi, 1.0, -1.0) + rng.normal(0.0, 0.1, 34)
            s_a[i] = np.where(hi, 1.0, -1.0) + rng.normal(0.0, 0.1, 34)
            shift = np.where(hi[:-1], -0.0015, 0.0015) + np.where(hi[1:], 0.0015, -0.0015)
            gaps_a[i] = np.clip(trend + shift + rng.normal(0.0, 0.0005, 33), 0.012, 0.100)
        raw_lag_a = score.metrics_batch(gaps_a)[:, 3].mean()
        adj_a, _ = score.fit_predict_6x6_cv(gaps_a, p_a[:, :-1], s_a[:, :-1], p_a[:, 1:], s_a[:, 1:], run_ids)
        cv_lag_a = score.metrics_batch(adj_a)[:, 3].mean()
        self.assertGreater(raw_lag_a, 0.50)
        self.assertLess(abs(cv_lag_a), 0.10)

        # Plant B: flat-amplitude genuine period-2 alternation survives CV
        gaps_b = np.zeros((n, 33))
        p_b = rng.normal(0.0, 1.0, (n, 34))
        s_b = rng.normal(0.0, 1.0, (n, 34))
        for i in range(n):
            ph = rng.integers(2)
            gaps_b[i] = trend * np.exp(0.10 * (-1.0) ** (np.arange(33) + ph))
        adj_b, _ = score.fit_predict_6x6_cv(gaps_b, p_b[:, :-1], s_b[:, :-1], p_b[:, 1:], s_b[:, 1:], run_ids)
        cv_lag_b = score.metrics_batch(adj_b)[:, 3].mean()
        self.assertGreater(cv_lag_b, 0.85)


if __name__ == "__main__":
    unittest.main()
