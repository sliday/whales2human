#!/usr/bin/env python3
"""Synthetic unit tests for norway-sel90-window-censoring/score.py."""
from __future__ import annotations

import unittest
import numpy as np

import score


def _make_buzz(rng: np.random.Generator, n: int = 800, ici_lo: float = 0.010, ici_hi: float = 0.090) -> tuple[np.ndarray, np.ndarray]:
    ici = np.exp(rng.uniform(np.log(ici_lo), np.log(ici_hi), size=n))
    cl = np.r_[0.0, np.cumsum(ici)]
    pp = rng.normal(180.0, 4.0, size=n + 1)
    return cl, pp


class TestNorwaySel90WindowCensoring(unittest.TestCase):
    def test_window_censoring_and_band_saturation(self) -> None:
        rng = np.random.default_rng(1)
        # Short ICIs saturate dur_proxy with log10(ICI_next); long ICIs (> 40 ms) flatten to 0.
        ici = np.exp(np.r_[
            rng.uniform(np.log(0.008), np.log(0.018), size=500),
            rng.uniform(np.log(0.050), np.log(0.120), size=500),
        ])
        cl = np.r_[0.0, np.cumsum(ici)]
        pp = rng.normal(180.0, 3.0, size=len(cl))
        ck = np.zeros(len(cl), dtype=np.int64)
        dur = np.full(len(cl), 6.0)
        # Window truncates when ici_next < 0.025 s
        inx = np.diff(cl)
        dur[:-1] += 10.0 * np.log10(np.minimum(inx, 0.025) / 0.025)
        dur += rng.normal(0.0, 0.05, size=len(cl))
        s90 = pp + dur

        _, bands = score.analyze_part1_buzz(cl, pp, s90, ck, 0.0, float(cl[-1]))
        self.assertIn("short", bands)
        self.assertIn("long", bands)
        self.assertGreater(bands["short"]["a_next"], 8.0)
        self.assertLess(abs(bands["long"]["a_next"]), 1.5)
        self.assertLess(abs(bands["short"]["a_prev"]), 1.5)

    def test_tail_contamination_from_prev_click(self) -> None:
        rng = np.random.default_rng(2)
        cl, pp = _make_buzz(rng, n=800, ici_lo=0.015, ici_hi=0.060)
        ck = np.zeros(len(cl), dtype=np.int64)
        dur = np.full(len(cl), 6.0)
        ipr = np.diff(cl)
        dur[1:] += 8.0 * np.log10(ipr) + rng.normal(0.0, 0.05, size=len(ipr))
        s90 = pp + dur

        r1a, _ = score.analyze_part1_buzz(cl, pp, s90, ck, 0.0, float(cl[-1]))
        self.assertIsNotNone(r1a)
        assert r1a is not None
        self.assertGreater(r1a["a_prev"], 6.5)
        self.assertLess(abs(r1a["a_next"]), 1.5)
        self.assertLess(r1a["a_asym"], -5.0)

    def test_t2513_pure_alternating_ppeak_timewalk_collapses(self) -> None:
        rng = np.random.default_rng(3)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
        gs, ps, ss = [], [], []
        for _ in range(300):
            ph = int(rng.integers(2))
            p = 180.0 + 5.0 * (-1.0) ** (np.arange(34) + ph) + rng.normal(0.0, 0.4, size=34)
            s = p + 6.0 + rng.normal(0.0, 0.2, size=34)
            t = np.r_[0.0, np.cumsum(trend)] - 0.0005 * (p - 180.0) + rng.uniform(-0.0001, 0.0001, 34)
            g = np.diff(t)
            if np.all((g >= 0.012) & (g <= 0.100)):
                gs.append(g)
                ps.append(p)
                ss.append(s)
        sc = score.score_t2513_arrays(np.asarray(gs), np.asarray(ps), np.asarray(ss))
        self.assertGreater(float(sc["sc_raw"].mean()), 0.85)
        self.assertLess(abs(float(sc["sc_resid_ppeak"].mean())), 0.10)
        self.assertLess(abs(float(sc["sc_resid_both"].mean())), 0.10)

    def test_t2513_true_alternation_survives_residualization(self) -> None:
        rng = np.random.default_rng(4)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
        gs, ps, ss = [], [], []
        for _ in range(300):
            ph = int(rng.integers(2))
            g_true = trend * np.exp(0.12 * (-1.0) ** (np.arange(33) + ph))
            p = rng.normal(180.0, 3.0, size=34)
            s = p + 6.0 + rng.normal(0.0, 1.0, size=34)
            t = np.r_[0.0, np.cumsum(g_true)] + rng.uniform(-0.001, 0.001, 34)
            g = np.diff(t)
            if np.all((g >= 0.012) & (g <= 0.100)):
                gs.append(g)
                ps.append(p)
                ss.append(s)
        sc = score.score_t2513_arrays(np.asarray(gs), np.asarray(ps), np.asarray(ss))
        self.assertGreater(float(sc["sc_raw"].mean()), 0.90)
        self.assertGreater(float(sc["sc_resid_ppeak"].mean()), 0.85)
        self.assertGreater(float(sc["sc_resid_both"].mean()), 0.80)


if __name__ == "__main__":
    unittest.main()
