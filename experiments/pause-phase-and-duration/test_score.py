#!/usr/bin/env python3
"""Unit tests for experiments/pause-phase-and-duration/score.py."""
from __future__ import annotations

import math
import unittest

import numpy as np

import score


class TestPausePhaseAndDuration(unittest.TestCase):
    def test_causal_phase_convention(self) -> None:
        """0 deg = peak, +90 deg = falling fastest, 180 deg = trough, 270 deg = rising fastest."""
        fs = 10.0
        f_s = 0.2
        om = 2.0 * math.pi * f_s
        t = np.arange(0, 600) / fs
        t0 = 30.0
        for deg in (0.0, 90.0, 180.0, 270.0):
            phi0 = math.radians(deg)
            pitch = 0.1 * np.cos(om * (t - t0) + phi0)
            got = score.causal_stroke_phase(pitch, t0, f_s, fs)
            self.assertIsNotNone(got)
            diff = abs((math.degrees(got) - deg + 180.0) % 360.0 - 180.0)
            self.assertLess(diff, 1e-6)

    def test_zero_future_leakage_in_phase(self) -> None:
        """Mutating pitch strictly after t0 by +1e6 leaves causal phase bit-identical."""
        fs = 10.0
        t = np.arange(0, 600) / fs
        t0 = 30.0
        pitch = 0.15 * np.cos(2.0 * math.pi * 0.18 * (t - t0) + 1.1)
        p_mut = pitch.copy()
        p_mut[int(round(t0 * fs)) + 1 :] += 1e6
        phi1 = score.causal_stroke_phase(pitch, t0, 0.18, fs)
        phi2 = score.causal_stroke_phase(p_mut, t0, 0.18, fs)
        self.assertEqual(phi1, phi2)

    def test_planted_phase_gated_loto(self) -> None:
        dz = [complex(0.5, 0.0) for _ in range(10)]
        _, r_loto, ang = score.loto_projected_coherence(dz)
        self.assertAlmostEqual(r_loto, 0.5, places=12)
        self.assertAlmostEqual(ang, 0.0, places=12)

    def test_fine_02s_zero_smoothing_leakage(self) -> None:
        """Perturbing samples >= t0 by +1e6 leaves [-2.0, 0.0) s raw & jerk bins bit-identical."""
        fs = 10.0
        n = 600
        t = np.arange(n) / fs
        pitch = 0.1 * np.sin(2.0 * math.pi * 0.2 * t)
        aw = np.column_stack([
            0.2 * np.sin(2.0 * math.pi * 0.2 * t),
            0.1 * np.cos(2.0 * math.pi * 0.2 * t),
            0.15 * np.sin(2.0 * math.pi * 0.4 * t),
        ])
        p_arr = np.linspace(100.0, 400.0, n)
        t0 = 30.0
        i0 = int(round(t0 * fs))
        pitch_m = pitch.copy(); pitch_m[i0:] += 1e6
        aw_m = aw.copy(); aw_m[i0:] += 1e6
        s1 = score.compute_signals(pitch, p_arr, fs, aw=aw)
        s2 = score.compute_signals(pitch_m, p_arr, fs, aw=aw_m)
        r1, j1 = score.fine_profile_02s(s1, t0, fs, has_jerk=True)
        r2, j2 = score.fine_profile_02s(s2, t0, fs, has_jerk=True)
        # First 10 bins cover [-2.0, 0.0) s (strictly before t0)
        self.assertEqual(r1[:10], r2[:10])
        self.assertEqual(j1[:10], j2[:10])


if __name__ == "__main__":
    unittest.main()
