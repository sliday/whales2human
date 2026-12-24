"""Small deterministic tests for time shift, eligibility and matching."""
from pathlib import Path
import sys
import unittest
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_twoarrays as s


class Continuation(unittest.TestCase):
    def setUp(self):
        self.a = np.array([2., 2.96, 3.78, 4.65, 5.61, 8., 10., 11.02, 12.98, 13.])

    def test_alignment(self):
        candidate = self.a + .25
        self.assertEqual(s.best_match(self.a[:5], {2: candidate, 1: candidate}), (-5, 245, 245, 1))
        np.testing.assert_array_equal(s.evaluate({0:self.a}, {1:candidate}, 8),
                                      [1,1,1,1,0,4,4,4,0])
        np.testing.assert_array_equal(s.evaluate({0:self.a}, {1:candidate}, 11.02),
                                      [1,1,1,1,0,2,2,2,0])

    def test_multiple_candidates(self):
        # Ties by absolute lag, signed lag and track. Reflections do not add duplicate hits.
        b = {2:self.a+.25, 3:self.a-.25}
        self.assertEqual(s.best_match(self.a[:5], b), (-5, 245, -245, 3))
        self.assertIsNone(s.best_match(self.a[:5], {3:np.repeat(self.a[:3], 4)}))
        self.assertEqual(s.count(np.array([1.,2.]), np.array([.99,1.,2.011])), 1)

    def test_missing(self):
        np.testing.assert_array_equal(s.evaluate({0:self.a}, {}, 8), [1,0,1,0,0,4,0,0,0])
        np.testing.assert_array_equal(s.evaluate({0:self.a[1:]}, {}, 8), [1,0,0,0,0,0,0,0,0])

    def test_selection_does_not_read_late_marks(self):
        b = {0:self.a+.4}
        first = s.best_match(self.a[:5], b)
        b[0] = b[0][b[0] < 9.01]
        self.assertEqual(s.best_match(self.a[:5], b), first)


if __name__ == '__main__':
    unittest.main()
