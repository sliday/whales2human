import runpy
import unittest
from pathlib import Path

import numpy as np

m = runpy.run_path(str(Path(__file__).with_name("may.py")))


class Audio(unittest.TestCase):
    def test_delay(self):
        y = np.zeros(4800)
        times = (120, 1500, 3960)
        for t in times:
            y[t] = 1
            y[t + 180] = -0.7
        self.assertEqual(m["measure"](y, times), (3000000, 1, True))
        self.assertEqual(m["measure"](y * 0.25, times), (3000000, 0.25, False))
        self.assertIsNone(m["measure"](y[1:], times))
        self.assertIsNone(m["measure"](y, (119, 1500, 3960)))
        self.assertIsNone(m["measure"](0 * y, times))

    def test_level(self):
        self.assertEqual(m["level"](1, 4, 2), "=")
        self.assertEqual(m["level"](1, 4, 2.25), "B")
        self.assertEqual(m["level"](4, 1, 2.25), "A")
        self.assertEqual(m["level"](4, 1, 0.5), "B")
        self.assertEqual(m["level"](4, 4, 1), "=")


if __name__ == "__main__":
    unittest.main()
