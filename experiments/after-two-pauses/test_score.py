"""Unit tests for experiments/after-two-pauses/score.py."""
import math
import pathlib
import sys
import unittest
from collections import Counter

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score  # noqa: E402


class TestAfterTwoPauses(unittest.TestCase):
    def test_consecutive_and_forward_runs(self):
        gaps = np.array([0.5, 0.5, 3.5, 0.4, 0.6, 0.5, 4.0, 0.5])
        np.testing.assert_array_equal(score.consecutive_runs(gaps), [1, 2, 0, 1, 2, 3, 0, 1])
        self.assertEqual(score.forward_usual_run(gaps, 3), 3)
        self.assertEqual(score.forward_usual_run(gaps, 6), 0)

    def test_classify_log_ratio(self):
        self.assertEqual(score.classify_log_ratio(math.log(1.12)), (True, False, False))
        self.assertEqual(score.classify_log_ratio(math.log(1.00)), (False, True, True))
        self.assertEqual(score.classify_log_ratio(math.log(0.97)), (False, False, True))
        self.assertEqual(score.classify_log_ratio(math.log(1.03)), (False, False, False))

    def test_match_by_duration(self):
        ann = [(4.0, 0.1), (5.0, 0.2), (10.0, 0.9)]
        abr = [(5.1, 0.5), (4.2, 0.4), (20.0, 0.8)]
        pairs = score.match_by_duration(ann, abr)
        self.assertEqual(pairs, [(0.1, 0.4), (0.2, 0.5)])

    def test_synthetic_announced_vs_abrupt(self):
        # 25 usual gaps of 1.0 s, final gap 1.15 s (announced), pause 5.0 s, then 22 usual gaps of 1.0 s
        t = [0.0]
        for _ in range(24):
            t.append(t[-1] + 1.0)
        t.append(t[-1] + 1.15)  # g[24] = 1.15 -> ratio 1.15 (announced)
        t.append(t[-1] + 5.0)   # pause g[25] = 5.0
        for _ in range(22):
            t.append(t[-1] + 1.0)
        z = [500.0] * len(t)
        z[26] = 505.0  # 5 m shift during 5 s pause -> 1 m/s
        counts = Counter()
        evs = score.extract_tag_events("sw16_001a", t, z, counts)
        self.assertEqual(len(evs), 1)
        ev = evs[0]
        self.assertTrue(ev["ann"])
        self.assertFalse(ev["even"])
        self.assertAlmostEqual(ev["pace_jump"], 0.0, places=9)
        self.assertAlmostEqual(ev["pause_vspeed"], math.log(1.0 + 1e-3), places=9)
        self.assertEqual(ev["resume_21"], 1.0)


if __name__ == "__main__":
    unittest.main()
