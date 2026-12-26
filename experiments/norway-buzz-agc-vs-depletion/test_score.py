#!/usr/bin/env python3
"""Synthetic unit tests for experiments/norway-buzz-agc-vs-depletion/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score as sc


def _make_buzz_times() -> np.ndarray:
    ici_r = np.linspace(0.12, 0.02, 25)
    ici_p = 0.015 + 0.004 * np.sin(np.linspace(0.0, 6.0 * np.pi, 60))
    ici_t = np.linspace(0.02, 0.10, 25)
    return np.r_[0.0, np.cumsum(np.r_[ici_r, ici_p, ici_t])]


class TestNorwayBuzzAgcVsDepletion(unittest.TestCase):
    def test_pure_agc_recovery(self) -> None:
        cl = _make_buzz_times()
        ici = np.diff(cl)
        pp = np.r_[160.0, 160.0 + 20.0 * np.log10(ici)]
        clip = np.zeros(len(cl), dtype=np.int64)
        res = sc.analyze_buzz(cl, pp, clip, frac=0.75)
        self.assertIsNotNone(res)
        assert res is not None
        self.assertAlmostEqual(res["b_ici"], 20.0, places=6)
        self.assertAlmostEqual(res["b_time"], 0.0, places=6)
        self.assertAlmostEqual(res["d_plat_adj"], 0.0, places=6)
        self.assertAlmostEqual(res["b_ici_plat"], 20.0, places=6)
        self.assertAlmostEqual(res["b_fd"], 20.0, places=6)

    def test_depletion_and_discrete_step_recovery(self) -> None:
        cl = _make_buzz_times()
        seg = sc.segment_buzz(cl, frac=0.75)
        self.assertIsNotNone(seg)
        assert seg is not None
        keep, _, ps, pe = seg
        tv = cl[keep][1:]
        u = (tv - cl[0]) / (cl[-1] - cl[0])
        ip = ((tv >= ps) & (tv <= pe)).astype(float)
        pp = np.r_[165.0, 165.0 - 6.0 * u - 3.0 * ip]
        clip = np.zeros(len(cl), dtype=np.int64)
        res = sc.analyze_buzz(cl, pp, clip, frac=0.75)
        self.assertIsNotNone(res)
        assert res is not None
        self.assertAlmostEqual(res["b_ici"], 0.0, places=5)
        self.assertAlmostEqual(res["b_time"], -6.0, places=5)
        self.assertAlmostEqual(res["d_plat_adj"], -3.0, places=5)
        self.assertLess(abs(res["b_fd"]), 3.0)
        # Pure continuous depletion (no discrete boundary step): b_fd is near 0
        pp_cont = np.r_[165.0, 165.0 - 6.0 * u]
        res_cont = sc.analyze_buzz(cl, pp_cont, clip, frac=0.75)
        self.assertIsNotNone(res_cont)
        assert res_cont is not None
        self.assertAlmostEqual(res_cont["b_fd"], 0.0, delta=0.2)

    def test_lead_lag_asymmetry_recovery(self) -> None:
        rng = np.random.default_rng(123)
        n = 200
        dL = rng.normal(0.0, 0.05, size=n)
        ici = 0.02 * (10.0 ** np.cumsum(0.1 * dL))
        ici = np.clip(ici, 0.008, 0.08)
        cl = np.r_[0.0, np.cumsum(ici)]
        dL_actual = np.diff(np.log10(ici))
        dp = np.zeros(n)
        dp[1:] = 15.0 * dL_actual + rng.normal(0.0, 0.05, size=n - 1)
        # Shift so dp[t] depends on dL[t-1]
        dp_lag = np.zeros(n)
        dp_lag[2:] = 15.0 * dL_actual[:-1] + rng.normal(0.0, 0.05, size=n - 2)
        pp = np.r_[155.0, 155.0 + np.cumsum(dp_lag)]
        clip = np.zeros(len(cl), dtype=np.int64)
        res = sc.analyze_buzz(cl, pp, clip, frac=0.75)
        self.assertIsNotNone(res)
        assert res is not None
        self.assertGreater(res["r_k-1"], 0.5)
        self.assertGreater(res["r_asym"], 0.4)

    def test_verdict_rules(self) -> None:
        sig_p = {"n_tags": 28, "mean": 10.0, "p_tag": 0.001, "p_date": 0.002}
        sig_n = {"n_tags": 28, "mean": -3.0, "p_tag": 0.001, "p_date": 0.002}
        null_d = {"n_tags": 28, "mean": 0.1, "p_tag": 0.5, "p_date": 0.6}
        p1 = {"b_ici": sig_p, "b_time": sig_n, "d_plat": sig_n, "d_plat_adj": sig_n, "attenuation_pct": 20.0}
        p2 = {"b_ici_plat": sig_p, "b_time_plat": sig_n}
        p3 = {"b_fd": sig_p}
        self.assertEqual(
            sc.compute_verdicts(p1, p2, p3),
            ("CONTINUOUS_AGC_CONFIRMED", "PNEUMATIC_DEPLETION_CONFIRMED", "RESIDUAL_DISCRETE_STEP"),
        )
        p1_exp = dict(p1)
        p1_exp["attenuation_pct"] = 75.0
        p2_part = {"b_ici_plat": null_d, "b_time_plat": null_d}
        self.assertEqual(
            sc.compute_verdicts(p1_exp, p2_part, p3),
            ("PARTIAL_AGC_ONLY", "PARTIAL_TIME_DRIFT", "EXPLAINED_BY_CONTINUOUS_FACTORS"),
        )
        p1_no = {"b_ici": null_d, "b_time": null_d, "d_plat": null_d, "d_plat_adj": null_d, "attenuation_pct": None}
        self.assertEqual(
            sc.compute_verdicts(p1_no, p2_part, {"b_fd": null_d}),
            ("NO_CONTINUOUS_AGC", "NO_PNEUMATIC_DEPLETION", "STEP_NOT_NEGATIVE"),
        )


if __name__ == "__main__":
    unittest.main()
