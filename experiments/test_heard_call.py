import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import heard_call as h


def posture(pitch=0, roll=0, head=0):
    return np.array([0, *np.radians([pitch, roll, head]), 0, 0, 0], float)


class HeardCall(unittest.TestCase):
    def test_angles_between_postures(self):
        for a, b, expected in [
            (posture(), posture(head=30), (30, 30, 0)),
            (posture(roll=170), posture(roll=-170), (20, 0, 20)),
            (posture(pitch=-20), posture(pitch=25), (45, 45, 0)),
            (posture(pitch=90, head=0), posture(pitch=90, head=50, roll=-50), (0, 0, 0)),  # same steep posture
        ]:
            np.testing.assert_allclose(h.turned(a, b), expected, atol=1e-5)

    def test_rank_against_the_rest_of_the_set(self):
        u, size = h.outranked(np.array([[[3.], [1.], [2.], [np.nan]], [[5.], [5.], [9.], [0.]]]))
        self.assertEqual(size.tolist(), [3, 4])
        np.testing.assert_allclose(u[:, 0, 0], [1, .5])
        np.testing.assert_allclose(u[0, :3, 1], [.75, .75, 0])    # 3 and 1 are equally far from the median

    def test_rounding_does_not_split_the_middle_of_an_even_set(self):
        f = np.random.default_rng(0).normal(size=(200, 6, 1))
        u = h.outranked(f)[0][..., 1]
        middle = np.argsort(f[..., 0], 1)[:, 2:4]
        np.testing.assert_array_equal(np.take_along_axis(u, middle, 1), .1)      # tied with each other, above nobody

    def test_planted_responses_start_after_the_call(self):
        w = np.random.default_rng(0).normal(size=(5, h.C + 81, 7))
        for kind, size in h.PLANTED:
            changed = h.plant(w, kind, size, np.random.default_rng(1))
            np.testing.assert_allclose(changed[:, :h.C + 1], w[:, :h.C + 1], atol=1e-9)
            self.assertGreater(np.abs(changed - w).max(), .01)
        turn = h.plant(np.zeros((1, h.C + 81, 7)), "turn", 30, np.random.default_rng(1))
        np.testing.assert_allclose(h.changes(turn)[0, 10], np.log(31))


if __name__ == "__main__":
    unittest.main()
