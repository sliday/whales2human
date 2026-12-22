import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import stillness as q


def tag(calls, rate):
    """A level tag at 20 m whose heading turns at the given rate, in degrees per second at 10 Hz."""
    x = np.zeros((len(rate), 7))
    x[:, 0], x[:, 3] = 20, np.radians(np.cumsum(rate) / 10)
    return q.Tag("d", [(s, s + 1, v, 5, row, "r") for row, (s, v) in enumerate(calls)], x, dict.fromkeys(range(99), 3.))


class Stillness(unittest.TestCase):
    def test_a_pause_after_the_call_scores_below_half(self):
        rate = np.full(4000, 9.)
        rate[2021:2041] = 0                                      # still from 2 to 4 s after the call at 200 s
        sets, tally = q.select({"t": tag([(200, "other")], rate)}, {}, "fresh")
        self.assertEqual(tally["kept"], 1)
        np.testing.assert_allclose(sets[0]["after"][0], np.log([1, .1, 1, 1]), atol=1e-6)
        self.assertEqual(q.share(sets[0]["after"][0], sets[0]["after"][1:])[1], 0)

    def test_moments_need_equal_prior_rotation_and_no_wearer_coda(self):
        rate = np.full(4000, 9.)
        rate[2060:] = 30                                         # restless from 206 s on
        t = tag([(200, "other"), (180, "wearer")], rate)
        kept = np.array(t.matched(200, np.arange(150, 250), .3)) / 10
        self.assertTrue(len(kept) and (kept < 206.5).all())
        self.assertFalse(((kept >= 176) & (kept < 180)).any())

    def test_dates_flip_together(self):
        u, dates = np.r_[np.zeros(50), np.ones(2)], np.r_[["a"] * 50, ["b"] * 2]
        self.assertGreater(q.p_lower(u, dates), .2)              # one date is one observation
        self.assertLess(q.p_lower(np.zeros(52), np.arange(52)), .001)


if __name__ == "__main__":
    unittest.main()
