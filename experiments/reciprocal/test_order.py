"""Synthetic checks of the Norwegian arrival-order calculation."""
import io
import runpy
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

order = runpy.run_path(str(Path(__file__).with_name("order.py")))
chains, fit, score = order["chains"], order["fit"], order["score"]
ZERO = np.zeros((1, 2))


def direct(x, clocks, error, speed):
    """Test each ordered pair of bounds without sorting or propagation."""
    valid = []
    for offset, drift in clocks:
        travel = [1500 * abs(d - offset - drift * t) for t, d, _ in x]
        valid.append(all(
            max(z, travel[i] - error) <= travel[j] + error + (speed or 0) * abs(t - u) + 1e-7
            for i, (t, _, z) in enumerate(x)
            for j, (u, _, _) in enumerate(x)
            if speed is not None or i == j
        ))
    return clocks[valid]


class OrderTest(unittest.TestCase):
    def test_matched_marks_cannot_enter_both_sets(self):
        long = np.r_[0, np.cumsum(np.arange(52, 63) / 256)]
        short = np.arange(5) + 100
        a = np.r_[long, short]
        b = np.r_[long, long[:5] + 2.75, short + 0.5]
        # A second match reuses the first five marks on one receiver only.
        for first, second in ((a, b), (b, a)):
            test, train, discarded = chains(first, second)
            self.assertEqual(test, [[(i, i) for i in range(12)]])
            self.assertEqual(discarded, 1)
            self.assertEqual(len(train), 1)
            summary, _ = order["summarize"](train, first, second, first, second)
            assert_array_equal(abs(summary[0, 1:]), [0.5, 0.5])

    def test_matching_thresholds(self):
        a = np.arange(5, dtype=float)
        self.assertEqual(len(chains(a, a - 3)[1]), 1)
        self.assertEqual(chains(a, a + 3), ([], [], 0))
        self.assertEqual(chains(a, a + [0, 0, 0, 0, 0.0021]), ([], [], 0))
        a[1] = 0.2
        self.assertEqual(chains(a, a), ([], [], 0))

    def test_sweeps_match_direct_constraints_with_ties(self):
        t = np.array([-1600, -900, -899, -899, -872, 1205, 1214])
        d = np.array([0.61, 0.45, -0.46, 0.463, -0.5, 0.635, -0.642]) + 0.18 + 25e-6 * t
        z = np.array([850, 650, 630, 550, 720, 850, 860])
        x = np.column_stack((t, d, z))[[3, 5, 1, 0, 2, 6, 4]]
        grid = np.array([(o, p * 1e-6) for p in (-50, 0, 25, 50)
                         for o in (-0.5, 0, 0.15, 0.18, 0.21, 0.4)])
        for error, speed in ((30, 10), (100, 20), (30, None)):
            expected = direct(x, grid, error, speed)
            self.assertTrue(0 < len(expected) < len(grid))
            assert_array_equal(fit(x, error, speed, grid), expected)

    def test_adjacent_checks_miss_impossible_speed(self):
        x = np.array([[0, 0.30, 0], [1, 0.33, 0], [2, 0.36, 0]])
        for lags in (x[:, 1].copy(), x[::-1, 1].copy()):
            x[:, 1] = lags
            for pair in (x[:2], x[1:]):
                assert_array_equal(fit(pair, 30, 5, ZERO), ZERO)
            self.assertEqual(len(fit(x, 30, 5, ZERO)), 0)

    def test_empty_training_and_impossible_fit_differ(self):
        assert_array_equal(fit(np.empty((0, 3)), clocks=ZERO), ZERO)
        y = np.array([[0, 0.2, 330], [100, -0.2, 331]])
        assert_array_equal(fit(y[:1], clocks=ZERO), ZERO)
        empty = fit(y, clocks=ZERO)
        self.assertEqual(len(empty), 0)
        self.assertEqual(score(y, np.array([1, -1]), empty, 30), ("??", None))
        with self.assertRaises(ValueError):
            fit(np.array([[0, np.nan, 0]]), clocks=ZERO)

    def test_disconnected_clocks_and_simultaneous_agreement(self):
        grid = np.column_stack((np.arange(-3, 4) / 10, np.zeros(7)))
        y = np.array([[0, 0, 300], [1, 0, 300]])
        clocks = fit(y, 0, 0, grid)
        assert_array_equal(clocks, grid[[0, 1, 5, 6]])
        # Neither sign is forced, yet each clock agrees with exactly one label.
        self.assertEqual(score(y, np.array([1, -1]), clocks, 0), ("??", (1, 1)))

    def test_margin_tie_and_missing_label(self):
        y = np.zeros((7, 3))
        y[:, 1] = [0.2, -0.2, 0.02, -0.02, 0, 0.2, -0.25]
        labels = np.array([1, -1, 1, -1, 1, 0, 1])
        self.assertEqual(score(y, labels, ZERO, 30), ("++???-x", (4, 4)))

    def test_buffer_includes_both_endpoints_and_refits_each_block(self):
        x = np.array([[0, 0, 2000], [600, 0, 2000], [1800, 0, 2000]])
        y = np.array([[600, 2, 0], [1200, -2, 0], [1801, 2, 0]])
        # Only the first block removes all three impossible depth observations.
        out = io.StringIO()
        with redirect_stdout(out):
            full = order["evaluate"](x, y, np.array([1, -1, 1]), "joint")
        self.assertEqual(len(full), 0)
        self.assertIn("joint buffered ++?", out.getvalue().splitlines())


class EnvelopeTest(unittest.TestCase):
    def test_leftmost_with_tied_open_endpoints(self):
        intervals = [(0, 1), (0, 2), (1, 2), (2, 4)]
        rows = list(product(intervals, repeat=4))
        starts, ends = np.array(rows).T.swapaxes(1, 2)
        lower = np.resize([0.5, 1, 1.5, 2], len(rows))
        for k in range(5):
            expected = [
                min(x for x in [lo, *right] if x >= lo and sum(a < x < b for a, b in row) <= k)
                for lo, right, row in zip(lower, ends, rows)
            ]
            assert_array_equal(order["envelope"].leftmost(starts, ends, lower, k), expected)

    def test_depth_bounds_include_off_grid_clocks(self):
        # At 5000 s these four open intervals exclude the effective offset.
        bad = [(-1.5, 0.173), (-1.5, -0.243), (0.411, 1.5), (0.543, 1.5)]
        x = np.array([[5000, (a+b)/2, 30 + 750*(b-a)] for a, b in bad])
        y = np.array([[-5000, 0.2, 0], [0, -0.1, 0], [5000, 0.5, 0]])
        for k, edges in ((0, (0.173, 0.411)), (1, (-0.243, 0.543))):
            lo, hi = order["envelope"].cover(x, y, k=k)
            exact = []
            for q, ppm in product(edges, (-50, -7.051, 31.049, 50)):
                p = ppm * 1e-6
                offset = q - 5000 * p
                error = 1500 * abs(x[:, 1] - offset - p*x[:, 0]) + 30
                self.assertEqual(np.count_nonzero(error + 1e-7 < x[:, 2]), k)
                exact.append(y[:, 1] - offset - p*y[:, 0])
            self.assertTrue(np.all(lo <= np.min(exact, axis=0)))
            self.assertTrue(np.all(hi >= np.max(exact, axis=0)))
            assert_allclose(lo, np.min(exact, axis=0), atol=0.000501)
            assert_allclose(hi, np.max(exact, axis=0), atol=0.000501)

    def test_speed_forces_offset_between_grid_points(self):
        x = np.array([[-1000, 0.301, 0], [1000, -0.099, 0]])
        # At constant range the opposite signs require offset 0.101 s.
        witness = np.array([[0.101, -17.049e-6]])
        assert_array_equal(direct(x, witness, 0, 0), witness)
        self.assertEqual(len(fit(x, 0, 0)), 0)
        y = np.zeros((1, 3))
        lo, hi = order["envelope"].cover(x, y, speed=0, e=0)
        self.assertLessEqual(lo[0], -0.101)
        self.assertGreaterEqual(hi[0], -0.101)
        self.assertLess(hi[0] - lo[0], 4e-9)


if __name__ == "__main__":
    unittest.main()
