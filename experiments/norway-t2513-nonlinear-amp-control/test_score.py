#!/usr/bin/env python3
"""Synthetic unit tests for norway-t2513-nonlinear-amp-control/score.py."""
from __future__ import annotations

import unittest
import numpy as np

import score


def _make_plant(plant: str, seed: int = 1, n_runs: int = 20, per_run: int = 100) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    x = np.linspace(-1.0, 1.0, 40)
    trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
    gs, ps, ss, rids = [], [], [], []
    for r_i in range(n_runs):
        for _ in range(per_run):
            ph = int(rng.integers(2))
            if plant == "true_alt":
                g = trend * np.exp(0.12 * (-1.0) ** (np.arange(40) + ph))
                p = rng.normal(180.0, 3.0, size=41)
                s = p + 6.0 + rng.normal(0.0, 1.0, size=41)
                t = np.r_[0.0, np.cumsum(g)] + rng.uniform(-0.001, 0.001, 41)
            elif plant == "step":
                p = 180.0 + 5.0 * (-1.0) ** (np.arange(41) + ph) + rng.normal(0.0, 1.0, size=41)
                s = p + 6.0 + rng.normal(0.0, 0.5, size=41)
                jit = rng.uniform(-0.001, 0.001, 41)
                t = np.r_[0.0, np.cumsum(trend)] - 0.003 * (p > 180.0).astype(float) + jit
            else:
                p = 180.0 + 5.0 * (-1.0) ** (np.arange(41) + ph) + rng.normal(0.0, 1.0, size=41)
                s = p + 6.0 + rng.normal(0.0, 0.5, size=41)
                jit = rng.uniform(-0.001, 0.001, 41)
                t = np.r_[0.0, np.cumsum(trend)] - 0.0025 * np.tanh((p - 180.0) / 2.5) + jit
            og = np.diff(t[:34])
            if np.all((og >= 0.012) & (og <= 0.100)):
                gs.append(og)
                ps.append(p[:34])
                ss.append(s[:34])
                rids.append(r_i)
    return np.asarray(gs), np.asarray(ps), np.asarray(ss), np.asarray(rids, np.int64)


class TestNonlinearAmpControl(unittest.TestCase):
    def test_true_alt_preserved_all_cv_models(self) -> None:
        cv = score.cv_score_tag(*_make_plant("true_alt", seed=10))
        for k in ("sc_cv_linear", "sc_cv_cubic", "sc_cv_bin", "sc_cv_abs_cubic"):
            self.assertGreater(float(cv[k].mean()), 0.90)

    def test_step_threshold_timewalk_collapses_under_bin(self) -> None:
        cv = score.cv_score_tag(*_make_plant("step", seed=11))
        self.assertGreater(float(cv["sc_raw"].mean()), 0.70)
        self.assertLess(abs(float(cv["sc_cv_bin"].mean())), 0.10)

    def test_saturating_sigmoid_collapses_under_cubic_and_bin(self) -> None:
        cv = score.cv_score_tag(*_make_plant("sigmoid", seed=12))
        self.assertGreater(float(cv["sc_raw"].mean()), 0.70)
        self.assertLess(abs(float(cv["sc_cv_cubic"].mean())), 0.10)
        self.assertLess(abs(float(cv["sc_cv_bin"].mean())), 0.10)

    def test_flat_amp_parity_filter(self) -> None:
        rng = np.random.default_rng(13)
        x = np.linspace(-1.0, 1.0, 33)
        trend = 0.040 * np.exp(0.20 * x)
        g = np.tile(trend, (10, 1))
        p = np.full((10, 34), 180.0)
        # First 5 windows flat, last 5 alternating by 2 dB
        p[5:, ::2] += 2.0
        s = p + 6.0 + rng.normal(0.0, 0.0, size=(10, 34))
        cv = score.cv_score_tag(g, p, s, np.arange(10, dtype=np.int64))
        flat = (
            (np.abs(cv["d_p1"]) <= 0.15) & (np.abs(cv["d_p2"]) <= 0.15)
            & (np.abs(cv["d_s1"]) <= 0.15) & (np.abs(cv["d_s2"]) <= 0.15)
        )
        self.assertEqual(int(flat[:5].sum()), 5)
        self.assertEqual(int(flat[5:].sum()), 0)


if __name__ == "__main__":
    unittest.main()
