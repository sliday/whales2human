"""Unit tests for experiments/t1229-feasible-power/score.py."""
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


class TestT1229FeasiblePower(unittest.TestCase):
    def test_fitted_one_enforces_480s_gap(self):
        starts = np.array([0.0, 2500.0, 4000.0, 6500.0, 9000.0])
        lengths = np.array([1800.0, 900.0, 1900.0, 1500.0, 1000.0])
        free = np.array([0, 1, 2, 3])
        rng = np.random.default_rng(42)
        seen = set()
        for _ in range(100):
            ord_ = score.fitted_one(starts, lengths, free, rng)
            seen.add(tuple(ord_.tolist()))
            self.assertEqual(sorted(ord_.tolist()), [0, 1, 2, 3, 4])
            for s in free:
                self.assertLessEqual(starts[s] + lengths[ord_[s]], starts[s + 1] - 480.0 + 1e-6)
        self.assertGreater(len(seen), 1)

    def test_apply_plant_preserves_bounds_and_feasibility(self):
        starts = np.array([0.0, 2600.0, 5200.0])
        lengths = np.array([2000.0, 1800.0, 1000.0])
        tt = score.TagTemplate(
            tag="t0", start=starts, orig_length=lengths, orig_end=starts + lengths,
            at_depth=np.ones((3, len(score.cs.AGE)), dtype=bool),
            stops=np.array([True, True, False]), seen_start=np.array([True, True, True]),
            whole=np.array([True, True, False]), deep=np.array([True, True, True]),
            free=np.array([0, 1]), sure=np.array([True, True, True]),
            blocked_by_g={0: np.zeros((3, len(score.cs.AGE)), dtype=bool)},
            low_by_g={0: 0.0}, high_by_g={0: np.inf}, quiet_by_g={0: -np.inf},
        )
        ord_ = np.array([0, 1, 2])
        new_l, new_e = score.apply_plant(tt, ord_, {0: 1200.0})
        self.assertEqual(float(new_e[0]), 1200.0)
        self.assertEqual(float(new_l[0]), 1200.0)
        self.assertEqual(float(new_e[1]), 4400.0)
        self.assertLessEqual(float(new_e[0]), starts[1] - 480.0 + 1e-6)

    def test_wilson_ci_bounds(self):
        lo, hi = score.wilson_ci(100, 2000)
        self.assertAlmostEqual(0.05, 100 / 2000)
        self.assertLess(lo, 0.05)
        self.assertGreater(hi, 0.05)
        self.assertGreater(lo, 0.04)
        self.assertLess(hi, 0.061)

    def test_aggregate_trials_matched7(self):
        # Synthetic always-negative effect should yield high power
        per_date = [[(-5.0, np.zeros(score.R_INNER), 3) for _ in range(10)] for _ in range(7)]
        r_cal, meff, p05, r_nom, nv, _ = score.aggregate_trials(per_date, 7, True, np.random.default_rng(1), 0.05, 200)
        self.assertEqual(nv, 200)
        self.assertEqual(r_nom, 1.0)
        self.assertEqual(r_cal, 1.0)
        self.assertAlmostEqual(meff, -5.0)
        self.assertLess(p05, 0.01)


if __name__ == "__main__":
    unittest.main()