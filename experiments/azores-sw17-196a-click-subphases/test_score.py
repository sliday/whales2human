#!/usr/bin/env python3
"""Synthetic unit tests for Azores sw17_196a click-level sub-phase scorer."""

from __future__ import annotations

import os
import sys
import types
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402


class TestAzoresSubphases(unittest.TestCase):
    def test_segment_buzz_clicks_exact_phases(self) -> None:
        # 5 slow ramp intervals (0.10s = 10 Hz), 10 fast plateau intervals (0.01s = 100 Hz),
        # 5 slow terminal intervals (0.10s = 10 Hz).
        dts = [0.10] * 5 + [0.01] * 10 + [0.10] * 5
        t = np.concatenate([[0.0], np.cumsum(dts)])
        seg = score.segment_buzz_clicks(t, frac=0.70, smooth=True)
        self.assertIsNotNone(seg)
        assert seg is not None
        self.assertAlmostEqual(seg["ramp_s"], 0.50, places=9)
        self.assertAlmostEqual(seg["plat_s"], 0.10, places=9)
        self.assertAlmostEqual(seg["term_s"], 0.50, places=9)
        self.assertAlmostEqual(seg["click_span_s"], 1.10, places=9)

    def test_a1_norway_like_verdict(self) -> None:
        ms = {"coefs": {
            "log1p_term": {"beta": -0.60, "ci_lo": -0.90, "ci_hi": -0.30},
            "log1p_ramp": {"beta": 0.01, "ci_lo": -0.10, "ci_hi": 0.12},
            "depth_m": {"beta": -0.001, "ci_lo": -0.002, "ci_hi": -0.0002},
        }}
        mp = {"coefs": {
            "log1p_term": {"beta": -0.05, "ci_lo": -0.20, "ci_hi": 0.10},
            "log1p_ramp": {"beta": 0.15, "ci_lo": 0.05, "ci_hi": 0.25},
            "depth_m": {"beta": 0.0, "ci_lo": -0.001, "ci_hi": 0.001},
        }}
        v = score.compute_verdicts(ms, mp)
        self.assertEqual(v["A1_term_compartment"], "AZORES_NORWAY_LIKE")
        self.assertEqual(v["A2_ramp_sign"], "RAMP_NORWAY_LIKE")
        self.assertEqual(v["A4_depth_gradient"], "DEPTH_SHORTENS_SEARCH")

    def test_a1_dominica_like_verdict(self) -> None:
        ms = {"coefs": {
            "log1p_term": {"beta": -0.10, "ci_lo": -0.30, "ci_hi": 0.10},
            "log1p_ramp": {"beta": -0.18, "ci_lo": -0.30, "ci_hi": -0.06},
            "depth_m": {"beta": 0.0001, "ci_lo": -0.0005, "ci_hi": 0.0007},
        }}
        mp = {"coefs": {
            "log1p_term": {"beta": -0.75, "ci_lo": -1.00, "ci_hi": -0.50},
            "log1p_ramp": {"beta": 0.02, "ci_lo": -0.08, "ci_hi": 0.12},
            "depth_m": {"beta": 0.0, "ci_lo": -0.001, "ci_hi": 0.001},
        }}
        v = score.compute_verdicts(ms, mp)
        self.assertEqual(v["A1_term_compartment"], "AZORES_DOMINICA_LIKE")
        self.assertEqual(v["A2_ramp_sign"], "RAMP_DOMINICA_LIKE")
        self.assertEqual(v["A4_depth_gradient"], "DEPTH_NULL")

    def test_causal_clreg_pairing_and_identity(self) -> None:
        dts = [0.05] * 4 + [0.01] * 8 + [0.05] * 4
        t0 = 100.0 + np.concatenate([[0.0], np.cumsum(dts)])
        t1 = 120.0 + np.concatenate([[0.0], np.cumsum(dts)])
        b0 = types.SimpleNamespace(
            dive_no=1, bz_no=1, diurnal="day", start=float(t0[0]), end=float(t0[-1]),
            duration=float(t0[-1] - t0[0]), depth=500.0, bottom_dist=0.05, CLbz=t0,
        )
        b1 = types.SimpleNamespace(
            dive_no=1, bz_no=2, diurnal="night", start=float(t1[0]), end=float(t1[-1]),
            duration=float(t1[-1] - t1[0]), depth=510.0, bottom_dist=0.20, CLbz=t1,
        )
        # Regular clicks: one before b0.end (must be ignored), one at b0.end + 3.0, one after b1.end
        w1 = types.SimpleNamespace(dive_no=1, CLreg=np.array([99.0, float(t0[-1]) + 3.0, float(t1[-1]) + 4.0]))
        e1 = types.SimpleNamespace(dive_no=1, prey=np.array([[95.0, 0.05, -70.0], [105.0, 0.05, -70.0]], dtype=float))
        rows, counts = score.build_pairs([b1, b0], [w1], [e1], frac=0.70, smooth=True)
        self.assertEqual(counts["n_pairs"], 1)
        r = rows[0]
        self.assertAlmostEqual(r["pause_s"], 3.0, places=9)
        self.assertAlmostEqual(r["pause_s"] + r["next_search_s"], r["ttnb_s"], places=9)
        self.assertEqual(r["n_prey_10s"], 1)  # 95.0 is inside [90, 100); 105.0 excluded


if __name__ == "__main__":
    unittest.main()
