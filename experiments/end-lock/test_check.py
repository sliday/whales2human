import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataclasses import replace
from fractions import Fraction as F

import check
import rounds as r
from test_carry import example


class TestCheck(unittest.TestCase):
    def test_sweep(self):
        c = example()
        x = replace(c, h=r.Forecast(100000, 400000, 400000, 100000))
        self.assertEqual(check.sweep([x]), (F(1, 3), 100000))

    def test_negative_and_zero(self):
        c = example()
        x = replace(c, h=r.Forecast(100000, 200000, 200000, 400000))
        self.assertEqual(check.sweep([x]), (F(1, 2), 100000))
        self.assertEqual(
            check.sweep([replace(c, h=r.Forecast(5, 5, 100000, 100000))]), (0, 0)
        )

    def test_distinct(self):
        with self.assertRaises(ValueError):
            check.require_unique([("a", 1), ("a", 1)])

    def test_disallow_partial(self):
        self.assertFalse(check.valid((0, 30000, 70000), False))
        self.assertTrue(check.valid((0, 30000, 70000), True))

    def test_shift_and_mirror(self):
        c = example()
        d = replace(
            c,
            h=r.Forecast(400000, 300000, 200000, 100000),
            w=tuple(replace(m, row=m.row + 4) for m in c.w),
        )
        self.assertEqual(check.recount([c, d]), (1, 2))
