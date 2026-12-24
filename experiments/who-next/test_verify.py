import unittest
from collections import Counter
from itertools import product

import verify as v


class Recount(unittest.TestCase):
    def test_cut(self):
        r = v.Row(1, 0, 1, 50000, 70000)
        self.assertEqual(v.clip(r, 120000), r)
        self.assertEqual(v.clip(r, 119999).y, 0)
        self.assertEqual(v.clip(r, 49999).x, 0)
        self.assertEqual(v.clip(r, 49999).y, 0)

    def test_reference(self):
        for n in range(1, 11):
            self.assertEqual(
                v.path_hist(n),
                Counter(
                    sum(z[i] * z[i + 1] for i in range(n - 1))
                    for z in product((0, 1), repeat=n + 1)
                ),
            )

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            v.index([11, 22, 11], lambda x: x)

    def test_triad(self):
        a = v.Row(3, 2000000, 1, 200000, 100000)
        b = v.Row(2, 1000000, 2, 200000, 100000)
        c = v.Row(1, 0, 3, 100000, 200000)
        rows = [c, b, a, v.Row(4, 2400000, 2, 100000, 100000)]
        self.assertEqual(v.rebuild(rows, 2)[:4], (b, c, 1, (3, 2)))
        self.assertEqual(v.label(rows, 2, b, c), ("B", 4))
        self.assertEqual(
            v.rebuild([c, b, a, v.Row(4, 2300000, 2, 100000, 100000)], 2), "busy"
        )
