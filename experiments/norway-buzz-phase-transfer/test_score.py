#!/usr/bin/env python3
"""Unit tests for experiments/norway-buzz-phase-transfer/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score


class TestNorwayBuzzPhaseTransfer(unittest.TestCase):
    def test_segment_buzz_identity(self) -> None:
        icis = np.r_[np.full(20, 0.15), np.full(40, 0.02), np.full(10, 0.10)]
        cl = np.r_[0.0, np.cumsum(icis)]
        seg = score.segment_buzz(cl, frac=0.75)
        self.assertIsNotNone(seg)
        self.assertAlmostEqual(seg["ramp"] + seg["plat"] + seg["term"], seg["dur"], places=12)
        self.assertAlmostEqual(seg["plat"] + seg["term"], seg["post_ramp"], places=12)

    def test_fe_ols_recovery(self) -> None:
        rng = np.random.default_rng(19)
        rows = []
        for t, alpha in enumerate((-0.4, 0.1, 0.7)):
            for _ in range(25):
                zr = float(rng.normal())
                zp = float(rng.normal())
                rows.append({"tag": f"t{t}", "date": f"d{t}", "zr": zr, "zp": zp, "y": alpha + 0.15 * zr - 0.05 * zp})
        res = score.fe_ols_cluster_boot(rows, "y", ["zr", "zp"], rng, "tag", ("zp", "zr"))
        self.assertAlmostEqual(res["coefs"]["zr"]["est"], 0.15, places=10)
        self.assertAlmostEqual(res["coefs"]["zp"]["est"], -0.05, places=10)
        self.assertAlmostEqual(res["diff"]["est"], -0.20, places=10)

    def test_log1p_retains_zero_edge(self) -> None:
        seg = {"ramp": 0.0, "plat": 5.0, "term": 0.0, "post_ramp": 5.0}
        self.assertAlmostEqual(np.log1p(seg["ramp"]), 0.0, places=12)
        self.assertAlmostEqual(np.log1p(seg["term"]), 0.0, places=12)

    def test_verdicts(self) -> None:
        t1_ok = {"diff": {"est": -0.1, "ci95": [-0.2, -0.01], "boot_p": 0.01}}
        t3_ok = {"coefs": {"z_log_plat": {"est": 0.1}, "z_log_term": {"est": -0.2}}, "diff": {"est": -0.3, "ci95": [-0.4, -0.1]}}
        self.assertEqual(score.verdicts(t1_ok, t3_ok), ("TRANSFERRED_TO_NORWAY", "PAUSED_REPLICATED"))
        t1_no = {"diff": {"est": 0.05, "ci95": [-0.05, 0.15], "boot_p": 0.4}}
        t3_no = {"coefs": {"z_log_plat": {"est": -0.05}, "z_log_term": {"est": -0.2}}, "diff": {"est": -0.15, "ci95": [-0.3, 0.0]}}
        self.assertEqual(score.verdicts(t1_no, t3_no), ("NOT_TRANSFERRED", "PAUSED_NOT_REPLICATED"))


if __name__ == "__main__":
    unittest.main()
