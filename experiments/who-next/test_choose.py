import unittest
from dataclasses import replace
from fractions import Fraction as F

import choose as c


def mark(i, role, t, d=100000):
    return c.Mark(i, role, t, 200000 + d, 200000)


C = mark(2, 3, 0, -100000)
B = mark(3, 2, 1000000)
A = mark(4, 1, 2000000)
N = mark(5, 3, 3000000)
ABC = [C, B, A]


class Clock(unittest.TestCase):
    def issue(self, rows=ABC):
        return c.issue(rows, rows.index(A))

    def test_latest(self):
        q = self.issue()
        self.assertEqual(q.marks, (A, B, C))
        self.assertEqual(q.signs, (1, 1, -1))
        self.assertEqual(q.vote, 1)
        self.assertEqual(q.weights, (3, 2))
        self.assertEqual(
            q.probs(), (F(2, 3), F(2, 3), F(3, 5), F(3, 5), F(3, 4), F(3, 7))
        )

    def test_no_imputation(self):
        for a in [mark(6, 2, 1600000), mark(6, 2, 1100000, -200000)]:
            self.assertEqual(self.issue([C, B, a, A]), "reference")
        self.assertEqual(self.issue([B, A]), "short")

    def test_endpoints(self):
        self.assertEqual(self.issue([C, replace(B, t=1500000), A]), "reference")
        self.assertEqual(self.issue(ABC + [replace(N, t=A.end)]), "busy")
        self.assertEqual(self.issue(ABC + [replace(N, t=A.end + 1)]), self.issue())
        self.assertEqual(self.issue([C, B, replace(B, t=A.t), A]), "busy")
        self.assertEqual(self.issue([C, replace(B, t=0), A]), "tie")
        self.assertTrue(replace(B, x=20000, y=600000).valid)
        self.assertFalse(replace(B, x=19999).valid)
        self.assertFalse(replace(A, y=600001).valid)

    def test_span(self):
        self.assertEqual(self.issue([replace(C, t=-28000000), B, A]).marks[2].role, 3)
        self.assertEqual(self.issue([replace(C, t=-28000001), B, A]), "short")
        self.assertEqual(
            [
                len(s)
                for s in c.split([C, replace(B, t=8000000), replace(A, t=16000001)])
            ],
            [2, 1],
        )

    def test_outcomes(self):
        for t, role, expect in [
            (2599999, 3, "soon"),
            (2600000, 1, "self"),
            (2600000, 4, "other"),
            (2600000, 3, "C"),
            (10000000, 2, "B"),
            (10000001, 2, "end"),
        ]:
            self.assertEqual(
                c.outcome(self.issue(), ABC + [mark(5, role, t)], 2), expect
            )
        self.assertEqual(c.outcome(self.issue(), ABC + [N, replace(N, i=6)], 2), "tie")
        self.assertEqual(c.outcome(self.issue(), ABC, 2), "end")

    def test_follower(self):
        q = self.issue([mark(8, 1, -1000000), *ABC])
        self.assertEqual(q.weights, (3, 5))
        self.assertEqual(q.probs()[1], F(1, 3))
        self.assertEqual(
            self.issue([mark(8, 1, -1000000), mark(9, 4, -500000), *ABC]).weights,
            (3, 2),
        )

    def test_reflect(self):
        r = replace(A, x=A.y, y=A.x)
        q = c.issue([C, B, r], 2)
        self.assertEqual(q.vote, -1)
        self.assertEqual(q.probs()[4], self.issue().probs()[5])
        self.assertEqual(q.marks[0].end, A.end)
        self.assertEqual(c.vote((1, 0, -1)), 0)
        self.assertEqual(c.vote((-1, 1, 1)), 0)
        self.assertEqual(c.vote((0, 1, -1)), 0)

    def test_spacing_reserves_unscored(self):
        rows = ABC + [mark(5, 1, 3000000), mark(6, 2, 4000000)]
        qs, rej = c.decisions(rows)
        self.assertEqual(
            [(q.a.i, q.spaced) for _, q in qs][:2], [(4, True), (5, False)]
        )
        self.assertEqual(sum(rej.values()) + len(qs), len(rows))

    def test_rotation(self):
        q = self.issue()
        z = c.losses(q, 1, [1, 1, -1])
        self.assertEqual(z[-1], (2 * F(1, 4) ** 2 + F(4, 7) ** 2) / 3)
        self.assertNotEqual(z[-1], ((2 * F(1, 4) + F(4, 7)) / 3) ** 2)

    def test_weighting(self):
        self.assertEqual(c.mean_groups({"x": [(1, 2)], "y": [(2, 3), (4, 5)]}), (2, 3))
        self.assertEqual(c.mix(F(-1, 2), F(1, 4)), (0, 0))
        self.assertEqual(c.mix(F(1, 8), F(1, 4)), (F(1, 2), F(1, 16)))
        self.assertEqual(c.mix(F(1, 2), F(1, 4)), (1, F(3, 4)))
