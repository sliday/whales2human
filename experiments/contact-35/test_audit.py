import unittest
from decimal import Decimal as D

import audit as a


class Contact(unittest.TestCase):
    def test_code_is_not_an_observation(self):
        for x in [None, "", "NaN", "Inf", "65535", "65535.0", 0, -1]:
            self.assertIsNone(a.pulse(x))
        self.assertEqual(a.pulse("65535", True), 65535)
        self.assertEqual(a.pulse("3.401"), D("3.401"))

    def test_no_compaction(self):
        self.assertEqual(
            a.pulses({"IPI1": "65535", "IPI2": "2", "nClicks": 2}), (None, 2)
        )

    def test_precision(self):
        row = {"nClicks": 3, "TsTo": "1.2", "ICI1": "0.1234565", "ICI2": "0.2345676"}
        self.assertEqual(a.times(row)[-1], D("1558024.1"))
        self.assertEqual(a.times(row, True)[-1], 1558024)

    def test_off_grid(self):
        self.assertTrue(a.same_bin(400, -49))
        self.assertFalse(a.same_bin(400, 50))
        self.assertFalse(a.same_bin(401, 0))

    def test_order_options(self):
        self.assertEqual(a.orders(100), "+")
        self.assertEqual(a.orders(-100), "-")
        self.assertEqual(a.orders(D("99.99")), "-0+")

    def test_mask(self):
        x = (0, 20, 40, 60, 80)
        y = (4, 24, 70, 64, 84)
        self.assertEqual(a.align(x, y, 3, False), [(0, 4)])
        self.assertNotEqual(a.align(x, y, 0, False)[0][0], 0)
        self.assertEqual(a.align(x, y[:-1], 3, False), [])
        self.assertIn((0, 4), a.align(x, (4, 24, 64, 84), 3, True))
        self.assertIn((0, 4), a.align(x, (4, 24, 44, 54, 64, 84), 3, True))
        self.assertEqual(a.align(x, (4, 24, 44), 3, True), [])

    def test_minimum_three_retained(self):
        self.assertEqual(a.align((1, 2, 3), (11, 12, 13), 2, False), [])
