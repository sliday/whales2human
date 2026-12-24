import runpy
import unittest
from decimal import Decimal
from pathlib import Path

z = runpy.run_path(str(Path(__file__).with_name("position.py")))


class Positions(unittest.TestCase):
    def test_shift(self):
        a = (0, 20000, 50000, 100000)
        self.assertEqual(
            z["check_offset"](a, (25000, 40000, 70000, 120000), 1, 2000),
            (20000, 5000, 0),
        )
        self.assertIsNone(z["check_offset"](a, (25000, 40000, 70000, 120000), 2, 2000))
        self.assertIsNone(z["check_offset"](a, (25000, 40000, 70000, 120000), 0, 2000))

    def test_position(self):
        a = {"IPI1": "3", "IPI2": "2", "IPI3": "3.1", "IPI4": "0", "nClicks": "4"}
        b = {"IPI1": "3.3", "IPI2": "3", "IPI3": "3.1", "IPI4": "2.1", "nClicks": "4"}
        self.assertEqual(z["change"](a, b, 2), (1, 2, Decimal("0.15"), Decimal("0.3")))

    def test_unavailable_contact(self):
        a = {"nClicks": "2", "IPI1": "3", "IPI2": "2"}
        for contact in ({}, {"IPI2": "0"}):
            b = {"nClicks": "2", "IPI1": "4", **contact}
            for left, right in ((a, b), (b, a)):
                with self.subTest(left=left, right=right):
                    self.assertEqual(z["change"](left, right, 2), (None, 1, 1, 1))

    def test_no_valid_other_positions(self):
        a = {"nClicks": "3", "IPI1": "0", "IPI2": "2", "IPI3": "3"}
        b = {"nClicks": "3", "IPI1": "3", "IPI2": "4"}
        self.assertEqual(z["change"](a, b, 2), (2, 0, None, None))


if __name__ == "__main__":
    unittest.main()
