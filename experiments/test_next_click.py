"""python3 -m unittest experiments/test_next_click.py"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import next_click as n


def train(rng, count, gap):
    """A wandering click train with 10 ms steps, like the real ones."""
    g = np.empty(count)
    g[0] = gap
    for i in range(1, count):
        g[i] = g[i - 1] + .02 * (gap - g[i - 1]) + rng.normal(0, .01)
    return np.cumsum(g)


class Check(unittest.TestCase):
    def test_timing_finds_a_planted_answer_only_on_the_right_clock(self):
        rng = np.random.default_rng(0)
        a, b = train(rng, 12000, .50), train(rng, 12000, .53)
        sent, lags = n.partner(a), np.arange(-1, 3.1, .5)
        null = np.array([n.timing(n.listener(b), sent, s, lags) for s in range(120, 720, 20)])
        planted = n.listener(n.plant(b, sent, 0, .008, 1., rng))
        self.assertGreater(n.timing(planted, sent, 0, lags), null.max() + 3 * null.std())
        self.assertLess(n.timing(planted, sent, 300, lags), null.max() + 3 * null.std())

    def test_timing_uses_only_partner_clicks_already_heard(self):
        rng = np.random.default_rng(1)
        a, b = train(rng, 3000, .5), train(rng, 3000, .52)
        cut = b[1500]
        late = np.r_[a[a <= cut], a[a > cut] + .2]
        t, change = n.listener(b)
        early = t <= cut
        heard = t[early], change[early]
        self.assertEqual(n.timing(heard, n.partner(a), 0, [0.]), n.timing(heard, n.partner(late), 0, [0.]))

    def test_pauses_and_joins(self):
        a = np.r_[np.arange(0, 20, .5), np.arange(30, 50, .5)]
        b = np.r_[np.arange(0, 25, .5), np.arange(35, 60, .5)]
        self.assertEqual(n.pauses(a).tolist(), [19.5])
        self.assertEqual(n.pauses(b).tolist(), [24.5])
        many = np.arange(5) * 0. + 19.5
        self.assertEqual(n.joins(b, n.pauses(b), many, 0), 1)
        self.assertEqual(n.joins(b, n.pauses(b), many, 0, 0, 4), 0)

    def test_shared_runs_are_found_and_left_out(self):
        rng = np.random.default_rng(3)
        a, b = train(rng, 4000, .5), train(rng, 4000, .52)
        part = a[(a > 600) & (a < 700)]
        b = np.sort(np.r_[b[(b < 595) | (b > 705)], part + .3])
        hit = a[n.shared(a, b)]
        self.assertGreater(np.mean((hit >= 600) & (hit <= 700)), .9)
        self.assertGreater(len(hit), .95 * len(part))
        self.assertLess(n.shared(a, b + 200).sum(), 20)
        clicks = {"sw00_001a": a, "sw00_001b": b}
        pairs, ear = n.setup({("sw00_001a", "sw00_001b"): 0.}, clicks, True)
        for tag in clicks:
            t = ear[tag][0][0]
            self.assertFalse(((t > 600) & (t < 700)).any())
        lags, sent = [0.], ear["sw00_001a"][3]
        null = np.array([n.timing(ear["sw00_001b"][0], sent, s, lags, True) for s in range(120, 720, 10)])
        self.assertGreater(n.timing(n.listener(b), n.partner(a), 0, lags, True), null.max())
        self.assertLess(n.timing(ear["sw00_001b"][0], sent, 0, lags, True), null.max() + null.std())

    def test_follow_sign_and_direction(self):
        rng = np.random.default_rng(2)
        a = rng.normal(0, .05, 2000)
        b = np.r_[np.zeros(2), a[:-2]] + rng.normal(0, .02, 2000)
        self.assertGreater(n.follow(b, a, 0), .8)
        self.assertLess(abs(n.follow(a, b, 0)), .1)

    def test_keeps_only_measured_clocks(self):
        tags = {k for p in n.EXACT for k in p}
        pairs, clicks = n.known({k: np.arange(0, 30000., 100) for k in tags})
        self.assertEqual(len(pairs), len(n.EXACT) - 2)
        self.assertLessEqual(clicks["sw15_078c"].max(), n.SKIP)
        self.assertGreater(clicks["sw15_078c2"].min(), n.SKIP)
        self.assertEqual({p for p in pairs if "sw15_078d" in p}, {("sw15_078c2", "sw15_078d")})


if __name__ == "__main__":
    unittest.main()
