#!/usr/bin/env python3
"""Unit tests for experiments/global-pause-duration-regimes/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score


class TestGlobalPauseDurationRegimes(unittest.TestCase):
    def test_extract_kinematics_exact(self) -> None:
        # Linear descent at 1.0 m/s from t=0..30s, then pause [20, 28] (8s) dropping 16 m (2.0 m/s)
        tl = np.array([float(i) for i in range(0, 21)] + [28.0, 29.0], dtype=np.float64)
        zl = np.array([100.0 + float(i) for i in range(0, 21)] + [136.0, 137.0], dtype=np.float64)
        z_pre, v_pre, v_in = score.extract_event_kinematics(tl, zl, 20)
        # [20-15, 20-6] = [5, 14] -> depths 105..114 (mean 109.5), speed 1.0 m/s, pause speed 2.0 m/s
        self.assertAlmostEqual(z_pre, 109.5, places=12)
        self.assertAlmostEqual(v_pre, 1.0, places=12)
        self.assertAlmostEqual(v_in, 2.0, places=12)

    def test_depth_matched_removes_confound(self) -> None:
        # Pure depth confound: shallow (100 m) has v=2.0, deep (300 m) has v=0.5, identical within stratum!
        short_evs = [(110.0, 2.0, 2.0), (120.0, 2.0, 2.0), (310.0, 0.5, 0.5), (320.0, 0.5, 0.5), (330.0, 0.5, 0.5)]
        long_evs = [(115.0, 2.0, 2.0), (125.0, 2.0, 2.0), (135.0, 2.0, 2.0), (315.0, 0.5, 0.5), (325.0, 0.5, 0.5)]
        self.assertAlmostEqual(score.depth_matched_diff(short_evs, long_evs, 1), 0.0, places=12)

    def test_classify_gap_priority(self) -> None:
        buzz = [(10.0, 12.0)]
        sc = [(11.0, 14.0), (30.0, 32.0)]
        rc = [(50.0, 60.0)]
        self.assertEqual(score.classify_gap(12.5, 19.0, buzz, sc, rc, tol=1.0), "buzz")
        self.assertEqual(score.classify_gap(32.5, 39.0, buzz, sc, rc, tol=1.0), "sc_coda")
        self.assertEqual(score.classify_gap(52.0, 58.0, buzz, sc, rc, tol=1.0), "rc_omit")
        self.assertEqual(score.classify_gap(70.0, 77.0, buzz, sc, rc, tol=1.0), "pure_silent")

    def test_exclusions_complete(self) -> None:
        self.assertIn("sw16_134a", score.S06_EXCL)
        self.assertIn("sw16_134ad", score.S06_EXCL)
        self.assertIn("sw15_078b", score.S06_EXCL)
        self.assertIn("sw19_243a", score.DUP_EXCL)
        self.assertIn("sw05_199a", score.DUP_EXCL)
        self.assertEqual(len(score.S06_EXCL), 28)


if __name__ == "__main__":
    unittest.main()
