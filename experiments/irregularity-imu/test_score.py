"""Unit tests for experiments/irregularity-imu/score.py."""
import math
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


class TestIrregularityImu(unittest.TestCase):
    def test_tilt_rate_is_compass_invariant(self):
        fs = 10.0
        n = 200
        t = np.arange(n) / fs
        pitch = 0.3 * np.sin(0.5 * t)
        roll = 0.2 * np.cos(0.4 * t)
        head1 = np.linspace(0.0, 2.0, n)
        head2 = -head1 + 1.1  # flipped compass axis
        aw = np.zeros((n, 3))
        tilt1, jerk1, turn1, val1 = score.compute_tilt_jerk_turn(pitch, roll, head1, aw, fs)
        tilt2, jerk2, turn2, val2 = score.compute_tilt_jerk_turn(pitch, roll, head2, aw, fs)
        np.testing.assert_allclose(tilt1, tilt2, atol=1e-12)
        np.testing.assert_allclose(jerk1, jerk2, atol=1e-12)
        self.assertTrue(bool(np.all(val1 & val2)))
        # Compass-based turn should differ when heading axis is flipped with tilt
        self.assertGreater(float(np.max(np.abs(turn1 - turn2))), 0.1)

    def test_window_delta_and_nan_rejection(self):
        fs = 10.0
        arr = np.full(300, 1.0)
        arr[180:200] = 3.0  # [-2, 0] s around t=20s
        valid = np.ones(300, dtype=bool)
        d = score.window_delta(arr, valid, fs, 20.0, (-2.0, 0.0))
        self.assertAlmostEqual(d, math.log(3.0 + 1e-4) - math.log(1.0 + 1e-4), places=10)
        valid[100] = False  # inside rest window [-12, -6] s
        self.assertIsNone(score.window_delta(arr, valid, fs, 20.0, (-2.0, 0.0)))

    def test_ols_exact(self):
        rng = np.random.default_rng(5)
        n = 80
        ll = rng.uniform(-0.5, 0.5, n)
        y = 1.0 - 0.8 * np.abs(ll) + 0.15 * ll
        X = np.column_stack([np.ones(n), np.abs(ll), ll])
        b = score.fit_ols(X, y)
        self.assertAlmostEqual(float(b[1]), -0.8, places=10)
        self.assertAlmostEqual(float(b[2]), 0.15, places=10)


if __name__ == "__main__":
    unittest.main()