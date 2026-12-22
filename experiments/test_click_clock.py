"""python3 -m unittest experiments/test_click_clock.py"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from click_clock import FAR, SIDE, lasting, match


class ClickClock(unittest.TestCase):
    def test_finds_movement_that_comes_late(self):
        long = np.convolve(np.random.default_rng(1).normal(size=2 * SIDE + 401), np.ones(20), "same")
        reference = np.stack([long[200:-200]] * 2)
        for late in (-120, 0, 70):
            moved = np.stack([np.roll(long, late)[200:-200]] * 2)
            self.assertEqual(match(moved, reference).argmax() - FAR, late)

    def test_measures_missing_seconds(self):
        t = np.arange(0, 400, .1)
        depth = 300 + .6 * t + 2 * np.sin(t / 40)
        i, step, before, after = lasting(np.r_[depth[:2000], depth[2112:]])        # 11.2 s are gone
        j = np.abs(step).argmax()
        self.assertLess(abs(i[j] - 2000), 10)
        self.assertAlmostEqual(step[j] / ((before[j] + after[j]) * 5), 11.2, delta=.5)
        self.assertLess(np.abs(lasting(depth)[1]).max(), .1)


if __name__ == "__main__":
    unittest.main()
