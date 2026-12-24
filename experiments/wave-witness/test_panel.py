import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel as p


class Tests(unittest.TestCase):
    def test_blocked_edge_and_holdout(self):
        # Top negative mass is exactly one tenth: allow it, exclude the entire next tie.
        train = np.array([[0.95, 0.42, -0.48, z] for z in [0.9, 0.7, 0.7] + [0.2] * 7])
        test = np.array([[-0.8, 0.8, -0.9, 0.7], [-0.8, 0.9, 0.6, 0.8]])
        d = {(4, "fit"): [train], (6, "hold"): [test]}
        for check in (False, True):
            edge, rates = p.fold(d, "hold", "double", check)
            self.assertEqual(edge, 0.7)
            np.testing.assert_allclose(rates, [0, 1, 0.75, 0.5])
            edge, rates = p.fold(d, "hold", "single", check)
            self.assertEqual(edge, 0.48)
            np.testing.assert_allclose(rates, [0, 1, 1, 1])

    def test_nested_means(self):
        a = np.array([[1.0, 0.5, 0.5, 0.0]])
        b = np.array([[0.0, -0.5, -0.5, -1.0]] * 12)
        d = {(4, "a"): [a, b], (5, "a"): [a], (6, "b"): [b], (7, "c"): []}
        np.testing.assert_allclose(p.signed(d), [0.375, -0.125, -0.625])
        for check in (False, True):
            edge, rates = p.fold(d, "b", "double", check)
            self.assertEqual(edge, 1.0)
            np.testing.assert_allclose(rates, [0, 0, 0, 0])

    def test_tie_is_half_credit(self):
        d = {
            (4, "a"): [np.array([[1, 1, 1, 0]])],
            (4, "b"): [np.array([[1e-10, 0, 0, 0]])],
        }
        edge, rates = p.fold(d, "b", "double", False)
        self.assertEqual(edge, 0)
        np.testing.assert_allclose(rates, [0.5, 0.5, 0, 0])


if __name__ == "__main__":
    unittest.main()
