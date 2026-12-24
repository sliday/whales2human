import unittest
from fractions import Fraction
from pathlib import Path

import numpy as np


class Missing(unittest.TestCase):
    def test_boundary(self):
        self.assertTrue(
            Path(__file__).with_name("missing.py").exists(), "no candidate screen"
        )
        import missing as m

        a = (40000, 0, 41200)
        b = (60000, 0, 61200)
        donors = [
            (30000, 0, 31220),
            (340000, 0, 341180),
            (340001, 0, 341201),
            (50001, 0, 51201),
            (30001, 0, 31201),
            (80000, 0, 81221),
        ]
        events = [a, b] + donors
        levels = [100, 100, 100, 100, 100, 100, 128, 100]
        for check in (False, True):
            self.assertEqual(m.options(events, levels, a, b, check), donors[:2])

    def test_tie_block_at_cap(self):
        self.assertTrue(
            Path(__file__).with_name("missing.py").exists(), "no confidence bound"
        )
        import missing as m

        good = [(0.9, Fraction(1, 4)), (0.8, Fraction(1, 2)), (0.5, Fraction(0))]
        bad = [(0.85, Fraction(1, 10)), (0.8, Fraction(1, 10)), (0.8, Fraction(8, 10))]
        for check in (False, True):
            self.assertEqual(m.best(good, bad, check), Fraction(1, 4))
            self.assertEqual(m.best(good, [(1, Fraction(1))], check), 0)
            self.assertEqual(
                m.best(good, [(0.81, Fraction(1, 10)), (0.79, Fraction(9, 10))], check),
                Fraction(3, 4),
            )

    def test_confidence(self):
        self.assertTrue(
            Path(__file__).with_name("missing.py").exists(), "no confidence"
        )
        import missing as m

        for check in (False, True):
            x = np.array([1.0, 2.0])
            y = np.array([2.0, -1.0])
            self.assertAlmostEqual(m.confidence(x, -2 * x, check), 1)
            self.assertAlmostEqual(m.confidence(x, y, check), 0)
            self.assertEqual(m.confidence(x, 0 * x, check), 0)

    def test_nested(self):
        self.assertTrue(Path(__file__).with_name("missing.py").exists(), "no summary")
        import missing as m

        d = {
            (4, "a"): [(0.9, 1, [[0.1], [0.95, 0.95]])] * 4,
            (4, "b"): [(0.9, 1, [[0.1]])],
            (5, "b"): [(0.1, 0, [[0.1]])],
        }
        for check in (False, True):
            rank, ceiling = m.summary(d, check)
            self.assertEqual(rank, Fraction(5, 8))
            self.assertEqual(ceiling, 0)
        self.assertTrue(
            hasattr(m, "forced"), "need original accuracy on supported cases"
        )
        self.assertEqual(m.forced(d), Fraction(3, 4))
