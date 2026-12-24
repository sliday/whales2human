import unittest
from pathlib import Path

import numpy as np


class Second(unittest.TestCase):
    def test_orthogonal_and_switched(self):
        self.assertTrue(Path(__file__).with_name("verify.py").is_file(), "no recount")
        import verify as v

        a, b = np.random.default_rng(11).normal(size=(2, 100))
        ab = v.features([a, b])
        ba = v.features([20 * b, -1 * a])
        self.assertEqual(v.cost(ab, ba), 0)
        self.assertEqual(v.cost(ab, ab), 1)
        self.assertEqual(v.cost(ab, v.features([a, a])), 0.5)
        self.assertEqual(v.cost(ab, v.features([a, 0 * b])), 0.5)

    def test_graph(self):
        self.assertTrue(Path(__file__).with_name("verify.py").is_file(), "no recount")
        import verify as v

        marks = [
            [5000, 6200, 30000, 40000, 45000],
            [5030, 6200, 30000, 40000, 45000],
            [6200, 30000, 40000, 45000],
        ]
        flow, pairs = v.independent(marks, 40, 24)
        self.assertEqual(flow, (5, 5, 4, 5, 5, 3))
        self.assertEqual(pairs, [((30000,) * 3, (40000,) * 3)])
