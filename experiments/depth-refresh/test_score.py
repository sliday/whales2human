"""Regression and availability checks, run with python3 -I."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path
from statistics import mean

score = run_path(str(Path(__file__).with_name("score.py")))


def evaluate(rows):
    with redirect_stdout(StringIO()):
        return score["score"](rows, 120)


class RefreshTest(unittest.TestCase):
    def setUp(self):
        self.rows = score["load"]()
        self.cases = evaluate(self.rows)

    def test_published_sample(self):
        self.assertEqual(len(self.cases), 257)
        days = score["groups"](self.cases, "day")
        self.assertEqual(len(days), 13)
        for rival, wins, gain in [("M", 125, 0.0075227558), ("H", 149, 0.0169259274)]:
            self.assertEqual(score["wins"](self.cases, rival), (wins, 0, 257 - wins))
            daily = [score["savings"](d, rival) for d in days.values()]
            self.assertAlmostEqual(mean(daily), gain, places=9)

    def test_future_blind_given_export(self):
        changed = [dict(row, next_rate="99") for row in reversed(self.rows)]
        self.assertEqual(
            [(r["line"], r["p"]) for r in evaluate(changed)],
            [(r["line"], r["p"]) for r in self.cases],
        )
        for case in self.cases:
            old, now = (self.rows[case[k] - 2] for k in ("old", "line"))
            earlier = {k: old[k] for k in ("neighbours_depth_m", "neighbours_rate")}
            present = {
                k: now[k] for k in (*earlier, "last_rate", "rate_before", "depth_m")
            }
            self.assertEqual(score["predict"](present, earlier, 120), case["p"])

    def test_missing_and_wrong_keys(self):
        old, now = (self.rows[self.cases[0][k] - 2] for k in ("old", "line"))
        self.assertEqual(len(evaluate([dict(old, next_rate=""), now])), 1)
        for key in ("recording", "whale", "neighbours_rate", "neighbours_depth_m"):
            self.assertFalse(evaluate([dict(old, **{key: ""}), now]))
        self.assertFalse(evaluate([old, dict(now, next_rate="")]))
        self.assertFalse(
            evaluate([old, dict(now, second=str(int(old["second"]) + 60))])
        )
        with self.assertRaises(ValueError):
            evaluate([old, now, now])


if __name__ == "__main__":
    unittest.main()
