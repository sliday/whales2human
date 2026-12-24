"""Synthetic checks of skip boundaries, availability and the continuous gate."""
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as m


class TestClock(unittest.TestCase):
    def test_seams(self):
        for tag in ("078c", "091a"):
            clock = m.clocks(11230, 11230)[tag]
            pre = clock.sensor(clock.seam-m.TICK)
            post = clock.sensor(clock.seam)
            self.assertEqual(post-pre, 11330000000)
            self.assertFalse(clock.gap(post, post+1))
            self.assertFalse(clock.gap(pre-1, pre))
            self.assertTrue(clock.gap(pre, post))
            self.assertEqual(clock.local(post), clock.seam)
            self.assertEqual(clock.clicks(clock.seam), post if tag == "078c" else pre+m.TICK)

    @patch.object(m, "PAIRS", [("078a", "078c", 0)])
    def test_prefix(self):
        # Decision at 16920 s on 078a, after the break on 078c.
        s = 16920
        j = s*10
        end = j+1901
        ns = m.NS
        marks = (s-25)*ns + np.arange(60)*400_000_000
        a = m.old.Tag(np.full(end, 50.), np.zeros(end), marks, np.arange(60), None)
        b = m.old.Tag(np.ones(end), np.zeros(end), np.array([], dtype=int), None, None)
        tags = {"078a": b, "078c": a}
        axis = m.clocks(11230, 11230)

        def sample():
            row, = m.grid(tags, axis, Counter())
            return row

        before = sample()
        a.pitch[(s-5-11)*10:] = -45
        a.t = a.t[axis["078c"].clicks(a.t) <= s*ns]
        b.t = np.array([s*ns+1])
        b.p[j+1:] = 35
        after = sample()
        self.assertEqual(before.crossing, 0)
        self.assertEqual(after.crossing, j+1)
        self.assertEqual(before, m.replace(after, crossing=0))
        b.pitch[j-150:j-140] = -20
        # The endpoints alone still pass. Test the intervening dip on an intact pair.
        self.assertEqual(sample(), after)
        clean = {"119a": b, "119b": a}
        row = m.replace(after, a="119b", b="119a")
        mask = {k: (0, end*m.TICK) for k in clean}
        intact = {k: m.Clock(k, 0, 0) for k in clean}
        self.assertEqual(m.stages([row], clean, intact, mask), ([row], [], []))


if __name__ == "__main__":
    unittest.main()
