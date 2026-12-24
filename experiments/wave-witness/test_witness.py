import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import witness as w


class TestScores(unittest.TestCase):
    def test_aggregate_signed_votes_before_confidence(self):
        x, y = np.eye(2)
        for check in (True, False):
            np.testing.assert_allclose(
                w.vote((x, -2 * x, y), x, check), [1, -1, 0, 0.5], atol=1e-10
            )
            np.testing.assert_allclose(
                w.vote((x, np.zeros(2), -x), -x, check), [-1, 0, -0.5, 0], atol=1e-10
            )
            np.testing.assert_allclose(w.vote((x, x, y), [np.nan, 0], check), 0)
        self.assertEqual(
            [w.hit(x) for x in [-1, -1e-9, 0, 1e-9, 1]], [0, 0.5, 0.5, 0.5, 1]
        )

    def test_slot_order_rectangles_and_full_rotation(self):
        a, b, z, p, u, v = events = [
            (i,) * 3 for i in (10000, 20000, 30000, 40000, 50000, 60000)
        ]
        x, y = np.eye(2)
        fs = {
            e: np.array([i * x, r, i * x])
            for i, (e, r) in enumerate(
                zip(events, [0 * x, x, 0 * x, -x, 0 * x, y], strict=True)
            )
        }
        for check in (False, True):
            # Second pair lacks donors; first sham must still use its negative r vote.
            trials = w.build(
                events, [(a, b), (u, v), (z, p)], fs, [1, 1, 1, 1, 9, 9], check
            )
            self.assertEqual(len(trials), 2)
            h = trials[0]
            self.assertEqual(h.keys, ((z, p), (z, p)))
            self.assertEqual(h.combos, ((z, p), (p, z)))
            np.testing.assert_allclose(h.real, [1, 1, 1, 0.5], atol=1e-10)
            np.testing.assert_allclose(
                h.boxes[:, :, 2], [[1, -1, 1, 1], [1, -1, 1, -1]], atol=1e-10
            )
            self.assertEqual(h.invalid, 0)
            self.assertLess(h.error, 1e-10)
            fs[u][1] = 0 * x
            fs[v][1] = -x
            other = w.build(
                events, [(a, b), (u, v), (z, p)], fs, [1, 1, 1, 1, 9, 9], check
            )
            self.assertAlmostEqual(other[0].real[3], 0)
            fs[v][1] = y

    def test_one_slot_with_no_possible_rectangle(self):
        a, b, z = events = [(i,) * 3 for i in (0, 10000, 20000)]
        fs = {e: np.full((3, 2), i) for i, e in enumerate(events)}
        (h,) = w.build(events, [(a, b)], fs, [1, 9, 1], False)
        self.assertEqual(h.keys, ((z,), ()))
        self.assertEqual(h.boxes.shape, (0, 4, 4))
        self.assertEqual(h.real[3], h.real[0] / 2)

    def test_direct_and_fft(self):
        s = np.random.default_rng(1234).normal(size=(3, 3000))
        events = [(800, 817, 920), (1050, 1042, 1250)]
        main, level = w.features(s, events, False)
        alt, other = w.features(s, events, True)
        np.testing.assert_allclose(level, other, rtol=1e-10)
        for e in events:
            np.testing.assert_allclose(main[e], alt[e], atol=1e-10)
        for check in (False, True):
            self.assertTrue(
                np.isnan(w.features(0 * s, events, check)[0][events[0]]).all()
            )


if __name__ == "__main__":
    unittest.main()
