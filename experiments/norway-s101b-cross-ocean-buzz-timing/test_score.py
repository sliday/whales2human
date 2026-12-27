#!/usr/bin/env python3
"""Synthetic unit tests for norway-s101b-cross-ocean-buzz-timing/score.py."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402


def _make_row(
    ind: str,
    sfromtot: float,
    dur: float,
    ibi_prev: float | None,
    pause: float,
    depth: float,
    rmax: float = 50.0,
    repc: float = 2.0,
    odba: float = 2.0,
    vs: float = 0.2,
    pv: float = 0.03,
    hv: float = 0.05,
    ppeak: str = "175.0",
    filt: str = "TRUE",
    btype: str = "deep",
) -> dict[str, str]:
    return {
        "ind": ind,
        "sfromtot": repr(sfromtot),
        "duration": repr(dur),
        "IBI": "NA" if ibi_prev is None else repr(ibi_prev),
        "pausedurl": repr(pause),
        "rMax": repr(rmax),
        "repChange": repr(repc),
        "ppeak_max": ppeak,
        "odba_rms": repr(odba),
        "vspeed_mean": repr(vs),
        "pitch_var": repr(pv),
        "head_var": repr(hv),
        "depth_mean": repr(depth),
        "filtBool1": filt,
        "buzztype": btype,
    }


class TestScore(unittest.TestCase):
    def test_ibi_backward_accounting_and_ttnb(self) -> None:
        rows = [
            _make_row("sw01_001a", 100.0, 10.0, None, 5.0, 400.0),
            _make_row("sw01_001a", 155.0, 12.0, 40.0, 3.0, 420.0),
            _make_row("sw01_001a", 220.0, 8.0, 50.0, 4.0, 410.0),
        ]
        pairs, counts = score.build_pairs(rows, max_ttnb=600.0)
        self.assertEqual(counts["eligible_pairs"], 2)
        self.assertAlmostEqual(counts["identity"]["max_abs_diff"], 0.0, places=12)
        # Buzz 0's forward next_ibi is row 1's IBI (40.0), not row 0's NA.
        self.assertAlmostEqual(pairs[0]["next_ibi"], 40.0, places=12)
        self.assertAlmostEqual(pairs[0]["ttnb"], 45.0, places=12)
        self.assertIsNone(pairs[0]["prev_ibi"])
        self.assertAlmostEqual(pairs[1]["next_ibi"], 50.0, places=12)
        self.assertAlmostEqual(pairs[1]["prev_ibi"], 40.0, places=12)
        self.assertAlmostEqual(pairs[1]["ttnb"], 53.0, places=12)

    def test_weighted_fe_slope_recovery_and_inf_ppeak_guard(self) -> None:
        rng = np.random.default_rng(7)
        rows = []
        true_depth_beta = -0.0012
        true_dur_beta = 0.25
        for g in range(12):
            ind = f"sw17_{100 + g:03d}a"
            fe = rng.normal(3.5, 0.3)
            t = 100.0
            prev_ibi = None
            n_buzz = 20 if g < 6 else 50
            for k in range(n_buzz):
                depth = float(rng.uniform(100.0, 1200.0))
                dur = float(rng.uniform(3.0, 30.0))
                rmax = float(rng.uniform(20.0, 80.0))
                repc = float(rng.uniform(0.0, 8.0))
                odba = float(rng.uniform(0.5, 5.0))
                vs = float(rng.uniform(-1.5, 1.5))
                pv = float(rng.uniform(0.01, 0.2))
                hv = float(rng.uniform(0.01, 0.2))
                ppeak = "-Inf" if (k == 0 and g == 0) else "175.0"
                pause = float(math.exp(1.0 + true_dur_beta * math.log1p(dur) + 0.0001 * depth) - 0.1)
                if k > 0:
                    prev_depth = float(rows[-1]["depth_mean"])
                    prev_dur = float(rows[-1]["duration"])
                    prev_pause = float(rows[-1]["pausedurl"])
                    ttnb = float(math.exp(fe + true_depth_beta * prev_depth + 0.1 * math.log1p(prev_dur)))
                    prev_ibi = max(1.0, ttnb - prev_pause)
                    t = float(rows[-1]["sfromtot"]) + prev_dur + prev_pause + prev_ibi
                rows.append(_make_row(ind, t, dur, prev_ibi, pause, depth, rmax, repc, odba, vs, pv, hv, ppeak=ppeak))
        pairs, _ = score.build_pairs(rows, max_ttnb=None)
        res_ttnb = score.fit_fe_ols(pairs, score.P1_COLS, "log_ttnb", "ind_eq", do_bootstrap=False, do_loio=False)
        res_pause = score.fit_fe_ols(pairs, score.P1_COLS, "log_pause01", "ind_eq", do_bootstrap=False, do_loio=False)
        # Note max(1.0, ...) never triggers here since ttnb >> pause.
        self.assertAlmostEqual(res_ttnb["beta"]["depth_m"], true_depth_beta, places=4)
        self.assertAlmostEqual(res_pause["beta"]["log_dur"], true_dur_beta, places=6)
        self.assertIsNone(pairs[0]["ppeak_max"])

    def test_p3_wait_dominance_verdict(self) -> None:
        rng = np.random.default_rng(19)
        rows = []
        for g in range(10):
            ind = f"sw16_{120 + g:03d}a"
            t = 100.0
            prev_ibi = None
            depth = 500.0
            for k in range(30):
                dur = float(rng.uniform(4.0, 25.0))
                rmax = float(rng.uniform(25.0, 75.0))
                repc = float(rng.uniform(0.0, 6.0))
                odba = float(rng.uniform(0.8, 4.0))
                vs = float(rng.uniform(-1.0, 1.0))
                pv = float(rng.uniform(0.01, 0.15))
                hv = float(rng.uniform(0.01, 0.15))
                pause = float(rng.uniform(1.0, 8.0))
                if k > 0:
                    prev_pause = float(rows[-1]["pausedurl"])
                    prev_dur = float(rows[-1]["duration"])
                    prev_depth = float(rows[-1]["depth_mean"])
                    ttnb = float(rng.uniform(15.0, 200.0))
                    prev_ibi = ttnb - prev_pause
                    t = float(rows[-1]["sfromtot"]) + prev_dur + prev_pause + prev_ibi
                    depth = prev_depth + (math.exp(0.45 * math.log(ttnb)) - 1.0)
                rows.append(_make_row(ind, t, dur, prev_ibi, pause, depth, rmax, repc, odba, vs, pv, hv))
        pairs, _ = score.build_pairs(rows, max_ttnb=600.0)
        p1 = score.fit_fe_ols(pairs, score.P1_COLS, "log_ttnb", "ind_eq")
        p2 = score.fit_fe_ols(pairs, score.P1_COLS, "log_pause01", "ind_eq")
        p3 = score.fit_fe_ols(pairs, score.P3_COLS, "log_djump", "ind_eq")
        p4_recs, _ = score.prepare_p4_records(pairs)
        p4 = score.fit_fe_ols(p4_recs, score.P4_X_COLS, "z_log_dur_n", "ind_eq")
        self.assertAlmostEqual(p3["beta"]["log_ttnb"], 0.45, places=6)
        self.assertAlmostEqual(p3["beta"]["log_dur"], 0.0, places=6)
        verdicts = score.compute_verdicts(p1, p2, p3, p4)
        self.assertEqual(verdicts["P3"], "WAIT_DOMINATES_DEPTH_JUMP")

    def test_p4_carryover_recovery(self) -> None:
        rng = np.random.default_rng(42)
        rows = []
        rho = 0.35
        for g in range(12):
            ind = f"sw09_{140 + g:03d}a"
            t = 50.0
            ld = float(rng.normal(2.5, 0.2))
            prev_ibi = None
            for k in range(35):
                if k > 0:
                    prev_dur = float(rows[-1]["duration"])
                    prev_pause = float(rows[-1]["pausedurl"])
                    prev_ibi = 30.0
                    t = float(rows[-1]["sfromtot"]) + prev_dur + prev_pause + prev_ibi
                    ld = 2.5 + rho * (ld - 2.5) + float(rng.normal(0.0, 0.15))
                dur = max(0.5, math.exp(ld) - 1.0)
                rows.append(_make_row(
                    ind, t, dur, prev_ibi, 2.0,
                    float(rng.uniform(200.0, 900.0)),
                    float(rng.uniform(30.0, 70.0)),
                    float(rng.uniform(0.0, 5.0)),
                    float(rng.uniform(1.0, 4.0)),
                    float(rng.uniform(-1.0, 1.0)),
                    float(rng.uniform(0.01, 0.1)),
                    float(rng.uniform(0.01, 0.1)),
                ))
        pairs, _ = score.build_pairs(rows, max_ttnb=600.0)
        p4_recs, _ = score.prepare_p4_records(pairs)
        p4 = score.fit_fe_ols(p4_recs, score.P4_X_COLS, "z_log_dur_n", "ind_eq")
        self.assertGreater(p4["beta"]["z_log_dur_k"], 0.15)
        self.assertGreater(p4["dep_ci95"]["z_log_dur_k"][0], 0.05)


if __name__ == "__main__":
    unittest.main()
