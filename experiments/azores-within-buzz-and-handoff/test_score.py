#!/usr/bin/env python3
"""Synthetic unit tests for experiments/azores-within-buzz-and-handoff/score.py."""
from __future__ import annotations

import math
import unittest

import numpy as np

import score as sc


class TestAzoresWithinBuzzAndHandoff(unittest.TestCase):
    def test_within_buzz_step10_braking_and_pitch(self) -> None:
        fs = 25.0
        ds0 = 100.0
        t = np.arange(0.0, 20.0, 1.0 / fs)
        # ramp: [0, 6) vz=2.0 m/s, dp=1.0 deg/s; plat: [6, 14) vz=0.5, dp=4.0; term: [14, 20] vz=0.2, dp=2.0
        vz_prof = np.where(t < 6.0, 2.0, np.where(t < 14.0, 0.5, 0.2))
        dp_prof = np.where(t < 6.0, 1.0, np.where(t < 14.0, 4.0, 2.0))
        dep = np.cumsum(vz_prof) / fs
        pit = np.cumsum(dp_prof) / fs
        out = sc.within_buzz_diffs(dep, pit, ds0, fs, 100.0, 120.0, 106.0, 114.0, step=10)
        self.assertIsNotNone(out)
        assert out is not None
        self.assertAlmostEqual(out["vz_pr"], 0.5 - 2.0, delta=0.15)
        self.assertAlmostEqual(out["vz_tp"], 0.2 - 0.5, delta=0.15)
        self.assertAlmostEqual(out["dp_pr"], 4.0 - 1.0, delta=0.3)
        self.assertAlmostEqual(out["dp_tp"], 2.0 - 4.0, delta=0.3)

    def test_pre_buzz_prey_trace_selection_and_nan_dive(self) -> None:
        ok, tw = sc.find_pre_buzz_prey_twtt(float("nan"), 100.0)
        self.assertFalse(ok)
        self.assertIsNone(tw)

        traces = [
            np.array([[60.0, 0.08], [65.0, 0.07]]),   # too old (lag 35s)
            np.array([[75.0, 0.06], [85.0, 0.05]]),   # lag 15s
            np.array([[90.0, 0.04], [96.0, 0.032]]),  # closest lag 4s
            np.array([[97.0, 0.02], [102.0, 0.01]]),  # after buzz start
            np.array([[98.0, 0.00], [99.0, -0.01]]),  # non-positive twtt
        ]
        ok2, tw2 = sc.find_pre_buzz_prey_twtt(traces, 100.0, window_s=30.0)
        self.assertTrue(ok2)
        self.assertAlmostEqual(tw2, 0.032, places=12)

        single_2d = np.array([[80.0, 0.05], [92.0, 0.041]])
        ok3, tw3 = sc.find_pre_buzz_prey_twtt(single_2d, 100.0, window_s=30.0)
        self.assertTrue(ok3)
        self.assertAlmostEqual(tw3, 0.041, places=12)

    def test_fe_ols_diff_identity_and_mediation(self) -> None:
        rng = np.random.default_rng(7)
        rows = []
        for d in range(12):
            for _ in range(10):
                lt = float(rng.normal())
                dep = float(rng.normal())
                pre = float(rng.normal())
                lr = 0.8 * lt + 0.2 * dep + float(rng.normal(0.0, 0.05))
                lp = -0.3 * lt + 0.1 * pre + float(rng.normal(0.0, 0.05))
                rows.append(
                    {
                        "dive": f"d{d}",
                        "z_log_twtt": lt,
                        "z_depth": dep,
                        "z_pre_v": pre,
                        "log_ramp": lr,
                        "log_post_ramp": lp,
                        "log_ramp_minus_post": lr - lp,
                        "vertical_speed": 0.4 * lt + 0.02 * (lr - lp) + float(rng.normal(0.0, 0.02)),
                        "z_log_ramp": lr,
                        "z_log_post_ramp": lp,
                        "z_log_pause": float(rng.normal()),
                    }
                )
        x = ["z_log_twtt", "z_depth", "z_pre_v"]
        br = sc.fe_ols_cluster_boot(rows, "log_ramp", x, rng)
        bp = sc.fe_ols_cluster_boot(rows, "log_post_ramp", x, rng)
        bd = sc.fe_ols_cluster_boot(rows, "log_ramp_minus_post", x, rng)
        self.assertAlmostEqual(
            bd["coefs"]["z_log_twtt"]["est"],
            br["coefs"]["z_log_twtt"]["est"] - bp["coefs"]["z_log_twtt"]["est"],
            places=12,
        )
        # Confounded base vs mediated speed diff (post - ramp)
        sb = sc.fe_ols_cluster_boot(rows, "vertical_speed", ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause"], rng, ("z_log_post_ramp", "z_log_ramp"))
        sm = sc.fe_ols_cluster_boot(rows, "vertical_speed", ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause", "z_log_twtt"], rng, ("z_log_post_ramp", "z_log_ramp"))
        self.assertLess(sb["diff"]["est"], -0.3)
        self.assertGreater(sm["diff"]["est"], -0.1)

    def test_verdict_rules(self) -> None:
        vz_brake = {"mean": -0.1, "ci95": [-0.2, -0.02], "p_dive": 0.01}
        vz_flat = {"mean": -0.02, "ci95": [-0.1, 0.05], "p_dive": 0.4}
        t2_pass = {
            "test2a_ramp": {"coefs": {"z_log_twtt": {"est": 0.2, "boot_p": 0.01}}},
            "test2a_post": {"coefs": {"z_log_twtt": {"est": 0.0, "boot_p": 0.8}}},
            "test2a_diff": {"coefs": {"z_log_twtt": {"est": 0.2, "boot_p": 0.02}}},
            "test2b_speed_base": {"diff": {"est": -0.15, "boot_p": 0.01}},
            "test2b_speed_med": {"diff": {"est": -0.08, "boot_p": 0.12}},
            "test2b_speed_attenuation_pct": 46.7,
        }
        self.assertEqual(
            sc.compute_verdicts(vz_brake, t2_pass),
            ("WITHIN_BUZZ_BRAKING_TRANSFERRED", "RANGE_EXTENDS_RAMP", "HANDOFF_EXPLAINS_SPEED"),
        )
        t2_ind = {
            "test2a_ramp": {"coefs": {"z_log_twtt": {"est": 0.01, "boot_p": 0.8}}},
            "test2a_post": {"coefs": {"z_log_twtt": {"est": 0.02, "boot_p": 0.6}}},
            "test2a_diff": {"coefs": {"z_log_twtt": {"est": -0.01, "boot_p": 0.7}}},
            "test2b_speed_base": {"diff": {"est": -0.15, "boot_p": 0.01}},
            "test2b_speed_med": {"diff": {"est": -0.14, "boot_p": 0.01}},
            "test2b_speed_attenuation_pct": 6.7,
        }
        self.assertEqual(
            sc.compute_verdicts(vz_flat, t2_ind),
            ("WITHIN_BUZZ_FLAT_OR_UNDERPOWERED", "NO_HANDOFF_RANGE_EFFECT", "SPEED_INDEPENDENT_OF_HANDOFF"),
        )
        t2_up = dict(t2_ind)
        t2_up["test2b_speed_base"] = {"diff": {"est": -0.05, "boot_p": 0.20}}
        self.assertEqual(sc.compute_verdicts(vz_flat, t2_up)[2], "SUBSET_UNDERPOWERED_FOR_MEDIATION")
        self.assertTrue(math.isfinite(vz_brake["mean"]))


if __name__ == "__main__":
    unittest.main()
