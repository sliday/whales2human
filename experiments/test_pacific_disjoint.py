"""Synthetic checks of the two field exclusions and the shared row limit."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pacific_disjoint import bounds, compare, effort


class TestPacific(unittest.TestCase):
    def test_efforts(self):
        self.assertEqual(effort("GAL", "2013-05-22"), "Galapagos")
        self.assertEqual(effort("GAL", "2014-05-22"), "other")
        for year in ("2007", "2008"):
            self.assertEqual(effort("JPN_Og", year + "-10-11"), "Ogasawara")
            self.assertEqual(effort("JPN_Ku", year + "-10-11"), "other")

    def test_peer_can_trigger_later_but_cannot_be_used_twice(self):
        prefix = [.05] * 7
        group = {1: (prefix + [.1], .05),
                 2: (prefix + [.05, .1, .05, .05], .05),
                 3: (prefix + [.05] * 6, .05)}
        _, edges = compare(group, 3)
        self.assertEqual(edges, {(1, 2): 1, (1, 3): 1, (2, 3): 1})
        self.assertEqual(bounds(edges), (1, 1, 1))

    def test_size_takes_priority_over_hits(self):
        self.assertEqual(bounds({(1, 2): 1, (1, 3): -1, (2, 4): 0}), (2, -1, -1))
        self.assertEqual(bounds({(1, 2): 1, (1, 3): -1}), (1, -1, 1))


if __name__ == "__main__":
    unittest.main()
