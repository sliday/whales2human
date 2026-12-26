#!/usr/bin/env python3
"""Unit tests for experiments/s590z-buzz-braking-regimes/score.py."""
from __future__ import annotations

import math
import unittest

import score


class TestS590ZBuzzBrakingRegimes(unittest.TestCase):
    def test_depth_matched_removes_confound(self) -> None:
        # Shallow (400 m) has speed3d=2.0, deep (700 m) has speed3d=1.0; identical within stratum!
        lo = [
            {"depth": 410.0, "speed3d": 2.0}, {"depth": 420.0, "speed3d": 2.0},
            {"depth": 710.0, "speed3d": 1.0}, {"depth": 720.0, "speed3d": 1.0}, {"depth": 730.0, "speed3d": 1.0},
        ]
        hi = [
            {"depth": 415.0, "speed3d": 2.0}, {"depth": 425.0, "speed3d": 2.0}, {"depth": 435.0, "speed3d": 2.0},
            {"depth": 715.0, "speed3d": 1.0}, {"depth": 725.0, "speed3d": 1.0},
        ]
        self.assertAlmostEqual(score.depth_matched_diff(lo, hi, "speed3d"), 0.0, places=12)

    def test_total_gap_and_transit_partition(self) -> None:
        rows = [
            {"id": "W1", "dep": "D1", "buzz_dur": 4.0, "post_pause": 2.5, "total_gap": 6.5, "depth": 500.0, "is_transit": True, "braking": -0.5, "speed3d": 1.2, "dir_flip": 0.0},
            {"id": "W1", "dep": "D1", "buzz_dur": 6.0, "post_pause": 4.0, "total_gap": 10.0, "depth": 500.0, "is_transit": True, "braking": -0.1, "speed3d": 1.6, "dir_flip": 1.0},
            {"id": "W1", "dep": "D1", "buzz_dur": 2.0, "post_pause": 1.0, "total_gap": 3.0, "depth": 900.0, "is_transit": False, "braking": -1.0, "speed3d": 0.5, "dir_flip": 1.0},
        ]
        res = score.eval_contrast(rows, ("braking", "speed3d", "dir_flip"), zone="transit")
        self.assertEqual(res["n_lo"], 1)
        self.assertEqual(res["n_hi"], 1)
        self.assertAlmostEqual(res["d_braking"]["mean"], 0.4, places=12)
        self.assertAlmostEqual(res["d_speed3d"]["mean"], 0.4, places=12)
        self.assertAlmostEqual(res["d_dir_flip"]["mean"], 1.0, places=12)
        bot = score.eval_contrast(rows, ("braking",), zone="bottom")
        self.assertEqual(bot["n_lo"], 0)
        self.assertEqual(bot["n_hi"], 0)

    def test_rad_to_deg_constant(self) -> None:
        self.assertAlmostEqual(math.pi * score.RAD2DEG, 180.0, places=12)

    def test_classify_branches(self) -> None:
        dswp = {
            "d_braking": {"mean": 0.2, "p": 0.001},
            "d_speed3d": {"mean": 0.2, "p": 0.001},
            "dm_braking": {"mean": 0.15, "p": 0.01},
            "dm_speed3d": {"mean": 0.15, "p": 0.01},
            "d_vspeed": {"mean": 0.1, "p": 0.02},
            "d_roll_deg": {"mean": 1.0, "p": 0.03},
            "d_dir_flip": {"mean": 0.05, "p": 0.2},
            "d_depth": {"mean": -20.0, "p": 0.01},
        }
        ceti = {
            "d_speed3d": {"mean": 0.1, "p": 0.04},
            "d_vspeed": {"mean": 0.05, "p": 0.2},
            "d_roll_deg": {"mean": 0.5, "p": 0.3},
            "d_dir_flip": {"mean": -0.01, "p": 0.8},
            "d_depth": {"mean": -15.0, "p": 0.1},
        }
        self.assertEqual(score.classify(dswp, ceti), ("BUZZ_SHORT_BRAKES_MORE", "TRANSFERRED"))


if __name__ == "__main__":
    unittest.main()
