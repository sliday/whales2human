"""Unit tests for quadratic-detrended Nyquist (f = 0.5) DFT spectrum."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class TestNyquistSpectrum(unittest.TestCase):
    def test_white_noise_flat_spectrum(self):
        rng = np.random.default_rng(1)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.20 * x + 0.10 * x * x)
        gaps = np.clip(trend[None, :] * np.exp(rng.normal(0.0, 0.04, (2_000, 33))), 0.012, 0.100)
        m = score.metrics_batch(gaps).mean(axis=0)
        # s1..s8 at indices 4..11; quadratic detrend suppresses s1 slightly, s3..s8 ~ 1.0
        self.assertGreater(m[11], 0.85)  # s8
        self.assertLess(m[11], 1.35)
        self.assertLess(abs(m[12]), 0.15)  # nyquist_spike near 0

    def test_slow_curve_has_no_nyquist_spike(self):
        rng = np.random.default_rng(2)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.20 * x)
        rows = []
        for _ in range(1_000):
            phi = rng.uniform(0.0, 2.0 * np.pi)
            g = trend * np.exp(0.08 * np.sin(2.0 * np.pi * np.arange(33) / 16.0 + phi))
            t = np.r_[0.0, np.cumsum(g)] + rng.uniform(-0.001, 0.001, 34)
            obs = np.diff(t)
            if score.fast(obs):
                rows.append(obs)
        m = score.metrics_batch(np.asarray(rows)).mean(axis=0)
        self.assertGreater(m[4], 1.0)  # s1 retains residual low-freq energy after quad detrend
        self.assertLess(m[12], 0.15)   # no Nyquist spike

    def test_alternating_spikes_at_nyquist(self):
        rng = np.random.default_rng(3)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.20 * x)
        rows = []
        for _ in range(500):
            g = trend * np.exp(0.12 * (-1.0) ** (np.arange(33) + rng.integers(2)))
            t = np.r_[0.0, np.cumsum(g)] + rng.uniform(-0.0005, 0.0005, 34)
            obs = np.diff(t)
            if score.fast(obs):
                rows.append(obs)
        m = score.metrics_batch(np.asarray(rows)).mean(axis=0)
        self.assertGreater(m[11], 12.0)  # s8
        self.assertGreater(m[12], 12.0)  # nyquist_spike

    def test_period4_spikes_at_s4_not_nyquist(self):
        rng = np.random.default_rng(4)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.10 * x)
        rows = []
        for _ in range(500):
            phi = rng.choice([0.0, 0.5 * np.pi, np.pi, 1.5 * np.pi])
            g = trend * np.exp(0.12 * np.cos(0.5 * np.pi * np.arange(33) + phi))
            obs = g * np.exp(rng.normal(0.0, 0.01, 33))
            if score.fast(obs):
                rows.append(obs)
        m = score.metrics_batch(np.asarray(rows)).mean(axis=0)
        self.assertGreater(m[7], 6.0)   # s4 (theoretical max 15/2 = 7.5)
        self.assertLess(abs(m[12]), 0.15)  # no Nyquist spike


if __name__ == "__main__":
    unittest.main()
