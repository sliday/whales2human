import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataclasses import replace
from fractions import Fraction as F

import carry as c
import rounds as r
from test_rounds import four, row


def example():
    return r.issue(four())[0][0]


class Checks(unittest.TestCase):
    def test_knot(self):
        x = example()
        y = replace(x, h=r.Forecast(100000, 400000, 400000, 100000))
        self.assertEqual(c.best([y]), (F(1, 3), 100000))
        self.assertEqual(
            c.best([replace(y, h=r.Forecast(100000, 100000, 400000, 100000))]), (0, 0)
        )

    def test_beyond(self):
        x = example()
        y = replace(x, h=r.Forecast(100000, 100000, 100000, 200000))
        self.assertEqual(c.best([y]), (1, 100000))

    def test_mirror(self):
        self.assertEqual(c.metric(10, -20), (10, 20, 0))
        self.assertEqual(c.metric(10, -19), (9, 20, 1))
        self.assertEqual(c.metric(10, 3), (13, -6, 0))
        self.assertEqual(c.metric(10, 0), (10, 0, 0))

    def test_role_coordinates(self):
        x = example()
        p, q, a, b = x.w
        y = r.issue([p, q, row(5, 2, a.start, (100000, 400000)), row(6, 1, b.start)])[
            0
        ][0]
        # x cannot get closer with either donor; y can.
        self.assertEqual(c.reference([x, y], False), (0, F(1, 4), 2, 2, 1))
        self.assertEqual(c.reference([x, y], True), (100000, F(1, 2), 0, 0, 0))

    def test_movable_difference_but_no_movable_scores(self):
        x = example()
        p, q, a, b = x.w
        u = r.issue([p, q, row(5, 1, a.start, (200000, 750000)), b])[0][0]
        v = r.issue([p, q, row(7, 1, a.start, (200000, 740000)), b])[0][0]
        self.assertEqual(c.reference([u, v], False), (400000, 0, 2, 0, 0))
