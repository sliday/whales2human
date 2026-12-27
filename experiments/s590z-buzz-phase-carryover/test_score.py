"""Synthetic unit tests for s590z-buzz-phase-carryover."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import score


class TestS590ZCarryover(unittest.TestCase):
    def test_turn_around_fe_recovery(self):
        rng = np.random.default_rng(7)
        n = 800
        cl = np.array([f"i{i % 16:02d}" for i in range(n)])
        X = rng.standard_normal((n, 2))
        fe = np.array([0.4 + 0.01 * (i % 16) for i in range(n)])
        y = fe + 0.12 * X[:, 1] + 0.04 * rng.standard_normal(n)
        r = score.within_cluster_ols(y, X, cl, cl, np.ones(n, dtype=bool), ("x0", "x1"))
        self.assertAlmostEqual(r["coefs"]["x1"]["beta"], 0.12, delta=0.02)
        self.assertLess(abs(r["coefs"]["x0"]["beta"]), 0.02)

    def test_depth_jump_wait_control(self):
        rng = np.random.default_rng(11)
        n = 800
        cl = np.array([f"i{i % 16:02d}" for i in range(n)])
        plat = rng.uniform(0.0, 2.0, size=n)
        # Longer wait induced by plat; true |Δdepth| depends on wait only (+0.8), NOT plat
        log_ttnb = 3.0 + 0.5 * plat + 0.4 * rng.standard_normal(n)
        y = 0.8 * log_ttnb + 0.05 * rng.standard_normal(n)
        r_no = score.within_cluster_ols(y, plat[:, None], cl, cl, np.ones(n, dtype=bool), ("plat",))
        r_w = score.within_cluster_ols(y, np.column_stack((plat, log_ttnb)), cl, cl, np.ones(n, dtype=bool), ("plat", "wait"))
        self.assertGreater(r_no["coefs"]["plat"]["beta"], 0.30)
        self.assertLess(abs(r_w["coefs"]["plat"]["beta"]), 0.03)
        self.assertAlmostEqual(r_w["coefs"]["wait"]["beta"], 0.80, delta=0.03)

    def test_carryover_diagonal_and_switch(self):
        rng = np.random.default_rng(19)
        n = 800
        cl = np.array([f"i{i % 16:02d}" for i in range(n)])
        X = rng.standard_normal((n, 3))
        y_r1 = 0.30 * X[:, 0] - 0.25 * X[:, 2] + 0.05 * rng.standard_normal(n)
        r = score.within_cluster_ols(y_r1, X, cl, cl, np.ones(n, dtype=bool), ("r", "p", "t"))
        self.assertAlmostEqual(r["coefs"]["r"]["beta"], 0.30, delta=0.02)
        self.assertAlmostEqual(r["coefs"]["t"]["beta"], -0.25, delta=0.02)

    def test_pair_builder_respects_boundaries(self):
        ind = np.array(["a", "a", "a", "a", "b"])
        dive = np.array(["1", "1", "1", "2", "1"])
        bs = np.array([10.0, 20.0, 700.0, 710.0, 10.0])
        be = np.array([15.0, 25.0, 705.0, 715.0, 15.0])
        # Only (0, 1) qualifies: (1, 2) dt=680 > 600; (2, 3) different dive; (4) separate ind
        pairs = score.build_dswp_pairs(ind, dive, bs, be)
        self.assertEqual(pairs, [(0, 1, 10.0)])


if __name__ == "__main__":
    unittest.main()
