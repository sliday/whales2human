import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import balance as b


class Balance(unittest.TestCase):
    def test_masks(self):
        # A row or column preference by itself cannot produce a gap.
        for check in (False, True):
            mask = b.mask(check)
            for m in [
                np.arange(4)[:, None] + np.zeros(4),
                np.arange(4)[None, :] + np.zeros((4, 1)),
            ]:
                np.testing.assert_allclose(
                    b.rates(m, 0.5, mask), [0.75, 0.75, 0.75, 0.75]
                )
            np.testing.assert_allclose(b.rates(np.eye(4), 0.5, mask), [1, 1, 0, 0])
            np.testing.assert_allclose(
                b.rates(np.eye(4)[:, ::-1], 0.5, mask), [0, 0, 0, 1]
            )
            np.testing.assert_allclose(b.rates(-np.eye(4), 0.5, mask), [0, 1, 0, 0])

    def test_six_edges(self):
        e = [(t, t, t + h) for t, h in [(0, 0), (10000, -10), (20000, 10), (300000, 0)]]
        for check in (False, True):
            self.assertTrue(b.tight(e, check))
            self.assertFalse(b.tight(e[:3] + [(300001, 300001, 300001)], check))
            self.assertFalse(b.tight([e[0], e[1], (20000, 20000, 20011), e[3]], check))
            self.assertFalse(b.tight([e[0], e[1], (19999, 19999, 19999), e[3]], check))

    def test_slot_symmetry(self):
        events = [(i,) * 3 for i in range(4)]
        fs = {
            e: np.array([[1.0, v], [1.0, v], [1.0, v]])
            for e, v in zip(events, [1, 2, 3, 4], strict=True)
        }
        for check in (False, True):
            m = b.cross(fs, events, check)
            # AB+, ZB-, AW+, ZW+
            np.testing.assert_allclose(m, np.outer([1, -1, 1, 1], [1, -1, 1, 1]))
            np.testing.assert_allclose(b.rates(m, 1.0, b.mask(check)), [0, 0, 0, 0])

    def test_box_not_donor_weight(self):
        # A whole accepted row in just one of two files, regardless of combinations.
        high = np.ones((4, 4))
        low = np.zeros((4, 4))
        boxes = {
            (4, "a"): [np.array([high] * 10), np.array([low])],
            (5, "a"): [np.array([low])],
            (5, "b"): [np.array([high])],
        }
        for check in (False, True):
            self.assertEqual(b.tally(boxes, "a", 0.5, check)[0:2], (3, 12))
            np.testing.assert_allclose(
                b.tally(boxes, "a", 0.5, check)[2:], np.full((2, 4), 0.25)
            )


if __name__ == "__main__":
    unittest.main()
