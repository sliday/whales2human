"""Synthetic unit tests for s590z-terminal-pause-and-comeback."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import score


class TestS590ZConservation(unittest.TestCase):
    def test_exact_conservation_identity(self):
        rng = np.random.default_rng(7)
        n = 600
        cl = np.array([f"i{i % 12:02d}" for i in range(n)])
        term = rng.uniform(0.2, 3.0, size=n)
        ramp = rng.uniform(0.5, 4.0, size=n)
        pause = 5.0 - 0.7 * term + 0.3 * ramp + 0.2 * rng.standard_normal(n)
        X = np.column_stack((ramp, term))
        m = np.ones(n, dtype=bool)
        rp = score.within_cluster_ols(pause, X, cl, cl, m, ("ramp", "term"))
        rt = score.within_cluster_ols(term + pause, X, cl, cl, m, ("ramp", "term"))
        self.assertAlmostEqual(
            rt["coefs"]["term"]["beta"],
            1.0 + rp["coefs"]["term"]["beta"],
            places=12,
        )

    def test_fixed_timer_recovery(self):
        rng = np.random.default_rng(11)
        n = 600
        cl = np.array([f"i{i % 12:02d}" for i in range(n)])
        term = rng.uniform(0.5, 3.0, size=n)
        # Fixed refractory timer from plateau end: pause = 6.0 - term + noise
        pause = 6.0 - term + 0.1 * rng.standard_normal(n)
        X = term[:, None]
        m = np.ones(n, dtype=bool)
        rp = score.within_cluster_ols(pause, X, cl, cl, m, ("term",))
        rt = score.within_cluster_ols(term + pause, X, cl, cl, m, ("term",))
        self.assertLess(rp["coefs"]["term"]["ci95"][1], -0.9)
        self.assertLessEqual(rt["coefs"]["term"]["ci95"][0], 0.0)
        self.assertGreaterEqual(rt["coefs"]["term"]["ci95"][1], 0.0)

    def test_comeback_fe_recovery(self):
        rng = np.random.default_rng(19)
        n = 800
        cl = np.array([f"i{i % 16:02d}" for i in range(n)])
        x = rng.standard_normal((n, 2))
        fe = np.array([0.4 + 0.01 * (i % 16) for i in range(n)])
        y = fe + 0.15 * x[:, 0] + 0.05 * rng.standard_normal(n)
        r = score.within_cluster_ols(y, x, cl, cl, np.ones(n, dtype=bool), ("x0", "x1"))
        self.assertAlmostEqual(r["coefs"]["x0"]["beta"], 0.15, delta=0.02)
        self.assertLess(abs(r["coefs"]["x1"]["beta"]), 0.02)

    def test_zscore_masked_zero_mean(self):
        arr = np.array([1.0, 2.0, 3.0, 100.0])
        m = np.array([True, True, True, False])
        z = score.zscore_on(arr, m)
        self.assertAlmostEqual(float(np.mean(z[m])), 0.0, places=12)
        self.assertAlmostEqual(float(np.std(z[m])), 1.0, places=12)


if __name__ == "__main__":
    unittest.main()
