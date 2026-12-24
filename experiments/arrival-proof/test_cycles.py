import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))


class Cycle(unittest.TestCase):
    def test_every_swap_loses(self):
        import cycles as c

        z = np.array([[6, 7, 2], [3, 6, 8], [9, 1, 6]])
        self.assertEqual(c.margins(z, True), (2, 1, 3, -6, 12))
        self.assertEqual(c.margins(z.T, True), (2, 1, 3, 12, -6))
        for offset in (np.array([20, -10, 25]), np.array([9, 8, 10])[:, None]):
            self.assertEqual(c.margins(z + offset), c.margins(z))
        self.assertEqual(c.classify((2, 1, 3, 0, 5)), "tie")
        self.assertEqual(c.classify((0, 1, 3, -2, 2)), "other")
        self.assertEqual(c.classify(c.margins(z)), "cycle")
        self.assertEqual(c.classify(c.margins(np.eye(3, dtype=int))), "stable")

    def test_cliques(self):
        import cycles as c

        t = [
            (4000, 4005, 4000),
            (14000, 14001, 14020),
            (304000, 304000, 304020),
            (314000, 314000, 314000),
        ]
        p = np.ones((4, 2))
        for check in (False, True):
            edges = c.edges(t, p, check)
            self.assertEqual(len(edges), 5)
            self.assertEqual(c.triples(edges, check), [(0, 1, 2), (1, 2, 3)])
            self.assertEqual(c.greedy(edges), [(0, 1), (2, 3)])
            self.assertEqual(c.greedy(c.triples(edges)), [(0, 1, 2)])
            self.assertEqual(
                c.triples(
                    c.edges(t, np.array([[1, 2], [1, 1], [1, 1], [0, 1]]), check)
                ),
                [],
            )

    def test_empty_and_graph(self):
        import inspect

        import audit as a
        import cycles as c

        self.assertIn("select", inspect.signature(a.load).parameters)
        for check in (False, True):
            s = np.zeros((3, 48000))
            loc, tri, flow = c.graph(s, "37.00", "24.270", check)
            self.assertEqual((len(loc), tri, flow), (0, [], (0, 0, 0)))
            t = np.array([5000, 16000, 27000, 38500])
            for k, delay in enumerate([0, 1, 37]):
                s[k, t + delay] = 1
            loc, tri, flow = c.graph(s, "37.00", "24.270", check)
            self.assertEqual((len(loc), len(tri), flow), (4, 4, (4, 6, 2)))

    def test_spare_matrices(self):
        import cycles as c

        rng = np.random.default_rng(19)
        x = rng.normal(size=40000)
        loc = np.repeat(np.array([4300, 16000, 30000])[:, None], 3, axis=1)
        for check in (False, True):
            out = c.matrices(np.stack([x, x, x]), loc, [(0, 1, 2)], check)
            self.assertEqual(out.shape, (1, 2, 3, 3))
            for z in out[0]:
                self.assertEqual(c.classify(c.margins(z)), "stable")
                np.testing.assert_array_equal(z.diagonal(), [100000000] * 3)
            self.assertEqual(
                c.matrices(np.stack([x] * 3), loc, [], check).shape, (0, 2, 3, 3)
            )

    def test_totals(self):
        import cycles as c

        tri = [(0, 1, 2), (0, 2, 3), (4, 5, 6)]
        z = np.array([[6, 7, 2], [3, 6, 8], [9, 1, 6]])
        loc = np.arange(21).reshape(7, 3)
        counts, examples = c.tally(loc, tri, np.stack([z] * 3), True)
        self.assertEqual(counts, (3, 0, 3, 2))
        self.assertEqual(examples[0][0], (0, 3, 6))
