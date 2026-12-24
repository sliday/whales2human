import unittest
from fractions import Fraction as F
from itertools import permutations

import verify as v


class Checks(unittest.TestCase):
    def test_fixed_edge(self):
        t = (0, 3, 2, 0, 1)
        d = (1, 5, 4, 4, 2)
        legal = [
            p
            for p in permutations(range(5))
            if all(d[j] > t[i] for i, j in enumerate(p))
        ]
        self.assertEqual(v.number(t, d), len(legal))
        for i in range(5):
            for j in range(5):
                self.assertEqual(
                    v.edge(t, d, i, j), F(sum(p[i] == j for p in legal), len(legal))
                )
        self.assertEqual(v.number((2, 3), (3, 2)), 0)
        self.assertEqual(v.number((), ()), 1)

    def test_middle_position(self):
        from test_handoff import example, mark

        r = example() + [mark(6, 3, 4), mark(7, 1, 5)]
        self.assertEqual(v.recheck({"sw061b": r}), (6, 3, 2, 1))

    def test_crossing(self):
        from dataclasses import replace

        from test_handoff import example, mark

        r = example()
        r[2] = replace(r[2], t=2750000)
        self.assertEqual(v.recheck({"sw061b": r + [mark(6, 1, 4)]}), (5, 0, 0, 0))

    def test_expected_count(self):
        from test_handoff import example, mark

        r = example() + [
            mark(6, 3, 4),
            mark(7, 1, 5),
            mark(8, 2, 6),
            mark(9, 1, 7),
            mark(10, 3, 9),
        ]
        n, flex, e = v.check_waits({"sw061b": r})
        self.assertEqual((n, flex, e), (5, 1, F(5, 2)))
