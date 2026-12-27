#!/usr/bin/env python3
"""Synthetic unit tests for experiments/norway-plateau-recharge-vs-doublets/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score as sc


class TestNorwayPlateauRechargeVsDoublets(unittest.TestCase):
    def test_pure_detector_time_walk_cancels_in_span2(self) -> None:
        rng = np.random.default_rng(1)
        m = 400
        ici_true = 0.02 + rng.normal(0.0, 0.001, size=m - 1)
        t_true = np.r_[0.0, np.cumsum(ici_true)]
        pp = 150.0 + rng.normal(0.0, 5.0, size=m)
        # Pure time-walk: 2.0 ms earlier per +10 dB -> 0.0002 s/dB
        t_obs = t_true - 0.0002 * (pp - 150.0)
        order = np.argsort(t_obs)
        t_obs, pp = t_obs[order], pp[order]
        res = sc.analyze_plateau_buzz(t_obs, pp, pp, np.zeros(m, dtype=np.int64), float(t_obs[0]), float(t_obs[-1]), jump_clean=False, do_extras=False)
        self.assertIsNotNone(res)
        assert res is not None
        self.assertAlmostEqual(res["g_prev"], -2.0, delta=0.15)
        self.assertAlmostEqual(res["g_next"], +2.0, delta=0.15)
        self.assertAlmostEqual(res["g_sum"], 0.0, delta=0.15)
        self.assertAlmostEqual(res["tw_est"], +2.0, delta=0.15)
        self.assertAlmostEqual(res["g_prev"] + res["g_next"], res["g_sum"], places=12)

    def test_pure_forward_pneumatic_recharge(self) -> None:
        rng = np.random.default_rng(2)
        m = 400
        pp = 150.0 + rng.normal(0.0, 5.0, size=m)
        # Pure forward recharge: +3.0 ms longer NEXT ICI per +10 dB -> 0.0003 s/dB
        ici = 0.025 + 0.0003 * (pp[:-1] - 150.0) + rng.normal(0.0, 0.0003, size=m - 1)
        t_obs = np.r_[0.0, np.cumsum(ici)]
        s90 = pp + rng.normal(0.0, 2.0, size=m)
        res = sc.analyze_plateau_buzz(t_obs, pp, s90, np.zeros(m, dtype=np.int64), float(t_obs[0]), float(t_obs[-1]), jump_clean=False, do_extras=True)
        self.assertIsNotNone(res)
        assert res is not None
        self.assertAlmostEqual(res["g_prev"], 0.0, delta=0.2)
        self.assertAlmostEqual(res["g_next"], +3.0, delta=0.2)
        self.assertAlmostEqual(res["g_sum"], +3.0, delta=0.2)
        self.assertAlmostEqual(res["g_lag2"], 0.0, delta=0.25)

    def test_hybrid_time_walk_and_recharge_identity(self) -> None:
        rng = np.random.default_rng(3)
        m = 400
        pp = 150.0 + rng.normal(0.0, 5.0, size=m)
        # Recharge +1.5 ms/10dB + time-walk 2.0 ms/10dB
        ici_true = 0.025 + 0.00015 * (pp[:-1] - 150.0) + rng.normal(0.0, 0.0003, size=m - 1)
        t_true = np.r_[0.0, np.cumsum(ici_true)]
        t_obs = t_true - 0.0002 * (pp - 150.0)
        res = sc.analyze_plateau_buzz(t_obs, pp, pp, np.zeros(m, dtype=np.int64), float(t_obs[0]), float(t_obs[-1]), jump_clean=False, do_extras=False)
        self.assertIsNotNone(res)
        assert res is not None
        self.assertAlmostEqual(res["g_prev"], -2.0, delta=0.2)
        self.assertAlmostEqual(res["g_next"], +3.5, delta=0.2)
        self.assertAlmostEqual(res["g_sum"], +1.5, delta=0.2)
        self.assertAlmostEqual(res["g_prev"] + res["g_next"], res["g_sum"], places=12)

    def test_all_verdict_branches(self) -> None:
        sp = {"n_tags": 28, "mean": 2.0, "p_tag": 0.001, "p_date": 0.002}
        sn = {"n_tags": 28, "mean": -2.0, "p_tag": 0.001, "p_date": 0.002}
        nl = {"n_tags": 28, "mean": 0.05, "p_tag": 0.5, "p_date": 0.6}
        self.assertEqual(sc.compute_verdict({"g_prev": sn, "g_next": sp, "g_sum": nl}), "PURE_DETECTOR_TIME_WALK")
        self.assertEqual(sc.compute_verdict({"g_prev": nl, "g_next": sp, "g_sum": sp}), "PURE_PNEUMATIC_RECHARGE")
        self.assertEqual(
            sc.compute_verdict(
                {
                    "g_prev": sn,
                    "g_next": {"n_tags": 28, "mean": 3.5, "p_tag": 0.001, "p_date": 0.002},
                    "g_sum": {"n_tags": 28, "mean": 1.5, "p_tag": 0.001, "p_date": 0.002},
                }
            ),
            "HYBRID_TIME_WALK_AND_RECHARGE",
        )
        self.assertEqual(sc.compute_verdict({"g_prev": sn, "g_next": nl, "g_sum": sn}), "REVERB_OR_BACKWARD_ONLY")
        self.assertEqual(sc.compute_verdict({"g_prev": nl, "g_next": nl, "g_sum": nl}), "MIXED_OR_NULL")


if __name__ == "__main__":
    unittest.main()
