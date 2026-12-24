import sys
import unittest
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo as e
import scope as s
from test_echo import a, b, ex, mark


class TestScope(unittest.TestCase):
    def test_reflect(self):
        t = ex()
        a4 = replace(a, t=a.t + (400000,))
        shift = s.edit([b, a4], [t], [-1])
        self.assertEqual(shift[0], b)
        self.assertEqual(shift[1].t, (0, 200000, 300000, 400000))
        self.assertEqual(s.edit(shift, [replace(t, u=t.v, v=t.u)], [1]), [b, a4])

    def test_prefix_replay(self):
        t = ex()
        self.assertEqual(s.level([a, b], [t], [-1]), 1)
        self.assertEqual(s.level([a, b], [t], [1]), 2)
        self.assertEqual(
            s.level(
                [a, mark(3, [60, 200, 320])],
                [e.issue(a, mark(3, [60, 200, 320]), set())],
                [-1],
            ),
            0,
        )

    def test_keep_order(self):
        c = mark(3, [60, 240, 320, 450])
        self.assertEqual(s.level([a, c], [e.issue(a, c, set())], [-1]), 2)

    def test_tie(self):
        c = mark(3, [60, 200, 320])
        self.assertNotEqual(s.order([a, c]), s.order([mark(2, [0, 200, 300]), c]))
        self.assertEqual(s.order([a, c]), s.order([c, a]))

    def test_vectors(self):
        t = ex()
        n = replace(t, u=t.v, v=t.u)
        flat = replace(t, u=t.v)
        fixed = replace(n, k=4)
        self.assertEqual(
            set(s.vectors([t, n, t, flat, fixed])),
            {(-1, 1, 1, 0, -1), (1, -1, 1, 0, -1), (1, 1, -1, 0, -1)},
        )

    def test_ceiling(self):
        t = ex()
        p = e.Fit(80000, 80000, 0, F(10000))
        w = e.errors([(t, p, 84000)])
        self.assertEqual(s.peak(w), (F(4000), F(2, 5)))
        self.assertEqual(s.specific(w)[1], 0)

    def test_beyond_one(self):
        t = ex()
        p = e.Fit(80000, 80000, 0, F(10000))
        w = e.errors([(t, p, 100000)])
        self.assertEqual(s.peak(w), (20000, 2))
        self.assertEqual(s.peak(e.errors([(t, p, 70000)])), (0, 0))

    def test_bound(self):
        t = ex()
        p = e.Fit(80000, 80000, 0, F(10000))
        n = replace(t, u=t.v, v=t.u, row=4)
        w = e.errors([(t, p, 90000), (n, p, 70000)])
        self.assertEqual(s.specific(w), (10000, 10000))
        self.assertEqual(s.peak(w), (10000, 1))
