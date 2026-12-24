"""Synthetic tests for the prefix comparison. Requires no source data."""

from dataclasses import replace
from math import log2
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forecast as f


def call(i, role, start, gaps=(70000, 90000, 110000)):
    return f.Call(i, "sw106a001", role, start, gaps)


class TestForecast(unittest.TestCase):
    def setUp(self):
        self.p = call(1, 1, 1000000)
        self.q = call(2, 2, 3000000, (50000, 50000))
        self.a = call(3, 2, 5000000)
        self.b = call(4, 1, 6000000)
        self.seq = [self.p, self.q, self.a, self.b]

    def test_prefix_only(self):
        r = f.issue(self.a, self.seq, set())
        self.assertEqual(r.across, (2, 1, 2))
        self.assertEqual(r.within, (1, 2, 3))
        longer = replace(self.a, gaps=self.a.gaps + (50000,) * 5)
        changed = f.issue(longer, [self.p, self.q, longer], set())
        self.assertEqual((r.raw, r.across, r.within), (changed.raw, changed.across, changed.within))

    def test_missing_targets_still_contribute_prefix(self):
        rows, _ = f.select(self.seq[:3])
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0].target)

    def test_no_substitutions(self):
        t = self.a.marks[3]
        for offset, expected in [
            (100000, "early"),
            (100001, 5),
            (5000000, 5),
            (5000001, "missing or late"),
        ]:
            x = call(5, 2, t + offset)
            found = f.target(self.a, [x], set())
            self.assertEqual(getattr(found, "row", found), expected)
        self.assertEqual(f.target(self.a, [call(5, 1, t + 100000), self.b], set()), "early")
        self.assertEqual(f.target(self.a, [self.b, self.b], set()), "tied")
        self.assertEqual(f.target(self.a, [self.b], {4}), "disputed target")

    def test_active_and_ambiguous(self):
        self.assertEqual(
            f.issue(self.a, [self.p, self.q, self.q, self.a], set()), "ambiguous history"
        )
        self.assertEqual(
            f.issue(self.a, [self.p, self.q, call(5, 1, 4990000), self.a], set()), "B active"
        )
        self.assertEqual(f.issue(self.a, self.seq, {1}), "credit")
        self.assertEqual(
            f.issue(self.a, [self.p, self.q, call(5, 2, 4300000), self.a], set()), "echo"
        )

    def test_cross_tag_disputes(self):
        x = replace(self.p, row=9, rec="sw106b001", gaps=(72000, 88000, 110000))
        self.assertEqual(f.disputes([self.p, x]), {1, 9})
        self.assertFalse(f.disputes([self.p, replace(x, role=2)]))

    def test_release(self):
        edge = (f.FLAGS["106a"] - 35) * f.SEC - sum(self.a.gaps)
        a = replace(self.a, start=edge)
        self.assertEqual(f.issue(a, [a], set()), "release")
        self.assertEqual(f.issue(replace(a, start=edge - 1), [a], set()), "missing history")

    def test_training_exclusion(self):
        self.assertNotIn("114b", f.training(f.DEV, "133a"))
        self.assertNotIn("085a", f.training(f.DEV, "078a"))
        self.assertNotIn("106a", f.training(f.DEV, "106a"))
        self.assertEqual(f.training(f.DEV, "103a"), tuple(f.DEV))

    def test_smoothing(self):
        drop = f.table([(0, 1, 2), (0, 1, 3)])
        self.assertAlmostEqual(drop((0, 1, 2)), log2(2.5 / 1.5))
        self.assertEqual(drop((6, 7, 5)), 0)

    def test_equal_date_weight(self):
        a = dict(tag="106a", y=1, within=0, full=1)
        b = dict(tag="114b", y=0, within=0, full=1)
        self.assertEqual(f.compare([a] * 100 + [b])["gain"], 0)

    def test_planted_and_sham(self):
        def simulate(planted):
            rows = []
            for tag in f.DEV + f.LATER:
                for i in range(32):
                    a = replace(self.a, rec="sw" + tag + "001", row=i)
                    # A balanced pair would give exactly equal transition probabilities.
                    rare = i % 4 == 0
                    token = (0, 1, 2) if rare else (0, 1, 1)
                    outcome = int(rare) if planted else i // 4 % 2
                    rows.append(
                        f.Issue(a, (0.0,), (1, 1, 1), token, replace(self.b, role=2 - outcome))
                    )
            scores, _ = f.run(rows, f.DEV)
            return f.compare(scores)["gain"]

        self.assertGreater(simulate(True), 90)
        self.assertAlmostEqual(simulate(False), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
