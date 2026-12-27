#!/usr/bin/env python3
"""Synthetic unit tests for norway-echo-doublet-tag-audit/score.py."""
from __future__ import annotations

import unittest
import numpy as np

import score


def _build_echo_windows(rng: np.random.Generator, fixed_delay: bool, n_win: int = 200) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    gs, ps, ss = [], [], []
    for _ in range(n_win):
        # Period doubles smoothly across window so max(p1, p2) / min(p1, p2) >= 1.15
        periods = np.linspace(0.055, 0.085, 17)
        if fixed_delay:
            d = 0.018
            short = np.full(17, d)
        else:
            short = 0.30 * periods
        gaps = np.empty(33)
        gaps[0::2] = short[:17]
        gaps[1::2] = periods[:16] - short[:16]
        # Direct pulses at even marks (185 dB), quieter echoes at odd marks (175 dB)
        p = np.empty(34)
        p[0::2] = 185.0 + rng.normal(0.0, 0.3, 17)
        p[1::2] = 175.0 + rng.normal(0.0, 0.3, 17)
        s = p + 6.0 + rng.normal(0.0, 0.2, 34)
        if np.all((gaps >= 0.012) & (gaps <= 0.100)):
            gs.append(gaps)
            ps.append(p)
            ss.append(s)
    return np.asarray(gs), np.asarray(ps), np.asarray(ss)


class TestEchoDoubletTagAudit(unittest.TestCase):
    def test_fixed_delay_echo_signature(self) -> None:
        rng = np.random.default_rng(1)
        g, p, s = _build_echo_windows(rng, fixed_delay=True)
        sc = score.analyze_t2513_windows(g, p, s)
        self.assertGreater(float(np.nanmean(np.r_[sc["dp_open1"], sc["dp_open2"]])), 8.0)
        self.assertGreater(float(np.nanmean(sc["dfp_gap"])), 0.15)
        self.assertGreater(float(np.nanmean(sc["dfp_amp"])), 0.15)

    def test_proportional_doublet_signature(self) -> None:
        rng = np.random.default_rng(2)
        g, p, s = _build_echo_windows(rng, fixed_delay=False)
        sc = score.analyze_t2513_windows(g, p, s)
        self.assertGreater(float(np.nanmean(np.r_[sc["dp_open1"], sc["dp_open2"]])), 8.0)
        self.assertLess(float(np.nanmean(sc["dfp_gap"])), -0.15)

    def test_trigger_early_timewalk_has_negative_dp_open(self) -> None:
        rng = np.random.default_rng(3)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.045 * np.exp(0.20 * x)
        gs, ps, ss = [], [], []
        for _ in range(200):
            ph = int(rng.integers(2))
            p = 180.0 + 6.0 * (-1.0) ** (np.arange(34) + ph) + rng.normal(0.0, 0.3, 34)
            s = p + 6.0 + rng.normal(0.0, 0.2, 34)
            # Trigger-early: t_k = t_k* - alpha * p_k pulls loud click earlier -> shrinks preceding gap, lengthens next gap
            t = np.r_[0.0, np.cumsum(trend)] - 0.0005 * (p - 180.0)
            g = np.diff(t)
            if np.all((g >= 0.012) & (g <= 0.100)):
                gs.append(g)
                ps.append(p)
                ss.append(s)
        sc = score.analyze_t2513_windows(np.asarray(gs), np.asarray(ps), np.asarray(ss))
        self.assertLess(float(np.nanmean(np.r_[sc["dp_open1"], sc["dp_open2"]])), -8.0)

    def test_span2_and_perm_diff(self) -> None:
        rng = np.random.default_rng(4)
        ici = 0.030 + rng.normal(0.0, 0.0008, size=600)
        pp = rng.normal(180.0, 4.0, size=601)
        s90 = pp + 6.0 + rng.normal(0.0, 0.5, size=601)
        ck = np.zeros(601, np.int64)
        t = np.r_[0.0, np.cumsum(ici)] - 0.0005 * (pp - 180.0)
        res = score.analyze_plateau_buzz(t, pp, s90, ck, 0.0, float(t[-1]))
        self.assertIsNotNone(res)
        assert res is not None
        self.assertAlmostEqual(res["tw_est"], 5.0, delta=0.5)
        self.assertAlmostEqual(res["g_sum"], 0.0, delta=0.5)


if __name__ == "__main__":
    unittest.main()
