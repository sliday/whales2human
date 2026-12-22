"""Synthetic checks for the competing exits. No recordings required."""

import runpy
import unittest
from collections import Counter
from itertools import accumulate
from math import inf, nextafter
from pathlib import Path
from types import SimpleNamespace

e = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("exits.py"))))
TAG = "sw16_126a"
KEY = (TAG, 2, 5, 0)


def series(gaps, depths=None):
    times = list(accumulate(gaps, initial=0.0))
    z = [400.0] * len(times)
    for i, depth in (depths or {}).items():
        z[i] = depth
    return e.analyze(TAG, times, z, [], [])


class Forecast(unittest.TestCase):
    def test_only_five_previous_intervals_set_the_median(self):
        for last, group in ((.979, None), (.98, 1), (1.02, None), (1.05, 0), (1.40, None)):
            gaps = [2.4, .4, 1.8, 1., .6, 1.1, last, 3.]
            self.assertEqual(e.warning(gaps, 6), (group, 1.))

    def test_full_run_and_reset(self):
        for n, band in ((20, None), (21, 0), (40, 0), (41, 1), (80, 1), (81, 2)):
            _, cells, _, _ = series([1] * 20 + [.125] + [1] * n + [3])
            expected = {} if band is None else {(TAG, 2, 5, band): [0, 0, 1, 0]}
            self.assertEqual(cells["primary"], expected)

    def test_next_interval_and_tenth_rapid_interval(self):
        for tail, label in (([3], "gap"), ([2.75], "long"), ([2.5], "ordinary"),
                            ([.2], "ordinary"), ([.1] * 9, "short"),
                            ([.1] * 9 + [.2] + [.1] * 10, "short"),
                            ([.1] * 10 + [3], "rapid")):
            self.assertEqual(e.outcome([1] + tail, 0), label)

    def test_follow_up_applies_even_after_a_complete_rapid_run(self):
        prefix = [1] * 20 + [1.125] + [.125] * 10
        c, cells, _, _ = series(prefix + [1.625])
        self.assertEqual((c["late", "edge"], c["late"]), (1, 0))
        self.assertFalse(any(cells.values()))
        c, cells, _, _ = series(prefix + [1.75])
        self.assertEqual((c["late", "edge"], c["late", "rapid"]), (0, 1))
        self.assertEqual(cells["primary"], {KEY: [0, 1, 0, 0]})
        self.assertFalse(cells["strict"])

    def test_exception_numbers_include_continuations(self):
        _, cells, _, examples = series([1] * 21 + [1.125] * 2 + [.0625] * 10 + [3])
        self.assertEqual(examples, {"late": 2})
        self.assertEqual(cells["strict"], {KEY: [0, 1, 0, 0]})
        self.assertEqual(series([1] * 22 + [3])[3], {"on-time": 2})

    def test_controls_keep_abstentions_and_current_bins(self):
        c, cells, _, _ = series([.5] * 10 + [.625] + [1] * 9 + [1.5, 3])
        self.assertEqual(c["abstain"], 1)
        self.assertFalse(cells["primary"])
        self.assertEqual(cells["ten"], {KEY: [1, 0, 0, 0]})
        self.assertEqual(cells["one"], {KEY: [0, 0, 1, 0]})

    def test_depth_trend_and_missing_depth(self):
        gaps = [1] * 21 + [3]
        for z, trend in ((394, 1), (395, 0), (405, 0), (406, -1)):
            _, cells, _, _ = series(gaps, {11: z})
            self.assertEqual(cells["trend"], {(*KEY, trend): [0, 0, 1, 0]})
        _, cells, _, _ = series(gaps, {11: float("nan")})
        self.assertTrue(cells["primary"])
        self.assertFalse(cells["trend"])
        _, cells, _, _ = series(gaps, {21: float("nan")})
        self.assertEqual([m for m in cells if cells[m]], ["tag"])

    def test_shift_annotation_starts_and_count_each_event_once(self):
        times = list(range(80, 102)) + [104]
        _, _, links, _ = e.analyze(TAG, times, [400] * len(times),
                                   [20, 21, 80, 81, 140], [101, 102, 161])
        self.assertEqual(links, [[5, 2, 1, 2], [1, 1, 1, 0], [0, 0, 0, 0]])
        self.assertEqual(e.matches([0], [.05], .05), [1, 1, 0, 0])


class Comparison(unittest.TestCase):
    def test_weight_by_cell_then_pool(self):
        w, l = e.weights({1: [4, 2, 1, 1], 2: [1, 2, 3, 4], 3: [100, 0, 0, 0]})
        self.assertAlmostEqual(w, 4 / 8 + 4 / 10)
        self.assertAlmostEqual(l, 2 / 8 + 6 / 10)
        self.assertAlmostEqual(e.score([(w, l), (1, 0)]), 1.9 / 2.75)
        self.assertIsNone(e.score([(0, 0)]))

    def test_resample_whole_blocks_and_skip_undefined_draws(self):
        parts = [(1, 0), (0, 1)] + [(0, 0)] * 7
        self.assertEqual(e.uncertainty(parts), (8946, 0., 1.))

    def test_support_limits_control_and_block_deletion(self):
        totals = Counter({("late", "gap"): 100, ("on-time", "rapid"): 100})
        parts = [(3, 1)] * 6 + [(0, 0)] * 3
        interval = (9500, .51, .9)
        self.assertEqual(e.decision(totals, parts, .74, interval), "supported")
        for earlier in (None, .75):
            self.assertEqual(e.decision(totals, parts, earlier, interval), "open")
        for bounds in ((9499, .51, .9), (9500, .5, .9)):
            self.assertEqual(e.decision(totals, parts, .4, bounds), "open")
        parts[:6] = [(3, 0)] + [(1, 1)] * 5
        self.assertEqual(e.decision(totals, parts, .4, interval), "open")
        parts[:6] = [(1, 3)] * 6
        weak = (9500, .2, .5)
        self.assertEqual(e.decision(totals, parts, .4, weak), "failed")
        totals["late", "gap"] -= 1
        self.assertEqual(e.decision(totals, parts, .4, weak), "open")
        totals["late", "gap"] += 1
        parts[0] = (0, 0)
        self.assertEqual(e.decision(totals, parts, .4, weak), "open")


class Transfer(unittest.TestCase):
    burst = [.125] * 10 + [1.75]

    @staticmethod
    def rank(gaps, buzz=()):
        return e.rank(list(accumulate(gaps, initial=0.)), buzz)

    def test_history_and_follow_up_match_development(self):
        c, _ = self.rank([1] * 19 + [.5] + self.burst)
        self.assertEqual((c["history"], c["n"]), (c["marks"], 0))
        # Addition rounds this endpoint to 64, but less than three seconds remain.
        c, _ = e.rank([*range(40, 61), nextafter(61., inf), 64.], [])
        self.assertEqual((c["edge"], c["n"]), (1, 0))

    def test_exact_ratio_cutoff_and_no_alarms(self):
        c, errors = self.rank([1.25] * 20 + [.75] + self.burst, [25.75])
        self.assertEqual((c["n"], c["runs"], c["k"], c["baseline"]), (1, 1, 0, 0))
        self.assertEqual((c["near"], c["near_hit"], errors), (1, 0, [None, 1]))
        self.assertIsNone(e.precision_gain(c))

    def test_consecutive_alarms_count_and_prior_label_matches(self):
        c, errors = self.rank([1] * 21 + [.5, .5] + self.burst, [21, 82])
        self.assertEqual((c["n"], c["k"], c["hits"], c["both"]), (3, 2, 1, 1))
        self.assertEqual((c["near"], c["near_hit"], c["minus"], c["plus"]), (1, 1, 1, 0))
        self.assertEqual((c["false"], c["missed"], errors), (1, 0, [2, None]))

    def test_equal_final_gaps_use_earlier_mark(self):
        missed = [.5] * 21 + self.burst
        false = [1] * 20 + [.5, 3]
        c, errors = self.rank(missed + [3] + false)
        self.assertEqual((c["k"], c["hits"], c["baseline"], errors), (1, 0, 1, [2, 1]))
        self.assertEqual(e.precision_gain(c), -1)
        c, errors = self.rank(false + missed)
        self.assertEqual((c["baseline"], errors), (0, [1, 2]))

    def test_fixed_cutoff_uses_repeats_and_retains_all_ties(self):
        # 413,471 eligible seconds, 3,966 quarter seconds and one half second.
        tail = list(accumulate([1] * 20 + [.25] * 3966 + [.5, 3], initial=0))
        cutoff = e.calibration([(TAG, range(413495), []), ("sw16_130a", tail, [])])
        self.assertEqual(cutoff, .5)
        times = list(accumulate([.5] * 22 + self.burst, initial=0))
        c, _ = e.rank(times, [], cutoff)
        self.assertEqual((c["k"], c["fixed"], c["fixed_hits"]), (0, 2, 1))

    def test_pool_exclusive_hits_with_a_tag_without_runs(self):
        short = [.5] * 21 + self.burst
        shorter_than_pace = [2] * 20 + [1] + self.burst
        c, _ = self.rank(short + [3] + shorter_than_pace + [3] + [1] * 20 + [.375] + self.burst)
        self.assertEqual((c["k"], c["hits"], c["baseline"], c["both"]), (2, 2, 2, 1))
        empty, _ = self.rank([1] * 20 + [.5, 3])
        self.assertEqual((empty["runs"], empty["k"], empty["false"]), (0, 1, 1))
        gain, _ = self.rank([.5] * 21 + [3] + shorter_than_pace)
        self.assertEqual(e.precision_gain(c + empty + gain), .25)


if __name__ == "__main__":
    unittest.main()
