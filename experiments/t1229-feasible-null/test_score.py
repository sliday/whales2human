"""Unit tests for experiments/t1229-feasible-null/score.py."""
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


class TestT1229FeasibleNull(unittest.TestCase):
    def test_feasible_null_is_uniform_under_loo_at_n40(self):
        rng = np.random.default_rng(1)
        pool = rng.normal(-0.8, 2.0, size=(7, 500))  # shifted null bias (-0.8 min!)
        fa, (lo, hi), ec, er = score.eval_feasible_null_trials(
            pool, pool, 40, False, rng, t_trials=2000, r_null=199, leave_one_out=True
        )
        self.assertGreaterEqual(fa, 0.03)
        self.assertLessEqual(fa, 0.07)
        self.assertGreater(lo, 0.025)
        self.assertLess(hi, 0.075)
        self.assertLess(abs(ec), 0.05)
        self.assertLess(er, -0.5)  # raw effect still carries the -0.8 min bias

    def test_gap_in_band_3_15m_vs_outside(self):
        gaps = [0.0, 179.9, 180.0, 500.0, 899.9, 900.0, 1200.0]
        in_3_15 = [score.gap_in_band(g, 180.0, 900.0, False) for g in gaps]
        in_out = [score.gap_in_band(g, 180.0, 900.0, True) for g in gaps]
        self.assertEqual(in_3_15, [False, False, True, True, True, False, False])
        self.assertEqual(in_out, [True, True, False, False, False, True, True])
        self.assertTrue(all(a != b for a, b in zip(in_3_15, in_out)))

    def test_feasible_null_detects_planted_shift(self):
        rng = np.random.default_rng(2)
        obs = rng.normal(-3.0, 2.0, size=(7, 500))
        ref = rng.normal(-0.8, 2.0, size=(7, 500))
        pw, _, ec, _ = score.eval_feasible_null_trials(obs, ref, 20, False, rng, t_trials=400, r_null=199)
        self.assertGreater(pw, 0.95)
        self.assertLess(ec, -1.8)

    def test_fitted_one_gap_invariant(self):
        starts = np.array([0.0, 2600.0, 4200.0, 6800.0, 9400.0])
        lengths = np.array([1900.0, 1000.0, 1800.0, 1400.0, 800.0])
        free = np.array([0, 1, 2, 3])
        rng = np.random.default_rng(3)
        for _ in range(100):
            ord_ = score.fitted_one(starts, lengths, free, rng)
            for s in free:
                self.assertLessEqual(starts[s] + lengths[ord_[s]], starts[s + 1] - 480.0 + 1e-6)


if __name__ == "__main__":
    unittest.main()