import runpy
import unittest
from pathlib import Path

c = runpy.run_path(str(Path(__file__).with_name("recount.py")))


class Recount(unittest.TestCase):
    def test_clock(self):
        pts = [((100000,), 25000, 5), ((100000,), 40000, 9), ((100000,), 50000, 3)]
        self.assertEqual(c["estimate"](pts, (100000,), 25000), 45000)

    def test_direction(self):
        a = (1, 1, (1, 100001, 230001))
        b = (2, 2, (50001, 150001, 258900))
        self.assertEqual(
            list(c["interruptions"]([a, b])), [(1, 2, 2, 230001), (2, 1, 3, 258900)]
        )
        self.assertEqual(
            list(c["interruptions"]([a, (2, 2, (50001, 150001, 230001))])), []
        )
        self.assertEqual(list(c["interruptions"]([a, b, (3, 3, (230001,))])), [])

    def test_unsupported_age_zero(self):
        a = (2, 1, (0, 100000, 250000))
        banks = {1: [((100000,), 650000, 4)]}
        for times in [(50000, 200000, 850000), (50000, 200000)]:
            with self.subTest(times=times):
                groups = {"main": {"sw091b_a": [a, (3, 2, times)]}}
                self.assertEqual(
                    c["scores"](groups, "main", banks),
                    ({("sw091b_a", 2, 3, 2, 250000)}, {}, 1, 0),
                )

    def test_duplicate_row_id(self):
        a = (2, 1, (0, 100000, 250000))
        with self.assertRaises(ValueError):
            c["scores"]({"main": {"sw091b_a": [a, a]}}, "main", {})

    def test_time(self):
        self.assertEqual(c["span"]((1, 2, 4, 5), (100, 101, 200, 104), 3), 0)
        self.assertEqual(c["span"]((1, 2, 4, 5), (100, 101, 200, 104), 2), 97)


if __name__ == "__main__":
    unittest.main()
