#!/usr/bin/env python3
"""Unit tests for experiments/norway-sonar-acute-decay/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score


class TestNorwaySonarAcuteDecay(unittest.TestCase):
    def test_partition_pre_strad_post(self) -> None:
        ds = [
            {"t0": 0.0, "t1": 100.0, "t_mid": 50.0, "d_total": 0.1},
            {"t0": 150.0, "t1": 250.0, "t_mid": 200.0, "d_total": 0.2},
            {"t0": 300.0, "t1": 400.0, "t_mid": 350.0, "d_total": 0.3},
            {"t0": 500.0, "t1": 600.0, "t_mid": 550.0, "d_total": 0.4},
        ]
        pre, post, strad = score.partition_dives(ds, 200.0)
        self.assertEqual([d["t0"] for d in pre], [0.0])
        self.assertEqual([d["t0"] for d in strad], [150.0])
        self.assertEqual([d["t0"] for d in post], [300.0, 500.0])

    def test_pseudo_cutoff_constant(self) -> None:
        ds = [
            {"t0": 0.0, "t1": 100.0, "t_mid": 100.0, "d_total": 0.0},
            {"t0": 1000.0, "t1": 1100.0, "t_mid": 1100.0, "d_total": 0.1},
        ]
        self.assertAlmostEqual(score.pseudo_cutoff(ds), 100.0 + 0.394 * 1000.0, places=12)

    def test_cumulative_son_before(self) -> None:
        starts = [10.0, 25.0, 50.0, 80.0]
        durs = [2.0, 3.0, 4.0, 5.0]
        n, dur = score.cumulative_son_before(starts, durs, 50.0)
        self.assertEqual(n, 2)
        self.assertAlmostEqual(dur, 5.0, places=12)

    def test_additive_gap_label_identity(self) -> None:
        t_desc = np.cumsum(np.r_[0.0, np.full(15, 2.0), 4.0, np.full(15, 2.0), 5.0, np.full(12, 2.0)])
        z_desc = np.linspace(10.0, 400.0, len(t_desc))
        t_asc = t_desc[-1] + np.cumsum(np.r_[2.0, np.full(12, 2.0), 6.0, np.full(15, 2.0), 4.0, np.full(15, 2.0)])
        z_asc = np.linspace(390.0, 10.0, len(t_asc))
        ev = {
            "buzz": [(float(t_desc[15]), float(t_desc[16]))],
            "sc_coda": [(float(t_asc[12]), float(t_asc[13]))],
            "rc": [(float(t_asc[28]), float(t_asc[29]))],
        }
        res = score.score_dive(np.r_[t_desc, t_asc], np.r_[z_desc, z_asc], ev=ev)
        self.assertIsNotNone(res)
        self.assertAlmostEqual(sum(res[f"d_{c}"] for c in score.CATS), res["d_total"], places=14)


if __name__ == "__main__":
    unittest.main()
