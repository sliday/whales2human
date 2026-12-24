import runpy
import unittest
from pathlib import Path

import numpy as np

path = Path(__file__).with_name("all_refs.py")
m = runpy.run_path(str(path)) if path.exists() else {}


class RefTests(unittest.TestCase):
    def test_offsets(self):
        self.assertIn("candidates", m)
        self.assertEqual(m["candidates"](1, 8), [3, 5, 7])
        self.assertEqual(m["candidates"](6, 8), [0, 2, 4])
        self.assertEqual(m["candidates"](0, 2), [])

    def test_vector(self):
        self.assertIn("evaluate", m)
        z = np.random.default_rng(707)
        r = z.normal(size=20000)
        t = np.arange(1000, 19001, 1000)
        r[4600:5500] = 0
        q = z.normal(size=80)
        ra, part, fb = z.normal(size=(3, 104))
        for offset in (-65, 0, 93):
            y = m["evaluate"](q, ra, part, fb, r, t, offset)
            self.assertEqual(len(t), len(y))
            for v, peak in zip(y, t, strict=True):
                a = m["audit"]["replace"](r, peak, offset, part)
                if a is None:
                    self.assertTrue(np.isnan(v))
                else:
                    self.assertAlmostEqual(
                        v, m["s"]["score"](q, ra + a, ra, fb)[1], places=10
                    )


if __name__ == "__main__":
    unittest.main()
