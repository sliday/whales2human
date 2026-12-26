#!/usr/bin/env python3
"""Unit tests for experiments/s590z-buzz-phase-kinematics/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score


class TestS590ZBuzzPhaseKinematics(unittest.TestCase):
    def test_zscore_standardizes_ddof0(self) -> None:
        rows = [{"x": 1.0}, {"x": 2.0}, {"x": 3.0}, {"x": 4.0}]
        score.zscore_inplace(rows, ["x"])
        zs = np.array([r["z_x"] for r in rows])
        self.assertAlmostEqual(float(zs.mean()), 0.0, places=12)
        self.assertAlmostEqual(float(zs.std(ddof=0)), 1.0, places=12)

    def test_fe_ols_recovers_post_ramp_only_and_ramp_only(self) -> None:
        rng = np.random.default_rng(7)
        rows = []
        for g, alpha in enumerate((-0.5, 0.2, 0.8, 1.1)):
            for _ in range(30):
                zr = float(rng.normal())
                zp = float(rng.normal())
                rows.append(
                    {
                        "cluster": f"g{g}",
                        "z_r": zr,
                        "z_p": zp,
                        "y_post": alpha + 0.30 * zp,
                        "y_ramp": alpha + 0.25 * zr,
                    }
                )
        res_p = score.fe_ols_cluster_boot(
            rows, "y_post", ["z_r", "z_p"], "cluster", "cluster", rng, ("z_p", "z_r")
        )
        self.assertAlmostEqual(res_p["coefs"]["z_r"]["est"], 0.0, places=10)
        self.assertAlmostEqual(res_p["coefs"]["z_p"]["est"], 0.30, places=10)
        self.assertAlmostEqual(res_p["diff"]["est"], 0.30, places=10)

        res_r = score.fe_ols_cluster_boot(
            rows, "y_ramp", ["z_r", "z_p"], "cluster", "cluster", rng, ("z_p", "z_r")
        )
        self.assertAlmostEqual(res_r["coefs"]["z_r"]["est"], 0.25, places=10)
        self.assertAlmostEqual(res_r["coefs"]["z_p"]["est"], 0.0, places=10)
        self.assertAlmostEqual(res_r["diff"]["est"], -0.25, places=10)

    def test_paired_event_contrast(self) -> None:
        rows = [
            {"cluster": "c1", "flag": True, "v": 3.0},
            {"cluster": "c1", "flag": False, "v": 1.0},
            {"cluster": "c2", "flag": True, "v": 5.0},
            {"cluster": "c2", "flag": False, "v": 2.0},
            {"cluster": "c3", "flag": False, "v": 10.0},
        ]
        res = score.paired_event_contrast(rows, "flag", ["v"], np.random.default_rng(1))
        self.assertEqual(res["v"]["n_clusters"], 2)
        self.assertAlmostEqual(res["v"]["mean"], 2.5, places=12)

    def test_verdict_logic(self) -> None:
        pos = {"diff": {"est": 0.1, "ci95": [0.02, 0.2]}}
        neg = {"diff": {"est": -0.1, "ci95": [-0.2, -0.02]}}
        amb = {"diff": {"est": 0.05, "ci95": [-0.01, 0.11]}}
        self.assertEqual(score.compute_verdict(pos, pos), "POST_RAMP_CHASE_TRANSFERRED")
        self.assertEqual(score.compute_verdict(neg, neg), "RAMP_UP_APPROACH_TRANSFERRED")
        self.assertEqual(score.compute_verdict(pos, amb), "DSWP_ONLY_OR_OPPOSITE")
        self.assertEqual(score.compute_verdict(amb, pos), "SHARED_OR_MIXED")


if __name__ == "__main__":
    unittest.main()
