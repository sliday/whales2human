import unittest
from fractions import Fraction as F

import numpy as np

# isort: split
import rough as r


class Test(unittest.TestCase):
    def test_fixed_direction(self):
        s = np.arange(1, 90) * (1 + 2j)
        z = np.column_stack([s, 2j * s])
        self.assertAlmostEqual(r.score(z), 0)
        self.assertAlmostEqual(r.score(z + r.delay(z, 8) / 4), 0)

    def test_phase_change_not_magnitude(self):
        z = np.ones((89, 2), complex)
        z[:, 1] = (-1) ** (np.arange(89) // 2)
        self.assertAlmostEqual(r.score(z), 1)
        self.assertAlmostEqual(r.score(abs(z)), 0)
        self.assertAlmostEqual(r.score(z * 3.0j), 1)
        self.assertAlmostEqual(r.score(z[:, ::-1]), 1)

    def test_stop_on_zero(self):
        with self.assertRaises(ValueError):
            r.score(np.zeros((89, 2)))

    def test_shift(self):
        a = np.zeros((240, 2))
        a[12, 0] = 1
        a[116, 1] = -0.57
        np.testing.assert_allclose(
            r.delay(r.fft(a), 5), r.fft(np.roll(a, 5, axis=0)), atol=1e-12
        )

    def test_edge_and_saturation(self):
        w = np.zeros((700, 2), dtype=np.int16)
        w[340] = [10, -11]
        w[350] = [-11, 10]
        self.assertEqual(r.cut(w, 340)[0], 340)
        self.assertIsNone(r.cut(w, 30))
        w[252, 0] = -32768
        self.assertIsNone(r.cut(w, 340))

    def test_isolated_boundary(self):
        self.assertFalse(r.isolated({1: 0, 2: 10000}, 1))
        self.assertTrue(r.isolated({1: 0, 2: 10001}, 1))

    def test_echo_and_donor(self):
        z = np.arange(1, 179).reshape(89, 2).astype(complex)
        y = z[::-1].copy()
        t = z[:, ::-1].copy()
        a, b, c = map(r.unit, (z, y, t))
        x, single, copy, mirror, other = r.arms(a, b, c, 8, 0.25)
        np.testing.assert_allclose(x - a, r.delay(b, 8) * 0.25)
        np.testing.assert_allclose(single, a)
        np.testing.assert_allclose(mirror, other)
        self.assertFalse(np.allclose(copy, mirror))

    def test_weighted_cutoff_and_ties(self):
        self.assertEqual(r.bound([(7, F(1, 10)), (6, F(1, 20)), (4, F(17, 20))]), 6)
        self.assertEqual(r.bound([(8, F(1, 20)), (8, F(1, 10)), (1, F(17, 20))]), 8)

    def test_holdout_controls_only(self):
        z = np.array([[9.0, 0.3, 0.4, 0.5, 1.0], [9.0, 0.2, 0.5, 0.3, 1.0]])
        self.assertEqual(r.train(z, [F(1), F(1)], ["h", "k"], "h"), 0.5)
        z[0] = 30
        self.assertEqual(r.train(z, [F(1), F(1)], ["h", "k"], "h"), 0.5)

    def test_rank_half(self):
        np.testing.assert_equal(
            r.ranks(np.array([[0.3, 0.5, 0.3, 0.1, 0.8]])), [[0, 0.5, 1, 0]]
        )

    def test_masses(self):
        keys = [("g", 1, 2), ("g", 1, 2), ("g", 3, 4), ("h", 5, 6)]
        self.assertEqual(r.pair_mass(keys), [F(1, 2), F(1, 2), F(1, 2), F(1)])

    def test_unequal_carrier_sides(self):
        z = np.ones((89, 2), complex)
        sides = [[(1, 3 * z), (2, z)], [(5, 3 * z), (6, 4 * z), (7, 5 * z)]]
        trials = list(r.combinations(sides))
        self.assertEqual(sum(x[-1] for x in trials), 1)
        self.assertEqual(len(trials), 33)
        self.assertEqual(trials[0][0], (0, 1, 5, 2, 2))
        self.assertEqual(trials[0][-1], F(1, 18))
        self.assertEqual(trials[-1][-1], F(1, 36))
        self.assertEqual(trials[-1][0], (1, 7, 2, 6, 8))

    def test_exclusive_boundary(self):
        x = np.array([[0.4, 0.4, 0.4, 0.3, 0.5], [0.3, 0.3, 0.4, 0.2, 0.6]])
        cuts, flags = r.held_flags(x, [F(1), F(1)], ["a", "b"])
        np.testing.assert_equal(cuts, [0.4, 0.4])
        np.testing.assert_equal(flags, [[False] * 4 + [True]] * 2)
