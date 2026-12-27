#!/usr/bin/env python3
"""Synthetic unit tests for norway-s243c-click-subphases/score.py."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402


def _make_buzz_clicks(t0: float, ramp_dt: list[float], plat_dt: list[float], term_dt: list[float]) -> tuple[np.ndarray, np.ndarray]:
    dts = ramp_dt + plat_dt + term_dt
    ts = np.empty(len(dts) + 1, dtype=np.float64)
    ts[0] = t0
    ts[1:] = t0 + np.cumsum(dts)
    return ts, np.zeros_like(ts)


class TestS243CClickSubphases(unittest.TestCase):
    def test_smoothing_rejects_single_echo_outlier(self) -> None:
        ramp = [0.10] * 6
        plat = [0.02] * 12
        term = [0.08] * 6
        # Inject one bogus ultra-short echo interval inside the ramp
        ramp_with_spike = list(ramp)
        ramp_with_spike[2] = 0.005
        ts, cl = _make_buzz_clicks(100.0, ramp_with_spike, plat, term)
        seg_sm = score.segment_buzz_clicks(ts, cl, frac=0.70, smooth=True)
        seg_raw = score.segment_buzz_clicks(ts, cl, frac=0.70, smooth=False)
        self.assertIsNotNone(seg_sm)
        self.assertIsNotNone(seg_raw)
        # Smoothed rejects the spike and recovers exact plat = 12 * 0.02 = 0.24 s
        self.assertAlmostEqual(seg_sm["plat_s"], 0.24, places=10)
        self.assertAlmostEqual(seg_sm["ramp_s"] + seg_sm["plat_s"] + seg_sm["term_s"], seg_sm["click_span_s"], places=12)
        # Unsmoothed is fooled by the spike at index 2
        self.assertGreater(seg_raw["plat_s"], seg_sm["plat_s"])

    def test_c1_biology_vs_bin_artifact_verdicts(self) -> None:
        ibi_bio = {"beta": {"log1p_term": -0.8}, "dep_ci95": {"log1p_term": [-1.0, -0.5]}, "loio_max": {"log1p_term": -0.6}}
        ppos_bio = {"beta": {"log1p_term": -0.1, "log1p_ramp": 0.15}, "dep_ci95": {"log1p_term": [-0.3, 0.2], "log1p_ramp": [0.05, 0.25]}, "loio_max": {"log1p_term": 0.0}, "loio_min": {"log1p_ramp": 0.08}}
        c3 = {"dep_ci95": {"term_s": [-0.4, -0.1]}}
        ibi_dive = {"dep_ci95": {"log1p_term": [-0.9, -0.3]}}
        ppos_dive = {"dep_ci95": {"log1p_term": [-0.2, 0.3]}}
        v = score.compute_verdicts(ibi_bio, ppos_bio, c3, ibi_dive, ppos_dive)
        self.assertEqual(v["C1"], "BIOLOGY_SEARCH_CONFIRMED")
        self.assertEqual(v["C2"], "RAMP_PAUSE_SURVIVES_CLICKS")
        self.assertEqual(v["C3"], "PARTIAL_COMPENSATION")
        self.assertEqual(v["C4"], "DIVE_FE_CONFIRMS_C1")

        # Flip to pause-shift artifact
        ibi_null = {"beta": {"log1p_term": -0.1}, "dep_ci95": {"log1p_term": [-0.3, 0.2]}, "loio_max": {"log1p_term": 0.1}}
        ppos_neg = {"beta": {"log1p_term": -0.7, "log1p_ramp": 0.0}, "dep_ci95": {"log1p_term": [-0.9, -0.4], "log1p_ramp": [-0.1, 0.1]}, "loio_max": {"log1p_term": -0.5}, "loio_min": {"log1p_ramp": -0.05}}
        ppos_dive_neg = {"dep_ci95": {"log1p_term": [-0.8, -0.3]}}
        v2 = score.compute_verdicts(ibi_null, ppos_neg, c3, ibi_dive, ppos_dive_neg)
        self.assertEqual(v2["C1"], "BIN_ARTIFACT_PAUSE_SHIFT")
        self.assertEqual(v2["C2"], "RAMP_PAUSE_BIN_ARTIFACT")
        self.assertEqual(v2["C4"], "DIVE_FE_CONFIRMS_C1")

    def test_c2_ramp_pause_recovery(self) -> None:
        rng = np.random.default_rng(13)
        brows = []
        clicks = {}
        for g in range(12):
            ind = f"sw17_{100 + g:03d}a"
            t = 50.0
            ts_list = []
            prev_ibi = None
            for k in range(25):
                rn = int(rng.integers(4, 18))
                pn = int(rng.integers(6, 16))
                tn = int(rng.integers(4, 12))
                ts, _ = _make_buzz_clicks(t, [0.10] * rn, [0.02] * pn, [0.08] * tn)
                dur = float(ts[-1] - ts[0])
                ramp_s = rn * 0.10
                pause = math.exp(0.8 + 0.30 * math.log1p(ramp_s))
                ts_list.append(ts)
                brows.append({
                    "ind": ind, "sfromtot": repr(t), "duration": repr(dur),
                    "IBI": "NA" if prev_ibi is None else repr(prev_ibi),
                    "pausedurl": repr(pause), "depth_mean": repr(float(rng.uniform(200, 900))),
                    "odba_rms": repr(float(rng.uniform(1, 4))), "vspeed_mean": repr(float(rng.uniform(-1, 1))),
                    "pitch_var": repr(float(rng.uniform(0.01, 0.1))), "head_var": repr(float(rng.uniform(0.01, 0.1))),
                    "filtBool1": "TRUE", "buzztype": "deep",
                })
                prev_ibi = 30.0
                t = float(ts[-1]) + pause + prev_ibi
            all_t = np.concatenate(ts_list)
            clicks[ind] = (all_t, np.zeros_like(all_t))
        pairs, _ = score.build_pairs(brows, clicks)
        res = score.fit_fe_ols(pairs, score.X_COLS, "log_pause_pos", "ind", "ind_eq", do_bootstrap=False, do_loio=False)
        self.assertAlmostEqual(res["beta"]["log1p_ramp"], 0.30, places=5)

    def test_c3_fpe_identity(self) -> None:
        rng = np.random.default_rng(29)
        brows, clicks = [], {}
        for g in range(10):
            ind = f"sw16_{120 + g:03d}a"
            t = 50.0
            ts_list = []
            prev_ibi = None
            for _ in range(25):
                rn = int(rng.integers(4, 10))
                pn = int(rng.integers(6, 14))
                tn = int(rng.integers(4, 16))
                ts, _ = _make_buzz_clicks(t, [0.10] * rn, [0.02] * pn, [0.08] * tn)
                dur = float(ts[-1] - ts[0])
                pause = 6.0 - 0.25 * (tn * 0.08) + 0.15 * (rn * 0.10)
                ts_list.append(ts)
                brows.append({
                    "ind": ind, "sfromtot": repr(t), "duration": repr(dur),
                    "IBI": "NA" if prev_ibi is None else repr(prev_ibi),
                    "pausedurl": repr(pause), "depth_mean": repr(float(rng.uniform(200, 900))),
                    "odba_rms": repr(float(rng.uniform(1, 4))), "vspeed_mean": repr(float(rng.uniform(-1, 1))),
                    "pitch_var": repr(float(rng.uniform(0.01, 0.1))), "head_var": repr(float(rng.uniform(0.01, 0.1))),
                    "filtBool1": "TRUE", "buzztype": "deep",
                })
                prev_ibi = 25.0
                t = float(ts[-1]) + pause + prev_ibi
            all_t = np.concatenate(ts_list)
            clicks[ind] = (all_t, np.zeros_like(all_t))
        pairs, _ = score.build_pairs(brows, clicks)
        cp = score.fit_fe_ols(pairs, score.C3_COLS, "pausedurl", "ind", "ind_eq", do_bootstrap=False, do_loio=False)
        cf = score.fit_fe_ols(pairs, score.C3_COLS, "from_plat_end", "ind", "ind_eq", do_bootstrap=False, do_loio=False)
        self.assertAlmostEqual(cp["beta"]["term_s"], -0.25, places=6)
        self.assertAlmostEqual(cf["beta"]["term_s"] - cp["beta"]["term_s"], 1.0, places=12)


if __name__ == "__main__":
    unittest.main()
