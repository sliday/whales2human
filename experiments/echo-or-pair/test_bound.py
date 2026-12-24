import unittest

import numpy as np

# isort: split
import limits as b


class BoundTest(unittest.TestCase):
    def test_strict(self):
        x = np.array([[8, 3, 6, 9, 9], [6, 3, 4, 4, 8], [4, 3, 5, 3, 9]])
        w = [1, 3, 6]
        self.assertEqual(b.ceiling(x, w, 2), (5, [4, 0, 1, 1, 10]))
        self.assertEqual(b.ceiling(x, w, 4), (9, [0, 0, 0, 0, 0]))

    def test_weighted_rank(self):
        # First win: 1 vs 0, loss vs 3; second win: 3 vs 0 and tie vs 3.
        x = np.array([[1, 0, 0, 0], [3, 0, 0, 3]])
        w = [1, 3]
        keys = [("a", 1, 2), ("b", 4, 5)]
        self.assertEqual(b.rank(x, w, keys, 0), [(1 + 3 + 4.5) / 16] * 2)
        self.assertEqual(b.rank(x, w, keys, 1), [0.625, 0.625])

    def test_complex_inner(self):
        z = np.ones((89, 2), complex)
        z[:, 1] = (-1) ** (np.arange(89) // 2)
        self.assertAlmostEqual(b.complement(z), 1)
        self.assertAlmostEqual(b.complement(abs(z)), 0)
