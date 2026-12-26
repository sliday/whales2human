#!/usr/bin/env python3
"""Unit tests for experiments/norway-sonar-pause-asymmetry/score.py."""
from __future__ import annotations

import math
import unittest

import score


class TestNorwaySonarPauseAsymmetry(unittest.TestCase):
    def test_dive_period_non_straddling(self) -> None:
        self.assertEqual(score.dive_period(0.0, 100.0, math.inf), "no_son")
        self.assertEqual(score.dive_period(0.0, 99.0, 100.0, False), "pre")
        self.assertEqual(score.dive_period(100.0, 200.0, 100.0, False), "post")
        self.assertEqual(score.dive_period(50.0, 150.0, 100.0, False), "straddle")
        self.assertEqual(score.dive_period(50.0, 150.0, 100.0, True), "pre")

    def test_acute_vs_late_and_additive_identity(self) -> None:
        rows = [
            {
                "tag": "t1", "t_start": 0.0, "t_end": 500.0, "first_son": 1000.0,
                "period_strict": "pre", "period_incl": "pre",
                "pf_desc": 0.10, "pf_asc": 0.30, "d_total": 0.20,
                "d_pure_silent": 0.15, "d_buzz": 0.02, "d_sc_coda": 0.02, "d_rc_omit": 0.01,
            },
            {
                "tag": "t1", "t_start": 1200.0, "t_end": 1800.0, "first_son": 1000.0,
                "period_strict": "post", "period_incl": "post",
                "pf_desc": 0.12, "pf_asc": 0.37, "d_total": 0.25,
                "d_pure_silent": 0.18, "d_buzz": 0.03, "d_sc_coda": 0.03, "d_rc_omit": 0.01,
            },
            {
                "tag": "t1", "t_start": 30000.0, "t_end": 30600.0, "first_son": 1000.0,
                "period_strict": "post", "period_incl": "post",
                "pf_desc": 0.10, "pf_asc": 0.20, "d_total": 0.10,
                "d_pure_silent": 0.08, "d_buzz": 0.01, "d_sc_coda": 0.01, "d_rc_omit": 0.00,
            },
        ]
        ac = score.eval_paired(rows, post_mode="acute")
        self.assertAlmostEqual(ac["delta_d_total"]["mean"], 0.05, places=12)
        sum_cat = sum(ac[f"delta_d_{c}"]["mean"] for c in score.CATS)
        self.assertAlmostEqual(sum_cat, ac["delta_d_total"]["mean"], places=12)
        lt = score.eval_paired(rows, post_mode="late")
        self.assertAlmostEqual(lt["delta_d_total"]["mean"], -0.10, places=12)

    def test_classify_baseline_invariant(self) -> None:
        prim = {
            "delta_d_total": {"mean": 0.01, "p": 0.70},
            "date_delta_d_total": {"mean": 0.01, "p": 0.70},
            "pre_d_total": {"mean": 0.18, "p": 0.0005},
        }
        self.assertEqual(score.classify(prim), "BASELINE_INVARIANT")


if __name__ == "__main__":
    unittest.main()
