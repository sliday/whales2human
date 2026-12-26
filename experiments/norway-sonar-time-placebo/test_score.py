#!/usr/bin/env python3
"""Unit tests for experiments/norway-sonar-time-placebo/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score


class TestNorwaySonarTimePlacebo(unittest.TestCase):
    def test_balanced_halves_even_and_odd(self) -> None:
        ev = [{"t0": float(i * 100), "t1": float(i * 100 + 50), "d_total": float(i)} for i in range(4)]
        e, l = score.balanced_halves(ev)
        self.assertEqual([d["d_total"] for d in e], [0.0, 1.0])
        self.assertEqual([d["d_total"] for d in l], [2.0, 3.0])

        od = [{"t0": float(i * 100), "t1": float(i * 100 + 50), "d_total": float(i)} for i in range(5)]
        e5, l5 = score.balanced_halves(od)
        self.assertEqual([d["d_total"] for d in e5], [0.0, 1.0])
        self.assertEqual([d["d_total"] for d in l5], [3.0, 4.0])

    def test_additive_gap_label_identity(self) -> None:
        # Build synthetic dive with >= 20 clicks and >= 60 s valid span in <= 0.75 * max_z on both legs
        t_desc = np.cumsum(np.r_[0.0, np.full(15, 2.0), 4.0, np.full(15, 2.0), 5.0, np.full(12, 2.0)])
        z_desc = np.linspace(10.0, 400.0, len(t_desc))
        t_asc = t_desc[-1] + np.cumsum(np.r_[2.0, np.full(12, 2.0), 6.0, np.full(15, 2.0), 4.0, np.full(15, 2.0)])
        z_asc = np.linspace(390.0, 10.0, len(t_asc))
        td = np.r_[t_desc, t_asc]
        zd = np.r_[z_desc, z_asc]
        # Verify long gaps fall inside the <= 300 m transit band
        ev = {
            "buzz": [(float(t_desc[15]), float(t_desc[16]))],
            "sc_coda": [(float(t_asc[12]), float(t_asc[13]))],
            "rc": [(float(t_asc[28]), float(t_asc[29]))],
        }
        res = score.score_dive(td, zd, ev=ev)
        self.assertIsNotNone(res)
        total = sum(res[f"d_{c}"] for c in score.CATS)
        self.assertAlmostEqual(total, res["d_total"], places=14)
        self.assertNotAlmostEqual(res["d_buzz"], 0.0, places=6)
        self.assertNotAlmostEqual(res["d_sc_coda"], 0.0, places=6)
        self.assertNotAlmostEqual(res["d_rc_omit"], 0.0, places=6)

    def test_tag_fe_ols_separates_step_from_drift(self) -> None:
        # Plant pure drift: d = alpha_i + 0.02 * t_hours + 0.0 * is_post
        drift_data = {}
        for i, alpha in enumerate((-0.1, 0.05, 0.2)):
            drift_data[f"t{i}"] = [
                {"t_hours": float(h), "is_post": 1.0 if h >= 3.0 else 0.0, "d_total": alpha + 0.02 * h}
                for h in range(6)
            ]
        b_drift = score.tag_fe_ols(drift_data, ["is_post", "t_hours"])
        self.assertIsNotNone(b_drift)
        self.assertAlmostEqual(float(b_drift[0]), 0.0, places=12)
        self.assertAlmostEqual(float(b_drift[1]), 0.02, places=12)

        # Plant pure step: d = alpha_i + 0.12 * is_post + 0.0 * t_hours
        step_data = {}
        for i, alpha in enumerate((-0.05, 0.1, 0.3)):
            step_data[f"t{i}"] = [
                {"t_hours": float(h), "is_post": 1.0 if h >= 3.0 else 0.0, "d_total": alpha + (0.12 if h >= 3.0 else 0.0)}
                for h in range(6)
            ]
        b_step = score.tag_fe_ols(step_data, ["is_post", "t_hours"])
        self.assertIsNotNone(b_step)
        self.assertAlmostEqual(float(b_step[0]), 0.12, places=12)
        self.assertAlmostEqual(float(b_step[1]), 0.0, places=12)

    def test_screen_rejects_duplicate_and_bad_depth(self) -> None:
        t = np.arange(0.0, 200.0, 1.0)
        z = np.full(200, 100.0)
        dives = np.array([[0.0, 199.0, 1000.0, 1199.0]])
        minutes = np.column_stack([t, z, t + 1000.0])
        reason_dup, _ = score.screen_tag("sw19_243a", (t, z), dives, minutes)
        self.assertEqual(reason_dup, "duplicate")
        reason_ok, off = score.screen_tag("sw16_126a", (t, z), dives, minutes)
        self.assertIsNone(reason_ok)
        self.assertAlmostEqual(off, 1000.0, places=12)
        reason_bad, _ = score.screen_tag("sw16_126a", (t, z + 5.0), dives, minutes)
        self.assertEqual(reason_bad, "depth agreement")


if __name__ == "__main__":
    unittest.main()
