"""Synthetic edge cases. No recordings needed."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run
import steer


def marks(times, angle, level=10):
    return np.array([[t, angle, 5., level] for t in times], dtype=float)


class Audit(unittest.TestCase):
    def test_steered_pulses(self):
        # Up = +z, so zero azimuth points along +y and 90 points along -x.
        grid = steer.steering_grid({"up": np.array([0., 0., 1.]), "T": np.eye(3)})
        rays = ([0, 1, 0], [-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, .8, .6])
        signals = []
        for u in rays:
            t = np.arange(-24, 25) + (steer.lander.VERT @ u * 16000 / 1500)[:, None]
            signals.append(np.exp(-.16*t*t)*np.cos(1.4*t))
        idx = steer.bearings(np.stack(signals, axis=1), grid)
        np.testing.assert_array_equal(steer.AZ[idx], [0, 90, -90, -180, 0])
        np.testing.assert_array_equal(steer.EL[idx], [0, 0, 0, 0, 36])
        self.assertEqual(steer.bearings(np.zeros((4, 1, 49)), grid)[0], -1)

    def test_order_and_angles(self):
        # Exactly 90 degrees, 55 s. Drop a near direction, a steep event and a tie.
        row = {"events": "1:175:stop:60:0:16 2:-95:start:71:1:15 3:-96:start:71:1:15 "
                         "4:0:start:49:45:16 5:0:start:60:4:12 6:19:start:56:4:13"}
        self.assertEqual([(a.index, b.index) for a, b in run.pairs(row)], [(1, 2), (1, 6)])

    def test_wrap_and_start(self):
        x = marks([120 + 5*k + s for k in range(10) for s in (0, .5)], -179)
        e = run.Event(0, 178, "start", 120, 5)
        self.assertTrue(run.reproduces(x, e))
        self.assertFalse(run.reproduces(x[:-1], e))
        self.assertFalse(run.reproduces(np.vstack([marks([0], 178), x]), e))
        x[:, 1] = -176
        self.assertFalse(run.reproduces(x, e))  # 6 degrees exactly

    def test_stop(self):
        x = marks([5*k + s for k in range(14, 24) for s in (0, .5)], 45)
        e = run.Event(0, 45, "stop", 120, 5)
        self.assertTrue(run.reproduces(x, e))
        self.assertFalse(run.reproduces(np.vstack([x, marks([120], 45)]), e))
        self.assertTrue(run.reproduces(np.vstack([x, marks([240], 45)]), e))

    def test_guard_interval(self):
        x = marks([88, 89, 90, 91], 177)
        self.assertEqual(run.search(x, 100, -179, 5)[0], (1, 0, 1, 0))
        self.assertEqual(run.search(x, 96, -179, 5)[0], (0, 0, 0, 0))
        self.assertEqual(run.search(x, 105, -177, 5)[0], (0, 0, 0, 1))

    def test_before_first_and_after_last(self):
        x = marks([35, 35.1, 35.5, 36, 36.5], -110)
        flags = run.search(x, 100, -110, 5)[0]
        self.assertEqual(flags, (1, 1, 1, 0))
        self.assertEqual(run.search(x[1:], 101, -110, 5)[0][0], 0)
        later = marks([95, 96, 97, 98, 102], -110, 20)
        self.assertEqual(run.search(np.vstack([x, later]), 100, -110, 5)[0], flags)

    def test_echo_distinct_peaks(self):
        x = marks([60, 61, 62, 63], 30)
        y = marks([59.8, 60.8, 61.795], -70, 20)
        flags, veto, first = run.search(np.vstack([x, y]), 100, 30, 5)
        self.assertEqual(flags, (0, 0, 1, 0))
        self.assertEqual(veto, 1)
        self.assertIsNone(first)
        y[:, 0] = [59.8, 59.801, 59.802]
        self.assertFalse(run.possible_copy(x, y))

    def test_noise(self):
        x = np.zeros(400)
        x[100:145] = 3
        self.assertEqual(run.background(x, 145, 100), 3)
        self.assertEqual(run.background(x, 100, 145), 3)


if __name__ == "__main__":
    unittest.main()
