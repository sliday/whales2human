import unittest
from fractions import Fraction as F

import ceiling as c


class Envelope(unittest.TestCase):
    def test_clips(self):
        self.assertEqual(c.knots(30000, 40000, 25000), {F(1, 8), F(1, 4)})
        self.assertEqual(c.knots(590000, -20000, 20000), {F(1, 2)})
        self.assertEqual(c.saving(30000, 40000, 25000, F(1, 8)), 5000)
        self.assertEqual(c.saving(30000, 40000, 25000, F(1)), 0)

    def test_joint_interior(self):
        # E rises from 0 to 1, C rises from -1 to 1. Interior apex at C=0.
        u = (F(0), F(0), F(0), F(-1))
        v = (F(1), F(0), F(1), F(1))
        self.assertEqual(c.cross(u, v), (F(1, 2), F(0), F(1, 2), F(0)))
        self.assertIsNone(c.cross(u, u))

    def test_two_fractions(self):
        # At k=1 the positive sign saves 10 and costs 10 in control;
        # the negative sign costs 10 for both. Two fractions can drop the latter.
        arm = (100000, 10000, 90000)
        bad = (100000, 10000, 110000)
        neg = (100000, -10000, 90000)
        data = [(arm, bad, F(1, 2)), (neg, neg, F(1, 2))]
        common = c.best(data, False)
        two = c.best(data, True)
        self.assertEqual(common[:3], (0, 10000, 0))
        self.assertEqual(two[:3], (5000, 10000, 5000))
        self.assertEqual(two[3][:2], (0, 1))

    def test_interior_optimum(self):
        # Control reaches its optimum at .25; its gain becomes negative above .5.
        # E peaks at .4; the joint maximum is strictly between the neighboring knots.
        data = [((100000, 10000, 96000), (100000, 20000, 95000), F(1))]
        for two in (True, False):
            result = c.best(data, two)
            self.assertEqual(result[2], 3000)
            self.assertEqual(result[3][1], F(1, 2))

    def test_pair_weights(self):
        q = c.r.Issue(
            c.r.Call(1, "sw106a", 1, 0, (1, 2, 30000)),
            "entry",
            False,
            20000,
            40000,
            50000,
        )
        b = c.r.Issue(
            c.r.Call(2, "sw114b", 1, 0, (1, 2, 30000)),
            "entry",
            False,
            20000,
            40000,
            50000,
        )
        self.assertEqual(
            [x[2] for x in c.weighted([(q, q), (b, b), (q, q)], {1: 60000, 2: 60000})],
            [F(1, 4), F(1, 2), F(1, 4)],
        )

    def test_false_success(self):
        q = c.r.Issue(
            c.r.Call(2, "sw106a", 1, 0, (90000, 90000, 110000)),
            "entry",
            False,
            100000,
            120000,
            100000,
        )
        self.assertEqual(c.state(q, 93000), (True, False))
        self.assertEqual(c.state(q, 110000), (False, True))
        self.assertEqual(c.state(q, 120000), (False, False))
