#!/usr/bin/env python3
"""Synthetic unit tests for s590z-search-interval-transfer/score.py."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402


def _row(
    ind: str,
    dive_id: str,
    t_start: float,
    ramp: float,
    plat: float,
    term: float,
    pause: float,
    depth: float,
    mrate: float = 50.0,
    xrate: float = 60.0,
) -> dict[str, str]:
    dur = ramp + plat + term
    return {
        "individual_id": ind,
        "dive_id": dive_id,
        "buzz_start_s": repr(t_start),
        "buzz_end_s": repr(t_start + dur),
        "ramp_up_duration_s": repr(ramp),
        "plateau_duration_s": repr(plat),
        "terminal_duration_s": repr(term),
        "buzz_duration_s": repr(dur),
        "post_buzz_pause_s": repr(pause),
        "avg_depth_m": repr(depth),
        "median_click_rate_hz": repr(mrate),
        "max_click_rate_hz": repr(xrate),
        "avg_speed_3d_m_s": "1.1",
        "avg_roll_speed_deg_s": "12.0",
        "pre_buzz_vertical_velocity_m_s": "0.1",
        "comeback_buzz": "False",
    }


class TestS590ZSearchTransfer(unittest.TestCase):
    def test_next_search_exact_accounting(self) -> None:
        rows = [
            _row("W01", "D1", 10.0, 1.0, 2.0, 1.0, 3.0, 500.0),
            _row("W01", "D1", 60.0, 1.5, 2.5, 0.5, 4.0, 520.0),
            _row("W01", "D2", 500.0, 1.0, 2.0, 1.0, 2.0, 600.0),
        ]
        pairs, counts = score.build_pairs(rows)
        self.assertEqual(counts["eligible_pairs"], 1)
        self.assertAlmostEqual(pairs[0]["ttnb"], 46.0, places=12)
        self.assertAlmostEqual(pairs[0]["next_search"], 43.0, places=12)

    def test_r1_term_shortens_search_recovery(self) -> None:
        rng = np.random.default_rng(5)
        rows = []
        for g in range(10):
            ind = f"W{g:02d}"
            for d in range(3):
                did = f"{ind}_T{d}"
                t = 100.0
                for _ in range(15):
                    ramp = float(rng.uniform(0.5, 4.0))
                    plat = float(rng.uniform(1.0, 6.0))
                    term = float(rng.uniform(0.2, 4.0))
                    pause = 3.0
                    search = math.exp(4.2 - 0.8 * math.log1p(term) + 0.1 * math.log1p(plat))
                    rows.append(_row(ind, did, t, ramp, plat, term, pause, float(rng.uniform(400, 900)), float(rng.uniform(40, 65)), float(rng.uniform(55, 80))))
                    t += (ramp + plat + term) + pause + search
        pairs, _ = score.build_pairs(rows)
        rs = score.fit_fe_ols(pairs, score.P_COLS, "log_next_search", "dive_id", "ind_eq")
        self.assertAlmostEqual(rs["beta"]["log1p_term"], -0.8, places=6)
        self.assertAlmostEqual(rs["beta"]["log1p_plat"], 0.1, places=6)

    def test_r2_ramp_extends_pause_recovery(self) -> None:
        rng = np.random.default_rng(9)
        rows = []
        for g in range(10):
            ind = f"W{g:02d}"
            for d in range(3):
                did = f"{ind}_T{d}"
                t = 100.0
                for _ in range(15):
                    ramp = float(rng.uniform(0.5, 5.0))
                    plat = float(rng.uniform(1.0, 6.0))
                    term = float(rng.uniform(0.2, 3.0))
                    pause = math.exp(1.0 + 0.22 * math.log1p(ramp))
                    rows.append(_row(ind, did, t, ramp, plat, term, pause, float(rng.uniform(400, 900)), float(rng.uniform(40, 65)), float(rng.uniform(55, 80))))
                    t += (ramp + plat + term) + pause + 50.0
        pairs, _ = score.build_pairs(rows)
        rp = score.fit_fe_ols(pairs, score.P_COLS, "log_pause", "dive_id", "ind_eq")
        self.assertAlmostEqual(rp["beta"]["log1p_ramp"], 0.22, places=6)
        self.assertGreater(rp["ind_ci95"]["log1p_ramp"][0], 0.20)

    def test_r4_true_dive_fe_reversal(self) -> None:
        rng = np.random.default_rng(17)
        rows = []
        for g in range(12):
            ind = f"W{g:02d}"
            for d in range(4):
                did = f"{ind}_T{d}"
                dive_p = float(rng.uniform(1.0, 8.0))
                t = 100.0
                for _ in range(7):
                    plat = max(0.5, dive_p + float(rng.normal(0.0, 0.3)))
                    rows.append(_row(ind, did, t, 1.0, plat, 0.5, 3.0, float(rng.uniform(400, 900)), float(rng.uniform(40, 65)), float(rng.uniform(55, 80))))
                    t += 1.0 + plat + 0.5 + 3.0 + 40.0
        pairs, _ = score.build_pairs(rows)
        r4 = score.prepare_r4_sample(pairs)
        ri = score.fit_fe_ols(r4, score.R4_DUR_COLS, "z_log_dur_n", "ind", "ind_eq")
        rd = score.fit_fe_ols(r4, score.R4_DUR_COLS, "z_log_dur_n", "dive_id", "ind_eq")
        self.assertGreater(ri["beta"]["z_log_dur_k"], 0.5)
        self.assertLess(rd["ind_ci95"]["z_log_dur_k"][1], 0.0)


if __name__ == "__main__":
    unittest.main()
