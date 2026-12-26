#!/usr/bin/env python3
"""Unit tests for experiments/norway-buzz-dur-vs-pause/score.py."""
from __future__ import annotations

import math
import unittest

import numpy as np

import score


class TestNorwayBuzzDurVsPause(unittest.TestCase):
    def test_v_pre_immune_to_post_buzz_bend(self) -> None:
        # Active clicking at 1.0 m/s on t=0..15, then buzz [15, 25], then returns to same depth at t=30!
        # Chord speed v_span would be 0.0, whereas v_pre MUST remain 1.0 m/s!
        t = np.array([float(i) for i in range(0, 16)] + [30.0 + float(i) for i in range(0, 16)], dtype=np.float64)
        z = np.array([200.0 + float(i) for i in range(0, 16)] + [215.0 + float(i) for i in range(0, 16)], dtype=np.float64)
        evs = score.extract_events({"t1": (t, z)}, {"t1": [(15.0, 25.0, "BUZZ")]}, {"t1": math.inf})
        self.assertEqual(len(evs), 1)
        self.assertAlmostEqual(evs[0]["v_pre"], 1.0, places=12)
        self.assertAlmostEqual(evs[0]["v_post"], 1.0, places=12)
        self.assertAlmostEqual(evs[0]["braking"], 0.0, places=12)
        self.assertAlmostEqual(evs[0]["v_span"], 0.0, places=12)

    def test_continuous_ols_recovers_opposing_slopes(self) -> None:
        evs = []
        for tg, alpha in (("t1", 0.8), ("t2", 1.2)):
            for bd in (3.0, 6.0, 12.0):
                for pb in (0.5, 2.0, 6.0, 10.0):
                    v = alpha + 0.10 * math.log(bd) - 0.07 * math.log1p(pb)
                    evs.append({"tag": tg, "buzz_dur": bd, "post_pause": pb, "v_pre": v})
        res = score.continuous_ols(evs)
        self.assertAlmostEqual(res["beta_log_buzz_dur"], 0.10, places=12)
        self.assertAlmostEqual(res["beta_log1p_post_pause"], -0.07, places=12)
        self.assertAlmostEqual(res["per_tag_beta_b"]["mean"], 0.10, places=12)
        self.assertAlmostEqual(res["per_tag_beta_p"]["mean"], -0.07, places=12)

    def test_depth_matched_removes_confound(self) -> None:
        lo = [{"z_pre": 210.0, "v_pre": 1.5}, {"z_pre": 220.0, "v_pre": 1.5}, {"z_pre": 510.0, "v_pre": 0.4}, {"z_pre": 520.0, "v_pre": 0.4}, {"z_pre": 530.0, "v_pre": 0.4}]
        hi = [{"z_pre": 215.0, "v_pre": 1.5}, {"z_pre": 225.0, "v_pre": 1.5}, {"z_pre": 235.0, "v_pre": 1.5}, {"z_pre": 515.0, "v_pre": 0.4}, {"z_pre": 525.0, "v_pre": 0.4}]
        self.assertAlmostEqual(score.depth_matched_diff(lo, hi, "v_pre"), 0.0, places=12)

    def test_strict_buzz_excludes_uncertain(self) -> None:
        t = np.arange(0.0, 50.0, 1.0)
        z = 300.0 + t
        evs = score.extract_events({"t1": (t, z)}, {"t1": [(20.0, 25.0, "BUZZ?")]}, {"t1": math.inf}, strict_buzz=True)
        self.assertEqual(evs, [])


if __name__ == "__main__":
    unittest.main()
