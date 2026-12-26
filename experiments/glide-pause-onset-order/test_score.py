#!/usr/bin/env python3
"""Unit tests for experiments/glide-pause-onset-order/score.py."""
from __future__ import annotations

import math
import unittest

import numpy as np

import score


class TestGlidePauseOnsetOrder(unittest.TestCase):
    def test_zero_filter_leakage_across_t0(self) -> None:
        """Perturbing all IMU samples at >= t0 by +1e6 must leave pre-onset P bit-identical."""
        fs = 10.0
        n = 600
        t = np.arange(n) / fs
        pitch = 0.2 * np.sin(2.0 * math.pi * 0.25 * t)
        aw = np.column_stack([
            0.3 * np.sin(2.0 * math.pi * 0.25 * t),
            0.1 * np.cos(2.0 * math.pi * 0.25 * t),
            0.2 * np.sin(2.0 * math.pi * 0.5 * t),
        ])
        t0 = 30.0
        i0 = int(round(t0 * fs))
        pitch_mut = pitch.copy()
        aw_mut = aw.copy()
        pitch_mut[i0:] += 1e6
        aw_mut[i0:] += 1e6

        s1 = score.compute_signals(pitch, fs, aw)
        s2 = score.compute_signals(pitch_mut, fs, aw_mut)

        for key, mode in (("odba", "mean"), ("dpitch", "rms"), ("dpitch_raw", "mean")):
            v1 = score.window_stat(s1[key], t0 - 5.0, t0 - 1.2, fs, mode=mode)
            v2 = score.window_stat(s2[key], t0 - 5.0, t0 - 1.2, fs, mode=mode)
            self.assertIsNotNone(v1)
            self.assertEqual(v1, v2)

        # Mirror check: perturbing <= t0 must leave post-resume PO bit-identical
        pitch_pre = pitch.copy()
        aw_pre = aw.copy()
        pitch_pre[: i0 + 1] += 1e6
        aw_pre[: i0 + 1] += 1e6
        s3 = score.compute_signals(pitch_pre, fs, aw_pre)
        for key, mode in (("odba", "mean"), ("dpitch", "rms"), ("dpitch_raw", "mean")):
            v1 = score.window_stat(s1[key], t0 + 1.2, t0 + 5.0, fs, mode=mode)
            v3 = score.window_stat(s3[key], t0 + 1.2, t0 + 5.0, fs, mode=mode)
            self.assertIsNotNone(v1)
            self.assertEqual(v1, v3)

    def test_planted_stroke_leads_pause(self) -> None:
        """Stroke amplitude drops to 0.5x at t = t0 - 6.0 s (before last click t0 = 30 s)."""
        fs = 10.0
        n = 600
        t = np.arange(n) / fs
        amp = np.where(t < 24.0, 1.0, 0.5)
        pitch = amp * 0.2 * np.sin(2.0 * math.pi * 0.5 * t)
        sigs = score.compute_signals(pitch, fs)
        pre, inn, step = score.event_ratios(sigs["dpitch"], 30.0, "onset", fs, mode="rms")
        # 3.8 s window holds 1.9 cycles of 0.5 Hz (exact finite-window RMS within 0.03)
        self.assertAlmostEqual(pre, math.log(0.5), delta=0.03)
        self.assertAlmostEqual(inn, math.log(0.5), delta=0.03)
        self.assertAlmostEqual(step, 0.0, delta=0.01)

    def test_planted_pause_leads_stroke(self) -> None:
        """Stroke amplitude stays 1.0x up to t0 = 30 s, then drops to 0.5x strictly after."""
        fs = 10.0
        n = 600
        t = np.arange(n) / fs
        amp = np.where(t <= 30.0, 1.0, 0.5)
        pitch = amp * 0.2 * np.sin(2.0 * math.pi * 0.5 * t)
        sigs = score.compute_signals(pitch, fs)
        pre, inn, step = score.event_ratios(sigs["dpitch"], 30.0, "onset", fs, mode="rms")
        self.assertAlmostEqual(pre, 0.0, delta=0.03)
        self.assertAlmostEqual(inn, math.log(0.5), delta=0.03)
        self.assertAlmostEqual(step, math.log(0.5), delta=0.03)

    def test_raw_dpitch_exact(self) -> None:
        fs = 10.0
        pitch = np.array([0.0, 0.1, 0.3, 0.2, 0.2], dtype=np.float64)
        raw = score.compute_signals(pitch, fs)["dpitch_raw"]
        np.testing.assert_allclose(raw, [0.0, 1.0, 2.0, 1.0, 0.0], atol=1e-12)

    def test_event_selection_requires_clean_active_context(self) -> None:
        # Leg from 0..40s, active clicking at 1s steps except gap 20..28s, and a gap 10..13s (>2.5s)
        tl = np.array(
            list(range(0, 11)) + list(range(13, 21)) + list(range(28, 45)),
            dtype=np.float64,
        )
        # Need >= 20 clicks and span >= 60s: pad with 0..60 active tail
        tl = np.concatenate([np.arange(-30.0, 0.0, 1.0), tl, np.arange(45.0, 75.0, 1.0)])
        zl = np.full_like(tl, 300.0)
        onsets, resumes = score.find_leg_events(tl, zl, hi_z=500.0, gap_thr=5.0)
        # Onset at 20.0 has gap 10..13 inside [5, 20], so must be excluded!
        self.assertEqual(onsets, [])
        # Resume at 28.0 has contiguous 1s clicks on [28, 43], so must be kept!
        self.assertEqual(resumes, [(20.0, 28.0)])


if __name__ == "__main__":
    unittest.main()
