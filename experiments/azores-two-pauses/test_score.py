"""Unit tests for experiments/azores-two-pauses/score.py."""
import math
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score  # noqa: E402


class TestAzoresTwoPauses(unittest.TestCase):
    def test_consecutive_runs(self):
        gaps = np.array([0.5, 0.6, 3.2, 0.4, 0.5, 0.6, 2.6, 0.5])
        np.testing.assert_array_equal(score.consecutive_runs(gaps), [1, 2, 0, 1, 2, 3, 0, 1])

    def test_classify_ratio_bands(self):
        self.assertEqual(score.classify_ratio(math.log(1.10)), (True, False, False))
        self.assertEqual(score.classify_ratio(math.log(1.00)), (False, True, True))
        self.assertEqual(score.classify_ratio(math.log(0.97)), (False, False, True))
        self.assertEqual(score.classify_ratio(math.log(1.03)), (False, False, False))
        self.assertEqual(score.classify_ratio(math.log(1.45)), (False, False, False))

    def test_interp_depth_bounds(self):
        arr = np.array([100.0, 200.0, 300.0])
        self.assertAlmostEqual(score.interp_depth(arr, 10.0, 1.0, 10.5), 150.0)
        self.assertTrue(math.isnan(score.interp_depth(arr, 10.0, 1.0, 9.9)))
        self.assertTrue(math.isnan(score.interp_depth(arr, 10.0, 1.0, 12.1)))

    def test_pitch_move_diff_flat_vs_active(self):
        fs = 25.0
        n = 20 * 25
        pitch = np.zeros(n)
        # Active ramp only in last 2 seconds [18, 20)
        for k in range(18 * 25, n):
            pitch[k] = 0.01 * (k - 18 * 25)
        diff = score.pitch_move_diff(pitch, 0.0, fs, 20.0)
        self.assertIsNotNone(diff)
        self.assertGreater(diff, 0.0)
        # Out-of-bounds returns None
        self.assertIsNone(score.pitch_move_diff(pitch, 0.0, fs, 10.0))

    def test_window_count_and_buzz_overlap(self):
        times = np.array([5.0, 10.0, 15.0, 20.0])
        self.assertEqual(score.window_count(times, 10.0, 15.0), 2)
        self.assertTrue(score.overlaps_any([(8.0, 12.0)], 11.0, 14.0))
        self.assertFalse(score.overlaps_any([(8.0, 9.0)], 11.0, 14.0))
        self.assertTrue(score.starts_in_any([(12.0, 18.0)], 10.0, 15.0))
        self.assertFalse(score.starts_in_any([(9.0, 18.0)], 10.0, 15.0))

    def test_dive_bootstrap_sign_and_flip(self):
        events = [
            {"dive": 1, "announced": True, "even": False, "x": 2.0},
            {"dive": 1, "announced": False, "even": True, "x": 1.0},
            {"dive": 2, "announced": True, "even": False, "x": 2.5},
            {"dive": 2, "announced": False, "even": True, "x": 1.0},
        ]
        r1 = score.dive_bootstrap(events, "x", "even", flip=False)
        r2 = score.dive_bootstrap(events, "x", "even", flip=True)
        self.assertAlmostEqual(r1["est"], 1.25)
        self.assertAlmostEqual(r2["est"], -1.25)
        self.assertGreater(r1["defined"], 0)


if __name__ == "__main__":
    unittest.main()
