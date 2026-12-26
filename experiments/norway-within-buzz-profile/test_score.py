#!/usr/bin/env python3
"""Unit tests for experiments/norway-within-buzz-profile/score.py."""
from __future__ import annotations

import unittest

import numpy as np

import score


class TestNorwayWithinBuzzProfile(unittest.TestCase):
    def test_ltab_cancellation_and_tortuosity(self) -> None:
        # Goes down 1 m then back up 1 m -> net disp = 0, path = 2 m -> tortuosity = 1.0, mean_abs_vz = 2.0
        t = np.array([0.0, 0.5, 1.0])
        dur = np.array([0.5, 0.5, 0.5])
        dep = np.array([100.0, 101.0, 100.0])
        pp = np.array([170.0, 165.0, 160.0])
        sl = np.array([180.0, 175.0, 170.0])
        m = score.compute_ltab_metrics(t, dur, dep, pp, sl, ps=0.4, pe=0.9)
        self.assertIsNotNone(m)
        self.assertAlmostEqual(m["mean_abs_vz"], 2.0, places=12)
        self.assertAlmostEqual(m["v_tortuosity"], 1.0, places=12)
        # First interval mid = 0.25 (ramp), second interval mid = 0.75 (plat) -> vz_pr = 0
        self.assertAlmostEqual(m["vz_pr"], 0.0, places=12)
        # Bin mids: 0.25 (ramp, pp=170), 0.75 (plat, pp=165), 1.25 (term, pp=160)
        self.assertAlmostEqual(m["pp_lt_pr"], -5.0, places=12)
        self.assertAlmostEqual(m["pp_lt_tp"], -5.0, places=12)

    def test_within_buzz_phase_assignment(self) -> None:
        self.assertEqual(score.assign_phase(0.99, 1.0, 3.0), "ramp")
        self.assertEqual(score.assign_phase(1.00, 1.0, 3.0), "plat")
        self.assertEqual(score.assign_phase(3.00, 1.0, 3.0), "plat")
        self.assertEqual(score.assign_phase(3.01, 1.0, 3.0), "term")

    def test_unclipped_ppeak_filter(self) -> None:
        t = np.array([0.5, 1.5, 2.0, 3.5])
        pp = np.array([170.0, 199.0, 160.0, 155.0])
        clip = np.array([0, 1, 0, 0])
        pr, tp = score.unclipped_ppeak_diffs(t, pp, clip, ps=1.0, pe=3.0)
        self.assertAlmostEqual(pr, -10.0, places=12)
        self.assertAlmostEqual(tp, -5.0, places=12)

    def test_verdict_logic(self) -> None:
        a_ok = {"diff": {"est": -0.1, "ci95": [-0.2, -0.02], "boot_p": 0.01}}
        b_ok = {"diff": {"est": 0.05, "ci95": [0.01, 0.1]}}
        b_no = {"diff": {"est": 0.01, "ci95": [-0.02, 0.04]}}
        vz_br = {"mean": -0.1, "p_tag": 0.001, "p_date": 0.01}
        vz_fl = {"mean": -0.02, "p_tag": 0.2, "p_date": 0.3}
        self.assertEqual(score.compute_verdicts(a_ok, b_ok, vz_br), ("CANCELLATION_CONFIRMED", "WITHIN_BUZZ_BRAKING_CONFIRMED"))
        self.assertEqual(score.compute_verdicts(a_ok, b_no, vz_fl), ("SPEED_REVERSAL_CONFIRMED_NO_TORTUOSITY", "MIXED_OR_FLAT"))


if __name__ == "__main__":
    unittest.main()
