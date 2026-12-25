"""Unit tests for experiments/buzz-or-pause-after/score.py."""
import math
import pathlib
import sys
import unittest
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


def make_series(gaps: list[float], z0: float = 500.0) -> tuple[list[float], list[float]]:
    t = [0.0]
    for g in gaps:
        t.append(t[-1] + g)
    return t, [z0] * len(t)


class TestBuzzOrPauseAfter(unittest.TestCase):
    def test_buzz_termination(self):
        gaps = [1.0] * 24 + [1.2, 5.0] + [1.0] * 7 + [0.05, 0.05, 1.0]
        t, z = make_series(gaps)
        ev = score.extract_tag("sw99a", t, z, Counter())
        self.assertEqual(len(ev), 1)
        self.assertTrue(ev[0]["ann"])
        self.assertEqual(ev[0]["end_kind"], "buzz")
        self.assertEqual(ev[0]["next_is_buzz"], 1.0)
        self.assertEqual(ev[0]["nr"], 7)
        self.assertIsNone(ev[0]["next_pause_dur"])
        self.assertIsNone(ev[0]["pause_chain_ann"])

    def test_pause_termination_and_chain(self):
        # Next series has 24 usual clicks + late gap 1.25s, then pause 8.0s
        gaps = [1.0] * 24 + [1.2, 5.0] + [1.0] * 24 + [1.25, 8.0, 1.0]
        t, z = make_series(gaps)
        ev = score.extract_tag("sw99b", t, z, Counter())
        self.assertEqual(len(ev), 2)
        first = ev[0]
        self.assertEqual(first["end_kind"], "pause")
        self.assertEqual(first["next_is_buzz"], 0.0)
        self.assertAlmostEqual(first["next_pause_dur"], math.log(8.0))
        self.assertEqual(first["pause_chain_ann"], 1.0)

    def test_record_end_termination(self):
        gaps = [1.0] * 24 + [1.0, 5.0] + [1.0] * 5
        t, z = make_series(gaps)
        ev = score.extract_tag("sw99c", t, z, Counter())
        self.assertEqual(len(ev), 1)
        self.assertTrue(ev[0]["abr"])
        self.assertEqual(ev[0]["end_kind"], "record_end")
        self.assertIsNone(ev[0]["next_is_buzz"])

    def test_ols_slope_exact(self):
        xs = [0.0, 1.0, 2.0, 3.0, 4.0]
        ys = [2.0 + 0.35 * x for x in xs]
        self.assertAlmostEqual(score.ols_slope(xs, ys), 0.35, places=12)
        self.assertIsNone(score.ols_slope([1.0, 1.0], [2.0, 3.0]))


if __name__ == "__main__":
    unittest.main()