import runpy
import unittest
from pathlib import Path

c = runpy.run_path(str(Path(__file__).with_name("check.py")))


class Independent(unittest.TestCase):
    def test_steps(self):
        dp = c["dp"]
        self.assertEqual(dp([(2, 5, 10, 10), (4, 1, 3, 1)]), 1)
        # The shared corrected value 4 lies in (2,7.5); reversing both targets conflicts.
        self.assertEqual(dp([(2, 5, 10, 5), (2, 1, 3, 3)]), 2)
        self.assertEqual(dp([(2, 5, 10, 10), (2, 1, 3, 1)]), 1)
        self.assertEqual(dp([(2, 5, 10, 10), (2, 9, 13, 9)]), 2)
        self.assertEqual(dp([(2, 8, 8, 8)]), 0)

    def test_query_views(self):
        # Reverse directions share one link even if both medians are exactly 2 ms.
        # Low example values never exclude a query. Count a one-way link once.
        from types import SimpleNamespace

        def case(x, y):
            return SimpleNamespace(ids=(1, 2, x, y))

        rows = [case(3, 4), case(4, 3), case(5, 6), case(6, 5), case(8, 7)]
        p = dict(
            enumerate([10, 20, 2000000, 2000000, 1999999, 2000000, 1500000, 3100000], 1)
        )
        focal = {3: "1.0", 4: "0.0", 5: "0.0", 6: "1.0", 7: "", 8: "0.0"}
        kept, counts, sides = c["query_views"](rows, p, focal)
        self.assertEqual(kept, rows[:2])
        self.assertEqual(counts, [(1, 3), (0, 2), (1, 1)])  # other, wearer, unknown
        self.assertEqual(sides, {("other", "wearer"): 1, ("unknown", "other"): 1})

    def test_labels(self):
        self.assertEqual(c["choose"](110000, 230000, 130000), ("A", "A"))
        self.assertEqual(c["choose"](110000, 230000, 170000), ("=", "-"))
        self.assertEqual(c["choose"](110000, 230000, 170001), ("B", "-"))


if __name__ == "__main__":
    unittest.main()
