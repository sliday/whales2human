"""Synthetic tests for the two detection lists in gaps.py."""
import io
import runpy
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path

gaps = runpy.run_path(str(Path(__file__).with_name("gaps.py")))
Track, Trigger, Case = gaps["Track"], gaps["Trigger"], gaps["Case"]
triggers, pair = gaps["triggers"], gaps["pair"]


def track(times, offset=0, depth=400):
    return Track(list(map(float, times)), [depth] * len(times), offset)


def case(group, first, other, hour=0):
    cell = None if hour is None else (hour, 2, 5, 0)
    event = Trigger(3600 * (hour or 0), (1,) * 4, group, hour or 0, cell, first)
    return Case(event, int(other is not None), other)


class TriggerTest(unittest.TestCase):
    def test_ratio_edges_use_five_intervals_before_the_last(self):
        # Median 25/16. All four ratio boundaries have binary-exact input times.
        history = [0, .2, 1.5, *range(4, 17), 17.5, 19.0625, 20.625, 22.375, 24.125]
        for last, group in ((49/32, "on-time"), (51/32, None), (105/64, "late"), (35/16, None)):
            t = history[-1] + last
            a = track([*history, t, t+6])
            rows, counts = triggers(a, track([0, t+6]))
            self.assertEqual([r.group for r in rows], [group] if group else [])
            self.assertEqual(counts["history"], 21)
            self.assertEqual(counts["abstain"], int(group is None))
            self.assertFalse(triggers(a, track([.001, t+6]))[0])
            self.assertFalse(triggers(a, track([0, t+5.999]))[0])

    def test_full_run_and_bins_on_reversed_tag(self):
        # Only the last 21 intervals fall in the overlap.
        a = track([7179, 7206])
        for n, category in ((40, 0), (41, 1), (80, 1), (81, 2)):
            b = track([*range(614-n, 615), 620], offset=6586)
            events, _ = triggers(b, a)
            self.assertEqual([s.cell for s in events], [(2, 2, 5, category)])
            b.depth[-2] = float("nan")
            self.assertIsNone(triggers(b, a)[0][0].cell)

    def test_changing_next_gaps_preserves_unique_match_and_history(self):
        for a_gap, b_gap in product((.125, 3), repeat=2):
            def marks(gap, start):
                return [*range(start, start+21), start+21.125, start+21.125+gap, start+27.125]

            a = track(marks(a_gap, 6586))
            b = track(marks(b_gap, 0), offset=6586)
            events, _ = triggers(a, b)
            expected = Trigger(6607.125, (1, 1, 1, 1.125), "late", 1, (1, 2, 5, 0), a_gap == 3)
            self.assertEqual(events, [expected])
            self.assertEqual(pair(events, b), [Case(expected, 1, b_gap == 3)])

    def test_position_uses_the_previous_five_at_each_lag(self):
        for lag in (1, 10):
            # A late interval now and an on-time one at lag, then the reverse.
            for last, past in ((1.125, 1), (1, 1.125)):
                intervals = [1] * 21
                intervals[-1], intervals[-1-lag] = last, past
                a = track([sum(intervals[:i]) for i in range(22)] + [30])
                events, _ = triggers(a, a)
                rows = pair(events, a)
                self.assertEqual(len(rows), 1)
                self.assertEqual(gaps["position"](rows, a, lag), rows)
                self.assertEqual(gaps["position"](rows, a, 11), rows if last > 1 else [])


class AlignmentTest(unittest.TestCase):
    def test_unique_missing_ambiguous_and_terminal_matches(self):
        e = case("on-time", True, None).trigger._replace(time=6686)
        for end in (97, 103):
            b = track(range(end-4, end+1), offset=6586)
            self.assertEqual(pair([e], b), [Case(e, 1, None)])
        self.assertEqual(pair([e], track(range(100, 105), 6586)), [Case(e, 0, None)])
        # A later candidate can make the original one ambiguous.
        self.assertEqual(pair([e], track(range(96, 102), 6586)), [Case(e, 2, None)])
        shifted_pulse = track([96, 97, 98, 99, 100.007, 104], 6586)
        self.assertEqual(pair([e], shifted_pulse), [Case(e, 0, None)])
        self.assertEqual(pair([e], shifted_pulse, tol=.010), [Case(e, 1, True)])

    def test_published_clock_and_decoy_shift_without_prefix(self):
        # Two hours after the drift reference, the offset is 6586.9122 s.
        e = case("late", True, None).trigger._replace(time=14256)
        for shift in (-600, 0, 600):
            t = 7669.0878 - shift
            b = track([t, t+.007, t+4], 6586)
            self.assertEqual(pair([e], b, .005, shift, True), [Case(e, 1, False)])
            self.assertEqual(pair([e], b, .010, shift, True), [Case(e, 2, None)])


class BoundsTest(unittest.TestCase):
    def test_known_negative_excludes_joint_gap_even_when_other_side_missing(self):
        late = [case("late", x, y) for x, y in product((True, False, None), repeat=2)]
        self.assertEqual([gaps["status"](r) for r in late], [
            "both", "trigger", "unknown", "other", "neither", "unknown",
            "unknown", "unknown", "unknown",
        ])
        self.assertEqual(gaps["rates"](late), (1/9, 4/9))
        normal = [case("on-time", True, True), case("on-time", False, None)]
        self.assertEqual(gaps["bounds"](late + normal), (1/9 - .5, 4/9 - .5))
        self.assertIsNone(gaps["bounds"](late))

    def test_adjustment_uses_late_counts_and_only_shared_finite_cells(self):
        # Cell 0 contributes [1,1] once. Cell 1 contributes [-1,-2/3] three times.
        rows = [case("late", True, True)] + [case("on-time", False, False)] * 3
        rows += [case("late", True, None, 1), case("on-time", True, True, 1)]
        rows += [case("late", False, False, 1)] * 2
        rows += [case("late", True, True, 2), case("late", True, True, None),
                 case("on-time", False, False, None)]
        self.assertEqual(gaps["adjusted"](rows), ([4, 4], (-.5, -.25)))
        self.assertEqual(gaps["adjusted"](rows[-3:]), ([0, 0], None))

    def test_support_thresholds_and_nonpositive_best_case(self):
        def decision(rows, shifts=(0, 0)):
            out = io.StringIO()
            with redirect_stdout(out):
                gaps["summarize"](rows, shifts, True)
            return out.getvalue().splitlines()[-1]

        rows = []
        for hour in range(4):
            rows += [case("late", True, True, hour)] * 5
            rows += [case("on-time", False, False, hour)] * 20
        self.assertEqual(decision(rows), "decision supported")
        self.assertEqual(decision(rows, (0, 1)), "decision open")
        self.assertEqual(decision(rows[1:]), "decision open")
        self.assertEqual(decision([case("late", False, None), case("on-time", False, False)]),
                         "decision failed")


if __name__ == "__main__":
    unittest.main()
