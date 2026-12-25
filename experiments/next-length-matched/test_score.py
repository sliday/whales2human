"""Unit tests for experiments/next-length-matched/score.py."""
import math
import pathlib
import sys
import unittest
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score  # noqa: E402


class TestNextLengthMatched(unittest.TestCase):
    def test_match_1d_greedy(self):
        ann = [(50.0, 1.0), (100.0, 2.0), (300.0, 3.0)]
        abr = [(105.0, 0.5), (52.0, 0.2), (500.0, 0.9)]
        self.assertEqual(score.match_1d(ann, abr), [(1.0, 0.2), (2.0, 0.5)])

    def test_match_2d_requires_both(self):
        ann = [(100.0, 5.0, 1.0), (100.0, 12.0, 2.0)]
        abr = [(105.0, 5.2, 0.4), (102.0, 50.0, 0.9)]
        self.assertEqual(score.match_2d(ann, abr), [(1.0, 0.4)])

    def test_clean_pace_shift_decomposition(self):
        # Build synthetic announced pause where early=1.0, pre=0.8 (fast denom!), post=1.0
        gaps = [1.0] * 10 + [0.8] * 5 + [0.92] + [5.0] + [1.0] * 5
        # Verify g[15] = 0.92 / 0.8 = 1.15 (announced), pause at e=16 (Wait: e=16 needs run[15]>=21 -> prepend 6)
        gaps = [1.0] * 16 + [0.8] * 5 + [0.92] + [5.0] + [1.0] * 5
        t = [0.0]
        for gv in gaps:
            t.append(t[-1] + gv)
        z = [500.0] * len(t)
        evs = score.extract_tag("sw16_001a", t, z, Counter())
        self.assertEqual(len(evs), 1)
        ev = evs[0]
        self.assertTrue(ev["ann"])
        self.assertAlmostEqual(ev["clean_shift"], 0.0, places=9)
        self.assertAlmostEqual(ev["denom_bias"], math.log(0.8), places=9)
        self.assertAlmostEqual(ev["orig_shift"], math.log(1.0 / 0.8), places=9)


if __name__ == "__main__":
    unittest.main()
