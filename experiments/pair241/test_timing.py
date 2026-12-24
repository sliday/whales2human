"""Exact-count checks, including fixed depth margins."""

import itertools
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import timing as s


class Test(unittest.TestCase):
    def test_convolution(self):
        a = s.law(5, 2, 2)
        b = s.law(3, 1, 1)
        actual = np.convolve(a, b)
        literal = [
            sum(i < 2 for i in x) + int(j == 0)
            for x in itertools.combinations(range(5), 2)
            for j in range(3)
        ]
        np.testing.assert_allclose(actual, np.bincount(literal) / len(literal))

    def test_boundaries(self):
        z = np.array([199.0, 200.0, 200.0, 235.0, 299.0])
        v = np.array([0.0, 10.0, -10.0, 11.0, -11.0])
        self.assertEqual(list(s.labels(z, v, False)), [1, 2, 2, 2, 2])
        self.assertEqual(list(s.labels(z, v, True)), [3, 6, 6, 7, 5])

    def test_fixed_margins(self):
        self.assertEqual(list(s.law(4, 4, 2)), [0.0, 0.0, 1.0])
        self.assertEqual(list(s.law(4, 0, 2)), [1.0])


if __name__ == "__main__":
    unittest.main()
