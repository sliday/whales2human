"""Regression cases; no field recordings required."""

import runpy
import unittest
from pathlib import Path

import numpy as np

script = Path(__file__).with_name("shadow.py")
m = runpy.run_path(str(script)) if script.exists() else {}


class Cuts(unittest.TestCase):
    def test_cross(self):
        self.assertIn("cosines", m)
        np.testing.assert_allclose(
            m["cosines"](np.array([1.0, 0]), np.array([0.0, 0.0, -2.0, 0.0, 1.0])),
            [0, 0, 1, 0],
        )

    def test_lags(self):
        self.assertIn("detect", m)
        for h, ratio in [(-780, -38.0), (880, 45.0)]:
            z = np.random.default_rng(1)
            r, f = z.normal(size=(2, 25000)) * 0.001
            w = z.normal(size=19)
            w[9] = 10
            r[9991:10010] = w
            f[9991 + h : 10010 + h] = -w
            marks, stats = m["detect"](r, f, ratio, 25.0)
            self.assertIn((10000, 20, h + 20), marks)
            self.assertEqual(stats[0], sum(stats[1:]))
            f[14991 + h : 15010 + h] = w
            f[9991 + h + 200 : 10010 + h + 200] = w
            self.assertFalse(m["detect"](r, f, ratio, 25.0)[0])

    def test_edges_and_matching(self):
        self.assertIn("pairs", m)
        a, b, c, d, e, f = [
            (t, 0, j)
            for t, j in [
                (10000, 0),
                (19999, 501),
                (20000, 500),
                (20001, -1),
                (519999, 1),
                (1020000, -500),
            ]
        ]
        self.assertEqual(m["pairs"]([a, b, c, d, e, f]), [(a, c), (b, e)])

    def test_delay_not_wrap(self):
        self.assertIn("cases", m)
        z = np.random.default_rng(2)
        x = z.normal(size=(3, 30000))
        a, b = (2000, 5, -180), (18000, -20, 780)
        pos, drop, echo, quiet = m["cases"](x, a, b, 0.25)
        for k in [1, 2, 3]:
            np.testing.assert_array_equal(pos[k], drop[k])
            np.testing.assert_array_equal(pos[k], echo[k])
        for k in [0, 2, 3]:
            np.testing.assert_array_equal(drop[k], quiet[k])
        self.assertGreater(np.linalg.norm(drop[1] - quiet[1]), 0.0)
        na = np.linalg.norm(x[1, 1970:2030])
        nb = np.linalg.norm(x[1, 17970:18030])
        np.testing.assert_allclose(
            pos[0] - drop[0], x[0, 17980:18060] * 0.25 / nb, atol=1e-15
        )
        np.testing.assert_allclose(
            echo[0] - drop[0], x[0, 1947:2027] * 0.25 / na, atol=1e-15
        )
        np.testing.assert_allclose(
            pos[3], x[2, 2723:2827] / na + x[2, 18748:18852] * 0.25 / nb, atol=1e-15
        )

    def test_partial(self):
        self.assertIn("score", m)
        a = np.zeros(80)
        a[10] = 1
        b = np.zeros(80)
        b[60] = 1
        ap = np.pad(-a, (0, 24))
        bp = np.pad(b, (24, 0))
        np.testing.assert_allclose(
            m["score"](a + 0.25 * b, ap, ap, bp), [1 / np.sqrt(17), 1, 1]
        )
        np.testing.assert_allclose(m["score"](a, ap, ap, bp), [0, 0, 0])

    def test_equal_date(self):
        self.assertIn("summary", m)
        a = np.ones((2, 3, 4)) * 0.55
        b = np.zeros((10, 3, 4))
        b[:, :, 1] = 1
        np.testing.assert_allclose(m["summary"]([a, b])[0], [0.5, 1, 0.5, 0.5, 0.25])

    def test_cap(self):
        self.assertIn("bound", m)
        a = np.zeros((5, 4))
        b = np.zeros((10, 4))
        a[:, 0] = 0.7
        b[:, 0] = 0.8
        a[0, 2] = 0.95
        b[:3, 2] = 0.7
        self.assertAlmostEqual(m["bound"]([a, b]), 0.5)
        b[:, 0] = 0.7
        self.assertEqual(m["bound"]([a, b]), 0.0)

    def test_gates(self):
        self.assertIn("gate", m)
        good = np.zeros((3, 5))
        good[1] = [0.75, 0.1, 0.1, 0.1, 0.7]
        self.assertEqual(m["gate"]([10, 10, 10, 70], good, [0.1] * 4), "pass")
        self.assertEqual(m["gate"]([9, 11, 10, 70], good, [0.1] * 4), "inconclusive")
        self.assertEqual(m["gate"]([10, 10, 10, 70], good, [0.1, 0, 0.1, 0.1]), "fail")
        good[1, 2] = 0.101
        self.assertEqual(m["gate"]([10, 10, 10, 70], good, [0.1] * 4), "fail")


if __name__ == "__main__":
    unittest.main()
