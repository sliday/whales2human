#!/usr/bin/env python3
"""Unit tests for experiments/azores-buzz-phase-transfer/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score


class TestAzoresBuzzPhaseTransfer(unittest.TestCase):
    def test_segment_buzz_identity(self) -> None:
        # 20 slow ramp clicks (0.15s), 40 fast plateau clicks (0.02s), 10 slow terminal clicks (0.10s)
        icis = np.r_[np.full(20, 0.15), np.full(40, 0.02), np.full(10, 0.10)]
        cl = np.r_[0.0, np.cumsum(icis)]
        seg = score.segment_buzz(cl, frac=0.75)
        self.assertIsNotNone(seg)
        self.assertAlmostEqual(seg["ramp"] + seg["plat"] + seg["term"], seg["dur"], places=12)
        self.assertAlmostEqual(seg["plat"] + seg["term"], seg["post_ramp"], places=12)
        self.assertGreater(seg["ramp"], 2.0)
        self.assertGreater(seg["plat"], 0.5)
        self.assertGreater(seg["term"], 0.5)

    def test_fe_ols_recovery(self) -> None:
        rng = np.random.default_rng(11)
        rows = []
        for d, alpha in enumerate((-1.0, 0.0, 1.0, 2.0)):
            for _ in range(15):
                zr = float(rng.normal())
                zp = float(rng.normal())
                rows.append({"dive": f"d{d}", "zr": zr, "zp": zp, "y": alpha + 0.2 * zr - 0.1 * zp})
        res = score.ols_cluster_boot(rows, "y", ["zr", "zp"], rng, use_fe=True, diff_pair=("zp", "zr"))
        self.assertAlmostEqual(res["coefs"]["zr"]["est"], 0.2, places=10)
        self.assertAlmostEqual(res["coefs"]["zp"]["est"], -0.1, places=10)
        self.assertAlmostEqual(res["diff"]["est"], -0.3, places=10)

    def test_verdict_logic(self) -> None:
        self.assertEqual(
            score.compute_verdict({"diff": {"est": -0.2, "ci95": [-0.3, -0.05], "boot_p": 0.01}}),
            "TRANSFERRED_TO_AZORES",
        )
        self.assertEqual(
            score.compute_verdict({"diff": {"est": -0.1, "ci95": [-0.25, 0.05], "boot_p": 0.20}}),
            "SAME_SIGN_UNDERPOWERED",
        )
        self.assertEqual(
            score.compute_verdict({"diff": {"est": 0.05, "ci95": [-0.1, 0.2], "boot_p": 0.50}}),
            "NOT_TRANSFERRED",
        )


if __name__ == "__main__":
    unittest.main()
