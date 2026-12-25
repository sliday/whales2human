"""Unit tests for experiments/transit-pause-buzz-decomp/score.py."""
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score


def make_dive(desc_pause_dt=0.7, asc_pause_dt=0.7, pause_every=5):
    ts, zs = [], []
    t_cur = 0.0
    t0 = t_cur
    k = 0
    while t_cur - t0 < 200.0:
        ts.append(t_cur)
        zs.append(500.0 * (t_cur - t0) / 200.0)
        k += 1
        t_cur += desc_pause_dt if (k % pause_every == 0) else 0.7
    ts.append(t_cur)
    zs.append(600.0)
    t_cur += 10.0
    t_a0 = t_cur
    k = 0
    while t_cur - t_a0 < 200.0:
        ts.append(t_cur)
        zs.append(500.0 * max(0.0, 1.0 - (t_cur - t_a0) / 200.0))
        k += 1
        t_cur += asc_pause_dt if (k % pause_every == 0) else 0.7
    return np.asarray(ts, dtype=np.float64), np.asarray(zs, dtype=np.float64)


class TestTransitPauseBuzzDecomp(unittest.TestCase):
    def test_merge_and_overlap_fraction(self):
        m = score.merge_intervals([(10.0, 14.0), (12.0, 16.0), (18.0, 20.0)])
        self.assertEqual(m, [(10.0, 16.0), (18.0, 20.0)])
        self.assertAlmostEqual(score.overlap_fraction(m, 10.0, 20.0), 0.8, places=12)
        self.assertAlmostEqual(score.overlap_fraction(m, 0.0, 5.0), 0.0, places=12)

    def test_double_boundary_crossing_zero_pause(self):
        # Continuous 0.7s clicks dipping below 0.75*max_z twice should produce 0.0 pauses.
        ts = np.arange(0.0, 280.0, 0.7)
        zs = np.full_like(ts, 100.0)
        zs[(ts >= 40) & (ts <= 60)] = 900.0
        zs[(ts >= 100) & (ts <= 120)] = 900.0
        zs[len(ts) // 2] = 1000.0
        zs[(ts >= 180) & (ts <= 200)] = 900.0
        im = int(np.argmax(zs))
        ann = {"buzz": [], "sc_coda": [], "rc": []}
        rd = score.leg_decomp(ts[: im + 1], zs[: im + 1] <= 750.0, ann, 2.50, 1.0)
        ra = score.leg_decomp(ts[im:], zs[im:] <= 750.0, ann, 2.50, 1.0)
        self.assertEqual(rd[1], 0.0)
        self.assertEqual(ra[1], 0.0)

    def test_planted_pure_buzz_ascent_and_additive_identity(self):
        t, z = make_dive(desc_pause_dt=0.7, asc_pause_dt=4.0, pause_every=10)
        im = int(np.argmax(z))
        # Annotate every ascent gap > 2.5s as BUZZ
        bz = [(float(t[im + k]), float(t[im + k + 1])) for k in range(len(t) - im - 1) if t[im + k + 1] - t[im + k] > 2.5]
        ann = {"buzz": score.merge_intervals(bz), "sc_coda": [], "rc": []}
        res = score.eval_cohort({"sw19_999a": (t, z)}, {"sw19_999a": {**ann, "first_son": float("inf"), "n_son": 0}})
        self.assertGreater(res["cats"]["buzz"]["mean"], 0.10)
        self.assertEqual(res["cats"]["pure_silent"]["mean"], 0.0)
        self.assertAlmostEqual(
            res["total"]["mean"],
            sum(res["cats"][c]["mean"] for c in score.CATS),
            places=12,
        )

    def test_planted_pure_silent_ascent_and_rc_omission(self):
        t, z = make_dive(desc_pause_dt=0.7, asc_pause_dt=4.0, pause_every=10)
        im = int(np.argmax(z))
        asc_gaps = [(float(t[im + k]), float(t[im + k + 1])) for k in range(len(t) - im - 1) if t[im + k + 1] - t[im + k] > 2.5]
        # Half RC omission, half pure silent
        rc = asc_gaps[: len(asc_gaps) // 2]
        ann = {"buzz": [], "sc_coda": [], "rc": score.merge_intervals(rc), "first_son": float("inf"), "n_son": 0}
        res = score.eval_cohort({"sw19_999a": (t, z)}, {"sw19_999a": ann})
        self.assertEqual(res["cats"]["buzz"]["mean"], 0.0)
        self.assertGreater(res["cats"]["rc_omit"]["mean"], 0.05)
        self.assertGreater(res["cats"]["pure_silent"]["mean"], 0.05)
        self.assertAlmostEqual(
            res["total"]["mean"],
            sum(res["cats"][c]["mean"] for c in score.CATS),
            places=12,
        )


if __name__ == "__main__":
    unittest.main()
