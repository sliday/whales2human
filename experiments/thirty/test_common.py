import unittest

import numpy as np

import common as c


class Check(unittest.TestCase):
    def test_names_and_clocks(self):
        self.assertEqual(c.year("sw091a"), "sw15_091a")
        self.assertEqual(c.year("sw119b"), "sw14_119b")
        self.assertEqual(c.year("sw115b"), "sw16_115b")
        self.assertEqual(c.year("sw061b"), "sw15_061b")
        t = np.array([100., 6500., 6440.])
        self.assertTrue(np.allclose(c.sensor_time("sw15_091a", t), [100., 6488.77, 6440.]))
        self.assertTrue(np.allclose(c.sensor_time("sw15_090a", t), t))
        self.assertEqual(len(c.WRONG), 2162)
        self.assertAlmostEqual(c.p_upper([0, 1, 2], 2), .5)
        self.assertAlmostEqual(c.p_upper([0, np.nan, 2], 2), 2 / 3)


if __name__ == "__main__":
    unittest.main()
