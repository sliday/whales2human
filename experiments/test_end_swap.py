"""Synthetic tests for the fixed-start exchange of call durations."""
import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from pathlib import Path
from runpy import run_path

model = run_path(str(Path(__file__).with_name("end_swap.py")))
NS = model["NS"]
MS = NS // 1000


def call(row, start, duration, role):
    return model["Call"]("2015-03-02", "sw061b", "sw061b00", "1",
                         row, start, duration, (duration,), role)


def gap(i=0, duration=1000, lag=2500):
    t = (1 + 40*i)*NS
    before = call(3*i+2, t-NS, 200*MS, 1)
    cue = call(3*i+3, t, duration*MS, 2)
    target = call(3*i+4, t+lag*MS, 300*MS, 1)
    return model["Gap"](before, cue, target, True, 2*NS)


def select(*marks):
    with redirect_stdout(StringIO()):
        return model["gaps"](marks)


class SelectionTests(unittest.TestCase):
    def test_score_boundaries_and_overlap(self):
        trial = gap()
        for delay, expected in [(-1, 0), (0, 0), (250*MS-1, 0), (250*MS, -1),
                                (2*NS-1, -1), (2*NS, 1), (4*NS-1, 1), (4*NS, 0)]:
            target = trial.target._replace(start=trial.cue.start+NS+delay)
            self.assertEqual(trial._replace(target=target).score(NS), expected)

    def test_last_cue_can_overlap_return_but_not_its_next_role_start(self):
        a, c, b = gap(lag=800)[:3]
        earlier = call(9, NS//2, 100*MS, 3)
        following = call(10, 2*NS, 100*MS, 2)
        row, = select(following, b, earlier, c, a)
        self.assertEqual((row.cue, row.target, row.single, row.room), (c, b, False, NS))
        self.assertEqual(row.score(c.duration), 0)
        self.assertFalse(select(a, earlier, c, b, following._replace(start=2*NS-1)))
        self.assertFalse(select(a._replace(duration=NS, gaps=(NS,)), c, b))

    def test_ties_unknowns_and_missing_gaps(self):
        a, c, b = gap()[:3]
        for m in (a, c, b):
            self.assertFalse(select(a, c, b, call(9, m.start, 100*MS, 3)))
        self.assertFalse(select(a, c, b, call(9, NS//2, 100*MS, 0)))
        self.assertFalse(select(a, c._replace(gaps=(NS, 0)), b))
        self.assertTrue(c._replace(duration=NS+100_000).valid())
        self.assertFalse(c._replace(duration=NS+100_001).valid())

    def test_dispute_on_unused_tag_includes_two_milliseconds(self):
        a, c, b = gap()[:3]
        copy = a._replace(tag="sw061a", gaps=(a.duration+2*MS,))
        self.assertFalse(model["chosen"](copy))
        self.assertEqual(model["disputes"]([a, copy]), {a, copy})
        self.assertFalse(select(a, c, b, copy))
        self.assertTrue(select(a, c, b, copy._replace(gaps=(a.duration+2*MS+1,))))


class ExchangeTests(unittest.TestCase):
    def test_mutual_room_and_locality(self):
        a, b = gap(duration=500)._replace(room=NS), gap(3)
        exchange = model["exchange"]
        self.assertEqual(exchange([a, b]), {a: [b], b: [a]})
        short = a._replace(room=NS-1)
        self.assertFalse(exchange([short, b]))
        self.assertFalse(exchange([b, short]))
        for changes in ({"bout": "2"}, {"rec": "other"}, {"role": 3},
                        {"start": b.cue.start+1}):
            self.assertFalse(exchange([a, b._replace(cue=b.cue._replace(**changes))]))

    def test_one_use_bound_differs_from_reuse_with_equal_date_weights(self):
        rows = [gap(0, 300), gap(1, 1000)]
        for i in range(2, 5):
            r = gap(i, 500, 8000)
            rows.append(r._replace(cue=r.cue._replace(day="2015-03-19")))
        donors = model["exchange"](rows)
        widths = model["spread"](donors)
        self.assertEqual([widths[r] for r in rows], [2, 2, 0, 0, 0])
        self.assertEqual(model["average"](widths), 1)
        self.assertEqual(tuple(model["bounds"](donors)), (0, 0, 0, 1))
        self.assertEqual(model["sign_count"]([0., 0.1, 0.2]), (2, 8))

    def test_extrema_against_all_legal_assignments(self):
        rows = [gap(i, length, lag) for i, (length, lag) in enumerate(
            [(200, 2200), (500, 2100), (900, 4200), (1200, 2700), (900, 3200)])]
        donors = model["exchange"](rows)
        observed = [a.score(a.cue.duration) for a in rows]
        totals, changed, flipped = [], [], []
        for assignment in permutations(rows):
            if any(abs(a.cue.start-b.cue.start) > 120*NS for a, b in zip(rows, assignment)):
                continue
            scores = [a.score(b.cue.duration) for a, b in zip(rows, assignment)]
            totals.append(sum(scores))
            changed.append(sum(x != y for x, y in zip(scores, observed)))
            flipped.append(sum(x*y == -1 for x, y in zip(scores, observed)))
        self.assertEqual(model["extrema"](donors),
                         (min(totals), max(totals), max(changed), max(flipped)))


if __name__ == "__main__":
    unittest.main()
