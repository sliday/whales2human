#!/usr/bin/env python3
"""Synthetic unit tests for azores-t2513-phase-transfer/score.py."""
from __future__ import annotations

import unittest
import numpy as np

import score


class TestAzoresT2513Transfer(unittest.TestCase):
    def test_alternating_plant_scores_high(self) -> None:
        rng = np.random.default_rng(1)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
        scs = []
        for _ in range(300):
            ph = int(rng.integers(2))
            g = trend * np.exp(0.12 * (-1.0) ** (np.arange(33) + ph))
            t = np.r_[0.0, np.cumsum(g)] + rng.uniform(-0.001, 0.001, 34)
            obs = np.diff(t)
            if np.all((obs >= 0.012) & (obs <= 0.100)):
                scs.append(score.estimate_window(obs)[1])
        self.assertGreater(float(np.mean(scs)), 0.90)

    def test_null_plants_calibrated(self) -> None:
        g4, ok = score.calibrate()
        self.assertTrue(ok)
        for case in ("unchanged", "delete", "add"):
            self.assertLessEqual(abs(g4[case]["mean"]), 0.10)
        self.assertGreaterEqual(g4["alternating"]["mean"], 0.85)

    def test_omission_detector(self) -> None:
        g = np.full(33, 0.030)
        self.assertFalse(score.has_omission(g))
        g_om = g.copy()
        g_om[10] = 0.060  # exact 2.0x neighbor median
        self.assertTrue(score.has_omission(g_om))

    def test_echo_delay_fixed_vs_proportional(self) -> None:
        # Fixed delay d=0.018 s while period shifts 0.055 -> 0.085 s
        periods = np.linspace(0.055, 0.085, 17)
        g_fix = np.empty(33)
        g_fix[0::2] = 0.018
        g_fix[1::2] = periods[:16] - 0.018
        sg_f, *_ = score.estimate_window(g_fix)
        res_f = score.echo_delay_errors(g_fix, sg_f)
        self.assertIsNotNone(res_f)
        assert res_f is not None
        self.assertGreater(res_f[2], 0.15)  # fixed wins

        # Proportional short = 0.30 * period
        g_prop = np.empty(33)
        g_prop[0::2] = 0.30 * periods[:17]
        g_prop[1::2] = 0.70 * periods[:16]
        sg_p, *_ = score.estimate_window(g_prop)
        res_p = score.echo_delay_errors(g_prop, sg_p)
        self.assertIsNotNone(res_p)
        assert res_p is not None
        self.assertLess(res_p[2], -0.15)  # proportional wins


if __name__ == "__main__":
    unittest.main()
