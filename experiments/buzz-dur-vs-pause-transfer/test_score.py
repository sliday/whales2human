#!/usr/bin/env python3
"""Unit tests for experiments/buzz-dur-vs-pause-transfer/score.py."""
from __future__ import annotations

import unittest

import score


class TestBuzzDurVsPauseTransfer(unittest.TestCase):
    def test_unit_fe_ols_recovers_opposing_slopes(self) -> None:
        # Plant alpha_U1 = 1.0, alpha_U2 = 1.5, beta_buzz_dur = +0.10, beta_post_pause = -0.07
        rows = []
        for u, a in (("U1", 1.0), ("U2", 1.5)):
            for bd, b1 in ((4.0, 0.0), (6.0, 1.0)):
                for pb, b2 in ((2.0, 0.0), (4.0, 1.0)):
                    rows.append({"unit": u, "buzz_dur": bd, "post_pause": pb, "speed3d": a + 0.10 * b1 - 0.07 * b2})
        res = score.unit_fe_ols(rows)
        self.assertAlmostEqual(res["beta_buzz_dur"], 0.10, places=12)
        self.assertAlmostEqual(res["beta_post_pause"], -0.07, places=12)
        self.assertAlmostEqual(res["per_unit_beta_buzz_dur"]["mean"], 0.10, places=12)
        self.assertAlmostEqual(res["per_unit_beta_post_pause"]["mean"], -0.07, places=12)

    def test_unit_split_pairing(self) -> None:
        rows = [
            {"unit": "U1", "buzz_dur": 3.0, "post_pause": 2.0, "speed3d": 1.0},
            {"unit": "U1", "buzz_dur": 6.0, "post_pause": 4.0, "speed3d": 1.3},
            {"unit": "U2", "buzz_dur": 4.0, "post_pause": 1.0, "speed3d": 2.0},  # unpaired -> excluded
        ]
        res = score.unit_split(rows, "buzz_dur", 5.0, ("speed3d",))
        self.assertEqual(res["n_units"], 1)
        self.assertAlmostEqual(res["d_speed3d"]["mean"], 0.3, places=12)

    def test_classify_rules(self) -> None:
        b = {"d_speed3d": {"mean": 0.1, "p": 0.02, "pos": 8, "n": 10}}
        p = {"d_speed3d": {"mean": -0.08, "p": 0.04, "neg": 8, "n": 10}}
        self.assertEqual(score.classify(b, p), "OPPOSING_EFFECTS_CONFIRMED")
        p2 = {"d_speed3d": {"mean": -0.05, "p": 0.2, "neg": 7, "n": 10}}
        self.assertEqual(score.classify(b, p2), "PARTIAL_TRANSFER")
        p3 = {"d_speed3d": {"mean": 0.02, "p": 0.5, "neg": 4, "n": 10}}
        self.assertEqual(score.classify(b, p3), "NOT_CONFIRMED")


if __name__ == "__main__":
    unittest.main()
