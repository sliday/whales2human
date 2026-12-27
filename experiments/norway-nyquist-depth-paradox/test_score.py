"""Synthetic unit tests for norway-nyquist-depth-paradox."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import score


class TestDepthParadox(unittest.TestCase):
    def test_lagging_echo_vs_strong_then_long_polarity(self):
        alt = np.array([(-1.0) ** k for k in range(33)], dtype=float)
        alt_c = np.array([(-1.0) ** k for k in range(34)], dtype=float)
        # Lagging echo: strong click (even +) -> SHORT gap (even -) -> weak click (odd -) -> LONG gap (odd +)
        gaps_echo = 0.025 * np.exp(-0.25 * alt)[None, :]
        pk_echo = (170.0 + 3.0 * alt_c)[None, :]
        en_echo = (150.0 + 2.0 * alt_c)[None, :]
        ph_e = score.compute_phasor_and_phase_metrics(gaps_echo, pk_echo[:, :-1], en_echo[:, :-1], pk_echo[:, 1:], en_echo[:, 1:])
        self.assertAlmostEqual(ph_e["phi_ici_ppeak"][0], -1.0, places=10)
        self.assertLess(ph_e["dp_start_lms"][0], -5.0)
        self.assertGreater(ph_e["dp_end_lms"][0], 5.0)

        # Strong-then-long (recharge / time-walk): strong click -> LONG gap -> weak click -> SHORT gap
        gaps_rech = 0.025 * np.exp(+0.25 * alt)[None, :]
        ph_r = score.compute_phasor_and_phase_metrics(gaps_rech, pk_echo[:, :-1], en_echo[:, :-1], pk_echo[:, 1:], en_echo[:, 1:])
        self.assertAlmostEqual(ph_r["phi_ici_ppeak"][0], +1.0, places=10)
        self.assertGreater(ph_r["dp_start_lms"][0], 5.0)
        self.assertLess(ph_r["dp_end_lms"][0], -5.0)

        # Uncorrelated white noise near zero
        rng = np.random.default_rng(42)
        n = 500
        g_w = 0.025 * np.exp(0.1 * rng.standard_normal((n, 33)))
        p_w = 170.0 + rng.standard_normal((n, 34))
        s_w = 150.0 + rng.standard_normal((n, 34))
        ph_w = score.compute_phasor_and_phase_metrics(g_w, p_w[:, :-1], s_w[:, :-1], p_w[:, 1:], s_w[:, 1:])
        self.assertLess(abs(float(np.mean(ph_w["phi_ici_ppeak"]))), 0.08)

    def test_quadratic_phasor_invariance(self):
        rng = np.random.default_rng(7)
        x = np.linspace(-1.0, 1.0, 16)
        base = rng.standard_normal((10, 16))
        added = base + 5.0 + 3.2 * x[None, :] - 4.7 * (x * x)[None, :]
        c1, p1 = score.c_nyq_batch(base)
        c2, p2 = score.c_nyq_batch(added)
        np.testing.assert_allclose(c1, c2, atol=1e-12)
        np.testing.assert_allclose(p1, p2, atol=1e-12)

    def test_fixed_vs_proportional_scaling(self):
        rng = np.random.default_rng(11)
        n = 400
        days = np.array([f"d{i % 10}" for i in range(n)])
        w = np.ones(n) / n
        tl = np.exp(rng.uniform(np.log(20.0), np.log(50.0), size=n))
        # Fixed delay: t_short = 10 ms * small noise
        ts_fix = 10.0 * np.exp(0.01 * rng.standard_normal(n))
        s_fix = score.within_day_1d_slope(np.log(ts_fix), np.log(tl), days, w)
        self.assertLess(abs(s_fix["beta"]), 0.05)
        # Proportional: t_short = 0.7 * t_long * small noise
        ts_prop = 0.7 * tl * np.exp(0.01 * rng.standard_normal(n))
        s_prop = score.within_day_1d_slope(np.log(ts_prop), np.log(tl), days, w)
        self.assertAlmostEqual(s_prop["beta"], 1.0, delta=0.05)

    def test_paired_within_dep_exact_recovery(self):
        vals, tags, rstarts, depths = [], [], [], []
        for k in range(12):
            tg = f"t{k:02d}"
            base = 0.1 * k
            for _ in range(15):
                vals.append(base + 0.50)
                tags.append(tg)
                rstarts.append(0)
                depths.append(0.30)
            for _ in range(15):
                vals.append(base + 0.20)
                tags.append(tg)
                rstarts.append(1)
                depths.append(0.70)
        res = score.within_dep_paired(
            np.asarray(vals), np.asarray(tags), np.asarray(rstarts), np.asarray(depths),
            np.ones(len(vals), dtype=bool), 0.55, False,
        )
        self.assertEqual(res["n_deps"], 12)
        self.assertAlmostEqual(res["mean_diff"], -0.30, places=12)
        self.assertEqual(res["n_neg"], 12)
        self.assertLess(res["p_flip_2s"], 0.002)


if __name__ == "__main__":
    unittest.main()
