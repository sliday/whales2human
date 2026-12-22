"""Run with S01_CSV set to include the two data checks."""
import math
import os
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path

from partner_gap import Call, gaps, issue, read


def call(i, role, start, gap=.2, *later):
    """Start and first gap in seconds, followed by any further absolute click times."""
    s = Decimal(str(start))
    clicks = [s]
    if gap:
        clicks.append(s + Decimal(str(gap)))
    clicks.extend(Decimal(str(t)) for t in later)
    return Call(i, role, tuple(clicks))


def decision(ordered, i=2):
    return issue(ordered, i, Counter(c.start for c in ordered))


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.h = [call(1, 1, 0, .10), call(2, 2, 1, .40), call(3, 1, 2, .20)]

    def cue(self, *future):
        return list(gaps(self.h + list(future)))[2]

    def test_three_losses_on_one_target(self):
        status, (errors, ids, _) = self.cue(call(4, 2, 3, .40))
        self.assertEqual(status, "scored")
        self.assertEqual(ids, (1, 2, 3, 4))
        self.assertAlmostEqual(errors[0], 0)
        self.assertAlmostEqual(errors[1], math.log(2) / 2)
        self.assertAlmostEqual(errors[2], math.log(2))

    def test_no_forecast_after_recipient_has_started(self):
        self.assertEqual(self.cue(call(4, 2, 2.20))[0], "next start by landmark")
        self.assertEqual(self.cue(call(4, 2, 2.10))[0], "next start by landmark")

    def test_censor_but_do_not_claim_silence(self):
        self.assertEqual(self.cue()[0], "issued: record ends")
        self.assertEqual(self.cue(call(4, 2, 7.201))[0], "issued: beyond five seconds")
        self.assertEqual(self.cue(call(4, 2, 7.20))[0], "scored")

    def test_cannot_jump_over_intervening_role_or_ambiguous_return(self):
        self.assertEqual(self.cue(call(4, 3, 3), call(5, 2, 4))[0], "issued: different role")
        self.assertEqual(self.cue(call(4, 2, 3), call(5, 1, 3))[0], "issued: ambiguous return")
        self.assertEqual(self.cue(call(4, 2, 3, 0))[0], "issued: ambiguous return")

    def test_continuations_after_t_cannot_change_any_prediction(self):
        expected = decision(self.h)
        self.assertEqual(expected[0], "issued")
        for i in range(3):
            c = self.h[i]
            self.h[i] = Call(c.row, c.role, c.clicks + (Decimal("2.3"),))
            self.assertEqual(decision(self.h), expected)
        for after in ([call(4, 2, 3)], [call(4, 3, 3)], [call(4, 2, 8)],
                      [call(4, 2, 3, .9), call(5, 1, 3)]):
            self.assertEqual(decision(self.h + after), expected)

    def test_visible_overlap_including_boundaries_still_vetoes(self):
        for i, start in ((0, 1), (1, 2)):
            for t in (start, 2.1, 2.2):
                h = self.h.copy()
                c = h[i]
                h[i] = Call(c.row, c.role, c.clicks + (Decimal(str(t)), Decimal("2.3")))
                self.assertEqual(decision(h), ("visible history overlap", None))

    def test_unseen_second_click_cannot_supply_a_gap(self):
        for i in (0, 1):
            h = self.h.copy()
            c = h[i]
            for marks in ((c.start,), (c.start, Decimal("2.3"))):
                h[i] = Call(c.row, c.role, marks)
                self.assertEqual(decision(h), ("ambiguous history or cue", None))

    def test_ties_and_history_limit(self):
        self.assertIsNone(decision(self.h + [call(4, 3, 2)])[1])
        self.h[2] = call(3, 1, 16)
        self.assertEqual(decision(self.h)[0], "issued")
        self.h[2] = call(3, 1, 16.0001)
        self.assertEqual(decision(self.h)[0], "history too old")


@unittest.skipUnless(os.getenv("S01_CSV"), "set S01_CSV to check the pinned data")
class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups, _ = read(Path(os.environ["S01_CSV"]))

    def test_denis_example(self):
        rec = self.groups["2015-03-02", "sw061b001_3872"]
        calls = sorted(rec, key=lambda c: (c.start, c.row))
        i = next(j for j, c in enumerate(calls) if c.row == 110)
        b, a = calls[i-1:i+1]
        t = a.clicks[1]
        self.assertEqual(t, Decimal("3934.1975581"))
        self.assertEqual(b.clicks[2] - t, Decimal("0.0031851"))
        self.assertLess(b.clicks[1], a.start)
        cut = calls.copy()
        cut[i-1] = b.through(t)
        self.assertEqual(decision(calls, i), decision(cut, i))
        status, (errors, ids, _) = list(gaps(calls))[i]
        self.assertEqual(status, "scored")
        self.assertEqual(ids, (108, 109, 110, 111))
        self.assertLess(errors[0], errors[1])
        self.assertEqual(list(gaps(cut))[i], list(gaps(calls))[i])

    def test_every_landmark_against_a_truncated_record(self):
        checked = issued = scored = 0
        for rec in self.groups.values():
            calls = sorted(rec, key=lambda c: (c.start, c.row))
            counts = Counter(c.start for c in calls)
            for i, (a, (status, _)) in enumerate(zip(calls, gaps(calls), strict=True)):
                if not a.gap:
                    self.assertFalse(status.startswith("issued:") or status == "scored")
                    continue
                t = a.clicks[1]
                prefix = [c.through(t) for c in calls if c.start <= t]
                full = issue(calls, i, counts)
                self.assertEqual(full, decision(prefix, i), a.row)
                self.assertEqual(full[0] == "issued", status.startswith("issued:")
                                 or status == "scored", a.row)
                checked += 1
                issued += full[0] == "issued"
                scored += status == "scored"
        self.assertEqual((checked, issued, scored), (2437, 218, 144))


if __name__ == "__main__":
    unittest.main()
