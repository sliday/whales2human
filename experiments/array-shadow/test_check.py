import runpy
import unittest
from pathlib import Path

import numpy as np

path = Path(__file__).with_name("check.py")
m = runpy.run_path(str(path)) if path.exists() else {}


class Recount(unittest.TestCase):
    def test_ghost(self):
        self.assertIn("ideal", m)
        b = 0.25
        np.testing.assert_allclose(
            m["ideal"](),
            [
                0,
                1 / np.sqrt(1 + b * b),
                1
                / np.sqrt(1 + b * b),  # At q the impulses coincide: only gain changes.
                1 / np.sqrt(1 + b * b),
            ],
        )

    def test_switch(self):
        self.assertIn("switch", m)
        self.assertEqual(
            m["switch"](np.array([0, 1, 1, 1, 0]), np.array([0, 1, 1, 0, 1])),
            [1, 1, 1, 2],
        )

    def test_swap(self):
        self.assertIn("replace", m)
        r = np.zeros(500)
        r[150] = 4
        part = np.zeros(104)
        part[9] = 2
        out = m["replace"](r, 150, 12, part)
        self.assertEqual(out.argmax(), 64)
        self.assertEqual(out.sum(), 2)
        self.assertIsNone(m["replace"](r, 300, -12, part))

    def test_opposite_order(self):
        self.assertIn("rebuild", m)
        a = (30000, 1, -10)
        b = (45000, -19, 690)
        x = np.random.default_rng(8).normal(size=(3, 60000))
        for i, j in [(a, b), (b, a)]:
            for amp in (0.25, 0.125, 1.0, 0.5):
                test = m["rebuild"](x, i, j, amp)
                orig = m["s"]["cases"](x, i, j, amp)
                expected = np.array([m["s"]["score"](*case) for case in orig]).T
                np.testing.assert_allclose(test, expected, atol=1e-11)

    def test_minimum(self):
        self.assertIn("ceiling", m)
        a = np.zeros((5, 4))
        b = np.zeros((10, 4))
        a[:, 0] = 0.7
        b[:, 0] = 0.8
        a[0, 2] = 0.95
        b[:3, 2] = 0.7
        self.assertEqual(m["ceiling"]([a, b]), 0.5)
        b[:, 0] = 0.7
        self.assertEqual(m["ceiling"]([a, b]), 0.0)


if __name__ == "__main__":
    unittest.main()
