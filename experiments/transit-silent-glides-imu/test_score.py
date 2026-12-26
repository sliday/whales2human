"""Unit tests for experiments/transit-silent-glides-imu/score.py."""
import math
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


class TestTransitSilentGlidesIMU(unittest.TestCase):
    def test_ma_edge_matches_naive(self):
        rng = np.random.default_rng(7)
        x = rng.normal(size=200)
        got = score.ma_edge(x, 11)
        pad = np.pad(x, (5, 5), mode="edge")
        exp = np.array([np.mean(pad[i : i + 11]) for i in range(len(x))])
        np.testing.assert_allclose(got, exp, atol=1e-12)

    def test_planted_passive_glide_pause(self):
        fs = 10.0
        n = 4000
        t = np.arange(n) / fs
        pmask = (t >= 100.0) & (t < 120.0)
        amask = (t >= 20.0) & (t < 80.0)
        amp = np.where(pmask, 0.2, 1.0)
        sig = amp * np.sin(2.0 * np.pi * t / 4.0)
        odba = np.abs(sig)
        v_abs = np.full(n, 1.0)
        p = np.full(n, 300.0)
        d_od, d_dp, d_v = score.leg_contrast(pmask, amask, p, sig, v_abs, fs, odba=odba)
        self.assertAlmostEqual(d_od, math.log(0.2), delta=0.05)
        self.assertAlmostEqual(d_dp, math.log(0.2), delta=0.05)
        self.assertAlmostEqual(d_v, 0.0, places=12)

    def test_constant_stroking_active_pause_is_zero(self):
        fs = 10.0
        n = 4000
        t = np.arange(n) / fs
        pmask = (t >= 100.0) & (t < 120.0)
        amask = (t >= 20.0) & (t < 80.0)
        sig = np.sin(2.0 * np.pi * t / 4.0)
        odba = np.abs(sig)
        p = np.full(n, 300.0)
        v_abs = np.full(n, 1.0)
        d_od, d_dp, _ = score.leg_contrast(pmask, amask, p, sig, v_abs, fs, odba=odba)
        self.assertAlmostEqual(d_od, 0.0, delta=0.05)
        self.assertAlmostEqual(d_dp, 0.0, delta=0.05)

    def test_depth_matched_g1_removes_depth_gradient_confound(self):
        fs = 10.0
        n = 2000
        t = np.arange(n) / fs
        # Two strata: 100-150m has odba=1.0, 200-250m has odba=3.0 (regardless of pause/active!)
        p = np.where(t < 100.0, 120.0, 220.0)
        odba = np.where(p < 150.0, 1.0, 3.0)
        dpitch = odba.copy()
        v_abs = np.full(n, 1.0)
        # Put most pauses shallow and most active deep
        pmask = ((t >= 10.0) & (t < 30.0)) | ((t >= 110.0) & (t < 115.0))
        amask = ((t >= 40.0) & (t < 45.0)) | ((t >= 120.0) & (t < 160.0))
        d_raw, _, _ = score.leg_contrast(pmask, amask, p, dpitch, v_abs, fs, odba=odba, depth_match=False)
        d_dm, d_dp_dm, _ = score.leg_contrast(pmask, amask, p, dpitch, v_abs, fs, odba=odba, depth_match=True)
        self.assertLess(d_raw, -0.5)
        self.assertAlmostEqual(d_dm, 0.0, places=12)
        self.assertAlmostEqual(d_dp_dm, 0.0, places=12)

    def test_double_boundary_crossing_gives_no_false_pause(self):
        # Continuous 0.7 s clicks dipping below 0.75*max_z twice should produce 0 pause intervals
        t = np.arange(0.0, 200.0, 0.7)
        z = np.full_like(t, 100.0)
        z[(t >= 40) & (t <= 60)] = 900.0
        z[len(t) // 2] = 1000.0
        im = int(np.argmax(z))
        for tl, zl in ((t[: im + 1], z[: im + 1]), (t[im:], z[im:])):
            ml = zl <= 750.0
            dt = np.diff(tl)
            v = ml[:-1] & ml[1:]
            self.assertEqual(int(np.sum(v & (dt > 2.50))), 0)


if __name__ == "__main__":
    unittest.main()
