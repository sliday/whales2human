"""Deterministic fixtures for the time and depth comparisons."""

import itertools
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair as p


def tag(t=0, n=12):
    return p.Track(
        t + np.arange(n) * 600,
        np.arange(n) + 1,
        np.full(n, 120.0),
        np.arange(n, dtype=float) % 2,
    )


class Tests(unittest.TestCase):
    def test_mask_splits_runs(self):
        a, b = tag(), tag(300)
        b.m[5] = np.nan
        self.assertEqual(p.spans(a, b), [(1, 0, 5), (7, 6, 4)])

    def test_exact_thirds_phase(self):
        x = np.array([1.0, 0, 1, 0, 0, 1])
        v = np.array([10, -10, 11, -11, 1, 1])
        np.testing.assert_allclose(p.null(x, v, "full"), [0.5, 0.5, 1, 0, 0.5, 0.5])

    def test_conditioning(self):
        a, b = np.array([1.0, 0, 1, 0]), np.array([1.0, 0, 0, 1])
        k = np.eye(4)

        def choices(m):
            return [m, m[[1, 0, 2, 3]]]

        literal = np.mean(
            [p.metrics(k, x, y) for x, y in itertools.product(choices(a), choices(b))],
            axis=0,
        )
        np.testing.assert_allclose(
            p.metrics(k, np.mean(choices(a), 0), np.mean(choices(b), 0)), literal
        )

    def test_time_guard(self):
        b = tag()
        self.assertEqual(p.issue(b, tag(), 6)[0], 5)
        self.assertEqual(p.issue(b, tag(1), 6)[0], 4)
        self.assertEqual(p.issue(b, tag(-1), 6)[0], 5)
        self.assertEqual(p.after(tag(), 3600), 8)

    def test_no_future(self):
        b, a = tag(), tag(1)
        z = p.issue(b, a, 6)
        b.m[6:] = np.nan
        a.m[4:] = np.nan
        b.z[7:] = np.nan
        a.z[5:] = np.nan
        self.assertEqual(p.issue(b, a, 6), z)
        a.z[2] = np.nan
        self.assertEqual(p.issue(b, a, 6), "mask")

    def test_equal_hours(self):
        rows = [("a", 1), ("a", 1), ("a", 2), ("b", 2)]
        values = np.array([[1.0], [0.0], [0.25], [0.5]])
        self.assertAlmostEqual(p.reduce(rows, values)[0], 0.4375)
        self.assertAlmostEqual(p.reduce(rows, values, omit=1)[0], 0.375)

    def test_training_gap(self):
        np.testing.assert_array_equal(
            p.training(np.array([35399, 35400, 35401]), 2), [True, True, False]
        )

    def test_logit(self):
        x = np.array([[1.0, 0.0]] * 4)
        self.assertAlmostEqual(
            p.fit(x, np.array([0.0, 0.0, 1.0, 0.0]))[0], np.log(1 / 3)
        )


if __name__ == "__main__":
    unittest.main()
