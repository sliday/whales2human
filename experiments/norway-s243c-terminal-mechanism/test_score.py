#!/usr/bin/env python3
"""Synthetic unit tests for norway-s243c-terminal-mechanism/score.py."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402


def _make_buzz(t0: float, r_n: int, p_n: int, t_n: int, pp_plat: float, pp_term: float):
    dts = [0.10] * r_n + [0.02] * p_n + [0.08] * t_n
    t = np.empty(len(dts) + 1, dtype=np.float64)
    t[0] = t0
    t[1:] = t0 + np.cumsum(dts)
    pp = np.full(t.size, pp_plat, dtype=np.float64)
    pp[r_n + p_n + 1 :] = pp_term
    pp[:r_n] = pp_plat + 5.0
    s90 = pp - 2.0
    cl = np.zeros(t.size, dtype=np.float64)
    return t, pp, s90, cl


class TestTerminalMechanism(unittest.TestCase):
    def test_exact_level_indexing(self) -> None:
        t, pp, s90, cl = _make_buzz(100.0, 5, 10, 6, pp_plat=160.0, pp_term=167.5)
        seg = score.segment_with_levels(t, pp, s90, cl, frac=0.70)
        self.assertIsNotNone(seg)
        self.assertAlmostEqual(seg["plat_pp"], 160.0, places=10)
        self.assertAlmostEqual(seg["dpp_term"], 7.5, places=10)
        self.assertAlmostEqual(seg["last5_dpp"], 7.5, places=10)
        self.assertAlmostEqual(seg["ds90_term"], 7.5, places=10)
        self.assertEqual(seg["n_term_clicks"], 6)

    def test_m1_energy_mediation_vs_timing_independence(self) -> None:
        rng = np.random.default_rng(7)
        brows, clicks = [], {}
        for g in range(12):
            ind = f"sw17_{100 + g:03d}a"
            t = 50.0
            ts, pps, s9s, cls = [], [], [], []
            prev_ibi = None
            for _ in range(25):
                rn = int(rng.integers(5, 10))
                pn = int(rng.integers(8, 16))
                tn = int(rng.integers(5, 15))
                dpp = float(rng.uniform(-4.0, 8.0))
                tb, pb, sb, cb = _make_buzz(t, rn, pn, tn, float(rng.uniform(155, 170)), 0.0)
                plat_p = float(pb[rn + 2])
                pb[rn + pn + 1 :] = plat_p + dpp
                sb = pb - 2.0
                dur = float(tb[-1] - tb[0])
                term_s = tn * 0.08
                ibi_next = math.exp(4.0 - 0.70 * math.log1p(term_s) - 0.05 * dpp)
                pause = 2.0
                ts.append(tb); pps.append(pb); s9s.append(sb); cls.append(cb)
                brows.append({
                    "ind": ind, "sfromtot": repr(t), "duration": repr(dur),
                    "IBI": "NA" if prev_ibi is None else repr(prev_ibi),
                    "pausedurl": repr(pause), "depth_mean": repr(float(rng.uniform(200, 900))),
                    "odba_rms": repr(float(rng.uniform(1, 4))), "vspeed_mean": repr(float(rng.uniform(-1, 1))),
                    "pitch_var": repr(float(rng.uniform(0.01, 0.1))), "head_var": repr(float(rng.uniform(0.01, 0.1))),
                    "filtBool1": "TRUE", "buzztype": "deep",
                })
                prev_ibi = ibi_next
                t = float(tb[-1]) + pause + prev_ibi
            clicks[ind] = (np.concatenate(ts), np.concatenate(pps), np.concatenate(s9s), np.concatenate(cls))
        pairs, _ = score.build_pairs(brows, clicks)
        r_pp = score.fit_fe_ols(pairs, score.M1_PP_COLS, "log_next_ibi", "ind", "ind_eq")
        self.assertAlmostEqual(r_pp["beta"]["log1p_term"], -0.70, places=4)
        self.assertAlmostEqual(r_pp["beta"]["last5_dpp"], -0.05, places=4)

    def test_m2_tail_powers_up_recovery(self) -> None:
        rng = np.random.default_rng(19)
        brows, clicks = [], {}
        for g in range(12):
            ind = f"sw16_{120 + g:03d}a"
            t = 50.0
            ts, pps, s9s, cls = [], [], [], []
            prev_ibi = None
            for _ in range(25):
                rn = int(rng.integers(5, 10))
                pn = int(rng.integers(8, 16))
                tn = int(rng.integers(5, 20))
                term_s = tn * 0.08
                dpp = 3.5 * math.log1p(term_s)
                tb, pb, sb, cb = _make_buzz(t, rn, pn, tn, 160.0, 160.0 + dpp)
                ts.append(tb); pps.append(pb); s9s.append(sb); cls.append(cb)
                brows.append({
                    "ind": ind, "sfromtot": repr(t), "duration": repr(float(tb[-1] - tb[0])),
                    "IBI": "NA" if prev_ibi is None else repr(prev_ibi),
                    "pausedurl": "2.0", "depth_mean": repr(float(rng.uniform(200, 900))),
                    "odba_rms": repr(float(rng.uniform(1, 4))), "vspeed_mean": repr(float(rng.uniform(-1, 1))),
                    "pitch_var": repr(float(rng.uniform(0.01, 0.1))), "head_var": repr(float(rng.uniform(0.01, 0.1))),
                    "filtBool1": "TRUE", "buzztype": "deep",
                })
                prev_ibi = 30.0
                t = float(tb[-1]) + 2.0 + prev_ibi
            clicks[ind] = (np.concatenate(ts), np.concatenate(pps), np.concatenate(s9s), np.concatenate(cls))
        pairs, _ = score.build_pairs(brows, clicks)
        r_m2 = score.fit_fe_ols(pairs, score.BASE_COLS, "dpp_term", "ind", "ind_eq")
        self.assertAlmostEqual(r_m2["beta"]["log1p_term"], 3.5, places=6)

    def test_m4_ending_level_verdict(self) -> None:
        base = {"beta": {"log1p_term": -0.70}}
        m1_pp = {
            "beta": {"log1p_term": -0.68, "plat_pp": 0.0, "last5_dpp": -0.10},
            "dep_ci95": {"log1p_term": [-0.9, -0.4], "plat_pp": [-0.05, 0.05], "last5_dpp": [-0.15, -0.05]},
            "loio_max": {"log1p_term": -0.5},
        }
        m1_pp_dive = {
            "beta": {"last5_dpp": -0.09},
            "dep_ci95": {"last5_dpp": [-0.14, -0.04]},
        }
        m2 = {"dep_ci95": {"log1p_term": [1.0, 3.0]}, "loio_min": {"log1p_term": 1.2}}
        strata = {k: {"ibi_pp": {"beta": {"log1p_term": -0.6}, "dep_ci95": {"log1p_term": [-0.9, -0.2]}}} for k in ("shallow-sparse", "mid-active", "deep", "deep-descent")}
        v, att = score.compute_verdicts(base, m1_pp, m2, strata, m1_pp_dive, m1_pp, m1_pp_dive)
        self.assertEqual(v["M1"], "TIMING_INDEPENDENT_OF_ENERGY")
        self.assertEqual(v["M2"], "TAIL_POWERS_UP")
        self.assertEqual(v["M3"], "UNIFORM_ACROSS_MODES")
        self.assertEqual(v["M4"], "ENDING_LEVEL_PREDICTS_SEARCH")
        self.assertLess(att, 0.05)


if __name__ == "__main__":
    unittest.main()
