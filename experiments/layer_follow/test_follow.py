import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import follow as f


def track(z, m=None, offset=0):
    return f.Track(
        np.arange(len(z)) * 600 + offset,
        np.arange(len(z)),
        np.array(z, float),
        np.array(m if m is not None else [1] * len(z), float),
    )


class Test(unittest.TestCase):
    def test_excursion(self):
        a = track([50, 100, 300, 400, 160, 90], [0, 0, 1, 0, 1, 0])
        self.assertEqual(f.finish(a, 1), f.Dive(1, 5, 350, 280))
        self.assertEqual(f.finish(a.prefix(4), 1), "censored")
        a.m[3] = np.nan
        self.assertEqual(f.finish(a, 1), "gap")

    def test_guard_and_cutoff(self):
        a = track([5, 300, 300, 5, 500, 500, 5, 50, 50])
        b = track([5, 300, 300, 5, 5, 5, 5, 100, 300, 30])
        got = f.issue(b, a, 7)
        self.assertTrue(got.trigger)
        self.assertEqual(got, f.issue(b.prefix(7), a.prefix(6), 7))
        self.assertEqual(f.issue(b, a._replace(t=a.t + 1), 7), "source-history")
        a.m[3] = np.nan
        self.assertEqual(f.issue(b, a, 7), "history-gap")

    def test_new_side(self):
        self.assertFalse(f.changed(200, 600, 900))
        self.assertFalse(f.changed(200, 600, 401))
        self.assertTrue(f.changed(900, 600, 800))

    def test_future_is_strict(self):
        a = track([10, 300, 300, 10, 900, 900, 10])
        self.assertEqual(f.future(a, f.complete(a), 600), 900)
        self.assertEqual(f.future(a, f.complete(a), 599), 300)
        self.assertIsNone(f.future(a, f.complete(a), 2400))

    def test_nested_error(self):
        rows = [
            f.Row("241", tag, i, i, 0, 300, 700, 300, 600, y, None, True, True)
            for i, (tag, y) in enumerate([("a", 300), ("a", 500), ("b", 900)])
        ]
        np.testing.assert_allclose(f.mean_errors(rows), [350, 275, 350, 250])

    def test_censored_issue_recorded(self):
        a = track([5, 300, 300, 5, 500, 500, 5, 50, 50])
        b = track([5, 300, 300, 5, 5, 5, 5, 100, 300])
        rows, c = f.collect("241", "241b", b, a)
        self.assertEqual(len(rows), 1)
        self.assertEqual(sum(c.values()), 2)
        self.assertTrue(rows[0].triggered and rows[0].first)
        self.assertEqual(rows[0].y, "censored")


if __name__ == "__main__":
    unittest.main()
