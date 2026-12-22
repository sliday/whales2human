"""Synthetic timing and calibration checks for forecast.py."""
import io
import runpy
import unittest
from contextlib import redirect_stdout
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from numpy.testing import assert_array_equal

forecast = runpy.run_path(str(Path(__file__).with_name("forecast.py")))
Seed, clock = forecast["Seed"], forecast["clock"]
matches, triggers, trials = forecast["matches"], forecast["triggers"], forecast["trials"]


def marks(times, depth=0):
    return np.column_stack((times, np.full(len(times), depth, float)))


class ForecastTest(unittest.TestCase):
    def test_match_boundaries_and_issue_order(self):
        a = marks([0, 0.75, 1.75, 2.75, 4])
        self.assertEqual(matches(a, a - [3, 0]), [(0, 0, 1)])
        self.assertEqual(matches(a, a + [3, 0]), [])
        self.assertEqual(matches(a, marks([0, 0.75, 1.75, 2.75, 4.003])), [])
        self.assertEqual(matches(a[:4], a), [])
        for times in ([0, 0.2, 0.4, 0.6, 0.8], [0, 1, 2, 3, 4.251]):
            self.assertEqual(matches(marks(times), marks(times)), [])
        b = marks(np.arange(6) * 2)
        self.assertEqual(matches(b, b), [(0, 0, 2), (0, 1, 2), (1, 0, 2), (1, 1, 2)])

    def test_abstention_still_starts_lockout(self):
        a = marks(np.r_[46:51, 105:111, 89996:90001, 90062:90067])
        seeds = triggers(a, a)
        self.assertEqual([s.time for s in seeds], [50, 110, 90000])
        self.assertEqual(clock(seeds[0], []), 0)
        self.assertEqual([s.time for s in triggers(a, a, lock=90)], [50, 90000])
        self.assertEqual(triggers(a[:5] - [1, 0], a[:5] - [1, 0]), [])
        a[4, 1] = np.nan
        with self.assertRaisesRegex(ValueError, "missing depth"):
            triggers(a, a)

    def test_merge_against_open_interval_oracle(self):
        intervals = [(-2, -1), (-2, 0), (-1, 0.5), (0, 1), (0.25, 2)]
        rows = list(product(intervals, repeat=3))
        left, right = np.array(rows).T.swapaxes(1, 2)
        expected = [min(x for x in [-1, *ends] if x >= -1 and
                        not any(a < x < b for a, b in row)) for ends, row in zip(right, rows)]
        assert_array_equal(forecast["first_free"](left, right, 1), expected)

    def test_clock_margin_and_calibration_buffer(self):
        for sign in (-1, 1):
            s = Seed(42000, 41994, sign * 1.02, 0, 1)
            self.assertEqual(clock(s, []), 0)
            self.assertEqual(clock(s._replace(lag=sign * 1.021), []), sign)
            s = s._replace(lag=0)
            prior = Seed(41394, 41389, sign * 0.5, 1080, 1)
            self.assertEqual(clock(s, [prior]), sign)
            self.assertEqual(clock(s, [prior._replace(time=41394.001)]), 0)
            self.assertEqual(clock(s, [prior._replace(depth=30)]), 0)
            self.assertEqual(clock(s, [prior], wide=2), 0)

    def test_half_strip_at_the_outer_clock_limit(self):
        for sign in (-1, 1):
            # At 4000 s from the pivot, half a strip adds 0.2 ms.
            s = Seed(46000, 45994, sign*1.2201, 0, 1)
            self.assertEqual(clock(s, []), 0)
            self.assertEqual(clock(s._replace(lag=sign*1.2203), []), sign)

    def test_witness_and_continuous_drift_padding(self):
        def history(p):
            # Two lower limits and an upper limit at their midpoint force
            # the one clock line q(t) = 0.125 + p*(t-42000).
            out = []
            for t, edge in ((38000, -2), (39000, 2), (40000, -2)):
                q = 0.125 + p * (t - 42000)
                out.append(Seed(t, t - 5, (q + edge) / 2, 30 + 750 * abs(edge - q), 1))
            return out

        s = Seed(42000, 41995, 0.25, 0, 1)
        self.assertEqual(clock(s, history(0)), 1)
        self.assertEqual(clock(s._replace(lag=0), history(0)), -1)
        self.assertEqual(clock(s._replace(lag=0.1451), history(0)), 0)
        # A feasible clock halfway between strip centers supplies no witness.
        self.assertEqual(clock(s, history(24.95e-6)), 0)

    def test_truncate_at_fifth_marks(self):
        a = marks(np.r_[0, 40995.5:41000, 41966:41970, 41996:42002, 42006:42011, 42036, 42038])
        b = marks(np.r_[0, 40996:41001, 41966:41968, 41996:42002, 42006:42009, 42036, 42038])
        b[b[:, 0] == 41000, 1] = 1080
        prefix = [tag[tag[:, 0] <= 42000] for tag in (a, b)]
        for options in ({}, {"wide": 2}, {"mask": True}, {"lock": 90}):
            early = list(trials(*prefix, truncate=True, **options))[-1]
            full = list(trials(a, b, truncate=True, **options))[-1]
            wide = "wide" in options
            self.assertEqual(early, [2, 2, 3, 1, 0, 0, 0, 0, int(not wide), 0])
            self.assertEqual(full[:4] + full[7:], early[:4] + early[7:])
            self.assertEqual(full[4:7], [2, 0, 1] if wide else [4, 2, 1])

    def test_mask_excludes_both_gaps_touching_each_shared_mark(self):
        a = marks([9, 10, 10.75, 12, 13, 13.875, 15, 16, 17, 18, 19, 20])
        b = a[3:8]
        self.assertEqual(forecast["count"](a, b, 10, 20, 1), [9, 4])
        self.assertEqual(forecast["count"](a, b, 10, 20, 1, mask=True), [3, 0])
        self.assertEqual(forecast["count"](a, b, 10, 16, 1, mask=True), [5, 3])

    def test_block_weights_exclude_ties_missing_targets_and_abstentions(self):
        rows = [
            [1, 1, 0, 1, 1, 0, 1, 0, 1, 0],
            [2, 1, 1, 1, 0, 1, 1, -1, -1, 0],
            [3, 2, 1, 0, 1, 0, 1, -1, -1, 0],
            [4, 3, 1, 0, 1, 0, 0, 1, 1, 0],
            [5, 3, 1, 0, 0, 0, 1, 1, 1, 0],
            [6, 3, 1, 0, 1, 1, 1, 1, 1, 0],
            [7, 3, 1, 0, 1, 0, 1, 1, 0, 0],
        ]
        out = io.StringIO()
        with redirect_stdout(out):
            forecast["report"](241, "main", rows, False)
        lines = out.getvalue().splitlines()
        self.assertIn("241 main issued/incomplete/ties/both-zero 7 1 2 1", lines)
        self.assertIn("coverage A,B,abstain 1 2 1", lines)
        self.assertIn("blocks 2 accuracy 0.5 0.625 0.375 0.75 0.25", lines)
        self.assertIn("drop range -1.0 0.75 worst omitted 1", lines)


class CeilingTest(unittest.TestCase):
    def test_largest_gain_given_the_two_votes(self):
        votes, history = (1, -1, 1, 1), (-1, -1, 0, 1)
        def gain(y):
            diff = [a*(b-c) for a, b, c in zip(y, votes, history)]
            return Fraction(diff[0], 4)+Fraction(sum(diff[1:]), 12)
        best = max(map(gain, product((-1, 1), repeat=4)))
        self.assertEqual(forecast["clock_ceiling"].fixed_votes([1, 2, 2, 2], votes, history), best)

    def test_anchored_clocks_with_unscored_depth_constraints(self):
        ceiling = runpy.run_path(str(Path(__file__).with_name("clock_ceiling.py")))
        unit = 3_000_000
        times = [unit*t for t in (41600, 42000, 42400, 42800)]
        cases = [
            # The unscored anchor requires |offset| >= 1.02 s, then exactly 1 s.
            ([0, 0, 0, 0], [0, 1560, 0, 0], [2, 0, -1, 3]),
            ([0, 0, 0, 0], [0, 1530, 0, 0], [-2, 0, 1, 1]),
            # The first two constraints need 40 ms movement in 400 s.
            ([1, -1, 0, 0], [1560, 1560, 0, 0], [0, -1, 3, -2]),
            ([0, 0, 0, 0], [0, 30, 60, 90], [1, -2, 4, -3]),
        ]
        for ppm, step in ((50, 1), (100, 2)):
            # All limits are integer ticks of 20 ms. Rounding each clock
            # value down to a tick preserves the inclusive inequalities.
            paths = np.array([[o+a, o, o+b, o+b+c] for o in range(-50, 51)
                              for a, b, c in product(range(-step, step+1), repeat=3)])
            for d, z, w in cases:
                delta = 50*np.array(d) - paths
                distance = 30*abs(delta)
                # With no radius an exact tie earns full credit on either side.
                credit = (delta*w >= 0) @ np.abs(w)
                depth = distance + 30 >= z
                margin = distance >= 30
                for mode, ok in (("depth", depth), ("margin", margin), ("joint", depth & margin)):
                    scores = credit[ok.all(axis=1)]
                    expected = Fraction(int(scores.max()), sum(map(abs, w))) if len(scores) else None
                    result = ceiling["physical"](times, [v*unit for v in d], [v*unit for v in z],
                                                 w, ppm, mode, unit)
                    self.assertEqual(result, expected, (ppm, mode, d, z))

    def test_exact_ties_and_repeated_times_by_enumeration(self):
        ceiling = runpy.run_path(str(Path(__file__).with_name("clock_ceiling.py")))
        times = [0, 20_000, 40_000, 40_000]
        # Use eighths of a second. Lines cross on half-integer slopes per
        # 20,000 s step. Quarter steps and eighth-step offsets visit each cell.
        lines = np.array([[o, o + p, o + 2*p, o + 2*p]
                          for p in range(-24, 25, 2) for o in range(-64, 65)])
        # For integer delays and step bounds, round each noninteger offset
        # to its unit interval's midpoint. This preserves signs and feasibility.
        paths = {ppm: np.array([[a, b, c, c] for a, b, c in product(range(-12, 13, 4), repeat=3)
                                if max(abs(a-b), abs(b-c)) <= step])
                 for ppm, step in ((50, 8), (100, 16))}
        def twice_best(clocks, lag, weights):
            votes = np.sign(8*np.array(lag) - clocks)
            return sum(map(abs, weights)) + max(votes @ weights)

        for lag in ([0, 0, 0, 0], [-1, 0, 1, -1], [1, -1, 1, 0]):
            for signs in product((-1, 1), repeat=4):
                w = [s * m for s, m in zip(signs, [2, 1, 4, 3])]
                self.assertEqual(2*ceiling["affine"](times, lag, w), twice_best(lines, lag, w))
                for ppm, clocks in paths.items():
                    score, _ = ceiling["bounded"](times, lag, w, ppm)
                    self.assertEqual(2*score, twice_best(clocks, lag, w))

    def test_exact_binary_delays_and_unequal_block_sizes(self):
        ceiling = runpy.run_path(str(Path(__file__).with_name("clock_ceiling.py")))
        low = Seed(42000, 41995, 0.125, 0, 1)
        high = low._replace(lag=np.nextafter(low.lag, 1))
        cases = [(1, 1, high, 1, -1), (2, 1, low, -1, 0), (3, 2, high, 1, 1)]
        self.assertEqual(ceiling["compare"](cases), [Fraction(5, 8), 1, 1, 1])


if __name__ == "__main__":
    unittest.main()
