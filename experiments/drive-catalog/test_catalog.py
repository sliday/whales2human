import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cuts


class Decode(unittest.TestCase):
    def test_mapping(self):
        self.assertEqual(cuts.clock(78), "2023-11-27--21-44-25")
        self.assertEqual(cuts.clock(71), "2023-11-26--11-48-49")
        self.assertEqual(cuts.clock(81), "2023-11-27--21-55-17")
        self.assertEqual(len(list(cuts.pairs("search"))), 13)
        self.assertEqual(len(set(cuts.pairs("check"))), 13)
        self.assertFalse(set(cuts.pairs("search")) & set(cuts.pairs("check")))
        with self.assertRaises(ValueError):
            cuts.clock(72)

    def test_bad_cut(self):
        for v in [np.zeros(100000), np.ones(99999), np.full(100000, np.nan)]:
            with self.assertRaises(ValueError):
                cuts.trace(v)
        self.assertEqual(len(cuts.trace(np.arange(100000))), 400000)


class TestScan(unittest.TestCase):
    def test_fft(self):
        import scan

        gen = np.random.default_rng(12)
        v = gen.normal(size=(5, 25000))
        y = gen.normal(size=25800)
        v[0] = y[:25000]
        v[1] = -y[800:]
        v[2] = y[200:25200]
        got = scan.peaks(scan.templates(v), y)
        self.assertTrue(np.allclose(got[:3], 1, atol=1e-12, rtol=0))
        for i in (3, 4):
            expected = max(
                abs(v[i] @ y[j : j + 25000])
                / (np.linalg.norm(v[i]) * np.linalg.norm(y[j : j + 25000]))
                for j in range(801)
            )
            self.assertAlmostEqual(got[i], expected, 11)
        with self.assertRaises(ValueError):
            scan.peaks(scan.templates(v), np.zeros_like(y))

    def test_both_windows(self):
        import scan

        a = np.full((2, 4, 4), 0.15)
        a[0, 0, 0] = 0
        a[1, 1, 0] = 0
        a[1, :2, 1] = 0.14999
        a[0, :, 2] = 0
        self.assertEqual(scan.hits(scan.joint(a)), [0, 3])

    def test_unique(self):
        import scan

        self.assertEqual(scan.common([[1, 2], [1]]), [1])
        self.assertIsNone(scan.unique([[1, 2], [1]]))
        self.assertIsNone(scan.unique([[1], []]))
        self.assertIsNone(scan.unique([[1], [2]]))
        self.assertEqual(scan.unique([[0], [0]]), 0)

    def test_outside(self):
        import scan

        self.assertTrue(scan.recovered([80, 81, 75, 84]))
        for keys in (
            [80, 81, 76, 84],
            [80, 81, 84, 83],
            [80, 81, 75, 75],
            [80, 81, 75, None],
            [80, 79, 75, 84],
        ):
            self.assertFalse(scan.recovered(keys))


class Audit(unittest.TestCase):
    def test_offline(self):
        import verify

        rng = np.random.default_rng(467)
        x = rng.normal(size=(2, 25000))
        z = rng.normal(size=25800)
        x[0] = -z[-25000:]
        y = verify.linear(x, z)
        self.assertAlmostEqual(y[0], 1, 10)
        self.assertLess(y[1], 0.15)
        with self.assertRaises(ValueError):
            verify.linear(x, z[:24000])

    def test_strict_vote(self):
        import verify

        a = np.zeros((4, 180))
        a[:, 5] = 0.15
        a[0, 179] = 0.151
        self.assertIsNone(verify.vote(a))
        self.assertEqual(verify.vote(a[1:]), 5)
        a[-1, 5] = 0.1499999
        self.assertIsNone(verify.vote(a[1:]))
        self.assertIsNone(verify.vote(np.empty((0, 180))))
