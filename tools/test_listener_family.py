"""Synthetic checks of the encounter-family rehearsal."""
import hashlib
import itertools
import json
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_family as lf


class Family(unittest.TestCase):
    def setUp(self):
        self.plan = [dict(id=i, batch="mock-"+i, n=12, plan="P1", code="X1") for i in "ABC"]
        self.rows = [dict(id="A", batch="mock-A", status="scored", covered=12, wins=10),
                     dict(id="B", batch="mock-B", status="scored", covered=12, wins=5),
                     dict(id="C", batch="mock-C", status="no_score", reason="mock sensor failure")]

    def test_denominator(self):
        rows = list(lf.decide(self.plan, self.rows))
        self.assertEqual(rows[0]["adjusted"], "237/4096")
        self.assertEqual(rows[0]["verdict"], "does_not_pass")
        self.assertEqual(rows[2]["verdict"], "no_score")
        fewer = list(lf.decide(self.plan[:2], self.rows[:2]))
        self.assertEqual(fewer[0]["verdict"], "passes")

    def test_missing_extra_and_duplicate(self):
        for rows in (self.rows[:2], self.rows + [dict(id="D")], self.rows + self.rows[:1]):
            with self.assertRaises(ValueError):
                list(lf.decide(self.plan, rows))

    def test_repeated_batch(self):
        self.plan[1]["batch"] = self.plan[0]["batch"]
        with self.assertRaises(ValueError):
            list(lf.decide(self.plan, self.rows))

    def test_coverage_boundary_and_ties(self):
        self.plan[0]["n"] = 10
        self.rows[0].update(covered=8, wins=8)
        row = list(lf.decide(self.plan, self.rows))[0]
        self.assertEqual(row["raw"], "7/128")
        self.rows[0].update(covered=7, wins=7)
        row = list(lf.decide(self.plan, self.rows))[0]
        self.assertEqual((row["verdict"], row["raw"]), ("insufficient_coverage", "1"))

    def test_invalid_counts(self):
        for wins in (-1, 13, True, 2.5):
            self.rows[0]["wins"] = wins
            with self.assertRaises(ValueError):
                list(lf.decide(self.plan, self.rows))

    def test_hold(self):
        for state in lf.UNSCORED:
            self.rows[2]["status"] = state
            row = list(lf.decide(self.plan, self.rows))[2]
            self.assertEqual((row["verdict"], row["raw"]), (state, "1"))
        self.rows[2]["reason"] = ""
        with self.assertRaises(ValueError):
            list(lf.decide(self.plan, self.rows))

    def test_file_lock(self):
        data = json.dumps(self.plan).encode()
        digest = hashlib.sha256(data).hexdigest()
        scores = json.dumps(dict(family_sha256=digest, rows=self.rows)).encode()
        self.assertEqual(len(lf.run(data, digest, scores)), 3)
        with self.assertRaises(ValueError):
            lf.run(data + b" ", digest, scores)
        with self.assertRaises(ValueError):
            lf.run(data, digest, scores.replace(b'"wins": 10', b'"wins": 9, "wins": 10'))

    def test_reject_stale_scores(self):
        data = json.dumps(self.plan).encode()
        digest = hashlib.sha256(data).hexdigest()
        with self.assertRaises(ValueError):
            lf.run(data, digest, json.dumps(dict(family_sha256="old", rows=self.rows)).encode())
        self.rows[0]["batch"] = "mock-Z"
        with self.assertRaises(ValueError):
            list(lf.decide(self.plan, self.rows))

    def test_malformed_state(self):
        self.rows[2]["status"] = []
        with self.assertRaises(ValueError):
            list(lf.decide(self.plan, self.rows))

    def test_holm_monotone(self):
        raw = dict(a=F(1,100), b=F(1,100), c=F(2,100), d=F(9,10))
        self.assertEqual(lf.holm(raw), dict(a=F(1,25), b=F(1,25), c=F(1,25), d=F(9,10)))

    def test_power_search(self):
        for m, n, k in [(1,37,24), (3,55,36), (100,102,68)]:
            self.assertEqual(lf.first_design(m), (n,k))
            self.assertLess(lf.scenario(n+1, m, F(1), F(7,10))[0], F(4,5))

    def test_enumerate_small_groups(self):
        # Three equally likely possibilities per group: absent, loss, win.
        # Seven of seven wins clear .05/3. Coverage needs six groups.
        outcomes = list(itertools.product("ALW", repeat=7))
        good = sum(x.count("W") == 7 for x in outcomes)
        missed = sum(x.count("A") >= 2 for x in outcomes)
        self.assertEqual(lf.scenario(7, 3, F(2,3), F(1,2)),
                         (F(good, len(outcomes)), F(missed, len(outcomes))))


if __name__ == "__main__":
    unittest.main()
