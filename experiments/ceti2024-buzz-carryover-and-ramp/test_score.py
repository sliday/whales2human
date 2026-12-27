#!/usr/bin/env python3
"""Synthetic unit tests for Project CETI 2024 carryover, ramp, depth & path scorer."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402


def _make_row(unit: str, dive: str, order: int, dur: float, ramp: float, pause: float, ttnb: float, dep: str = "600.0", path: str = "120.0") -> dict[str, str]:
    return {
        "unit_id": unit,
        "dive_id": dive,
        "buzz_order_in_dive": str(order),
        "has_kinematics": "True" if dep else "False",
        "buzz_duration_s": str(dur),
        "ramp_up_duration_s": str(ramp),
        "post_buzz_pause_s": str(pause),
        "time_to_next_buzz_s": str(ttnb),
        "median_click_rate_hz": "50.0",
        "max_click_rate_hz": "60.0",
        "depth_mean_m": dep,
        "speed_3d_mps": "1.5",
        "vertical_speed_mps": "0.8",
        "roll_speed_radps": "0.05",
        "path_to_next_buzz_m": path,
    }


class TestCeti2024(unittest.TestCase):
    def test_identities_and_post_ramp(self) -> None:
        raw = [
            _make_row("U1", "D1", 1, 6.0, 2.0, 1.5, 51.5, path="100.0"),
            _make_row("U1", "D1", 2, 4.0, 1.0, 2.0, 42.0, path=""),
        ]
        rows, counts = score.build_rows(raw, start_to_start=False)
        self.assertEqual(counts["ok_all"], 2)
        self.assertEqual(counts["ok_co"], 1)
        self.assertEqual(counts["ok_path"], 1)
        self.assertAlmostEqual(rows[0]["post_ramp_s"], 4.0, places=9)
        self.assertAlmostEqual(rows[0]["next_search_s"], 50.0, places=9)
        self.assertAlmostEqual(rows[0]["log_implied_speed"] + rows[0]["log_next_search"], rows[0]["log_path"], places=9)

    def test_start_to_start_excludes_nonpositive(self) -> None:
        raw = [_make_row("U1", "D1", 1, 10.0, 2.0, 2.0, 11.0)]  # 11 - 10 - 2 = -1 < 0
        rows, counts = score.build_rows(raw, start_to_start=True)
        self.assertEqual(len(rows), 0)
        self.assertEqual(counts["skipped_nonpos_search"], 1)

    def test_c1_collapses_verdict(self) -> None:
        cp = {"coefs": {"z_log_dur_k": {"beta": 0.15, "ci_lo": 0.05, "ci_hi": 0.25}}}
        cd = {"coefs": {"z_log_dur_k": {"beta": -0.18, "ci_lo": -0.30, "ci_hi": -0.05}}}
        ks = {"coefs": {
            "log1p_ramp": {"beta": -0.20, "ci_lo": -0.35, "ci_hi": -0.05},
            "depth_mean_m": {"beta": -0.001, "ci_lo": -0.002, "ci_hi": -0.0002},
        }}
        kp = {"coefs": {"log1p_ramp": {"beta": 0.02, "ci_lo": -0.10, "ci_hi": 0.14}}}
        v = score.compute_verdicts(cp, cd, ks, kp)
        self.assertEqual(v["C1_carryover_collapse"], "CARRYOVER_COLLAPSES_4FOR4")
        self.assertEqual(v["C2_ramp_compartment"], "RAMP_DOMINICA_REPLICATED")
        self.assertEqual(v["C3_depth_gradient"], "DEPTH_SHORTENS_4FOR4")

    def test_null_and_norway_like_verdicts(self) -> None:
        cp = {"coefs": {"z_log_dur_k": {"beta": 0.05, "ci_lo": -0.05, "ci_hi": 0.15}}}
        cd = {"coefs": {"z_log_dur_k": {"beta": -0.04, "ci_lo": -0.14, "ci_hi": 0.06}}}
        ks = {"coefs": {
            "log1p_ramp": {"beta": 0.01, "ci_lo": -0.10, "ci_hi": 0.12},
            "depth_mean_m": {"beta": 0.0001, "ci_lo": -0.0005, "ci_hi": 0.0007},
        }}
        kp = {"coefs": {"log1p_ramp": {"beta": 0.15, "ci_lo": 0.03, "ci_hi": 0.27}}}
        v = score.compute_verdicts(cp, cd, ks, kp)
        self.assertEqual(v["C1_carryover_collapse"], "CARRYOVER_SHIFTS_NEG_CI_SPANS0")
        self.assertEqual(v["C2_ramp_compartment"], "RAMP_NORWAY_LIKE")
        self.assertEqual(v["C3_depth_gradient"], "DEPTH_NULL")


if __name__ == "__main__":
    unittest.main()
