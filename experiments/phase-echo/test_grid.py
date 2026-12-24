import unittest
from dataclasses import dataclass
from decimal import Decimal as D

import grid as r


@dataclass(frozen=True)
class Row:
    row: int
    t: tuple


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    role: int
    t: tuple


class Checks(unittest.TestCase):
    def test_off_grid(self):
        self.assertTrue(r.same_bin(400, -49))
        self.assertFalse(r.same_bin(400, 50))
        self.assertFalse(r.same_bin(401, 0))

    def test_order_options(self):
        self.assertEqual(r.orders(100), "+")
        self.assertEqual(r.orders(-100), "-")
        self.assertEqual(r.orders(D("99.99")), "-0+")

    def test_translate(self):
        original = [
            Row(3758, (800, 900, 1000)),
            Row(3759, (900, 1000)),
            Row(10, (1301, 1500)),
        ]
        self.assertEqual(
            [v.t for v in r.translate(original, -20, 20)],
            [(780, 880, 980), (920, 1020), (1301, 1500)],
        )
        with self.assertRaises(ValueError):
            r.translate(original, 60, 0)
        with self.assertRaises(ValueError):
            r.translate(original + original, 0, 0)

    def test_same_rec_only_no_tied_origins_or_copies(self):
        def mark(i, start, role, gap=50000, rec="sw091b001"):
            return Call(rec, i, role, (start, start + gap))

        a = mark(1, 0, 1)
        b = mark(2, 50000, 2, 62000)
        self.assertEqual(list(r.contacts([a, b])), [(1, 2, 1, 0)])
        for cases in (
            [a, b, mark(3, 0, 1)],
            [a, mark(2, 50000, 2)],
            [a, mark(2, 50000, 1, 62000)],
            [a, mark(2, 50000, 2, 62000, "sw091b002")],
        ):
            self.assertFalse(list(r.contacts(cases)))
