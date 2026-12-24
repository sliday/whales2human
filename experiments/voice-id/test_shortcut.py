import runpy
import unittest
from pathlib import Path

s = runpy.run_path(str(Path(__file__).with_name("shortcut.py")))


class DifferentClip(unittest.TestCase):
    def test_anchors_same(self):
        for bit in (False, True):
            self.assertEqual(s["binary"](bit, bit, False), "=")
            self.assertEqual(s["binary"](False, True, bit), "B" if bit else "A")

    def test_exclusions(self):
        query = ("sw140a", 2, "0", 1)
        pool = [
            query,
            ("sw140a", 2, "1", 4),
            ("sw140b", 3, "0", 1),
            ("sw140a", 3, "0", 2),
            ("sw140a", 7, "0", 4),
        ]
        self.assertIsNone(s["replace"](1, 4, "A", query, pool))
        self.assertEqual(
            s["replace"](1, 4, "A", query, pool + [("sw140a", 3, "1", 1)]), (0.25, 1)
        )


if __name__ == "__main__":
    unittest.main()
