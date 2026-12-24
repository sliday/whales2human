import tempfile
import unittest
from pathlib import Path

import numpy as np

# isort: split
import get


class Inputs(unittest.TestCase):
    def test_vertical(self):
        d, g = get.geometry(0, 20, 5)
        self.assertAlmostEqual(d, 15 * 100000 / 1450)
        self.assertAlmostEqual(g, 10 * 100000 / 1450)
        self.assertAlmostEqual(get.geometry(0, 20, 0)[1], 0)

    def test_digest(self):
        with tempfile.TemporaryDirectory() as name:
            p = Path(name) / "bad"
            p.write_bytes(bytes(20))
            with self.assertRaises(ValueError):
                get.validate(p, "0" * 64)

    def test_finite(self):
        with self.assertRaises(ValueError):
            get.geometry(np.nan, 2, 5)


class Pressure(unittest.TestCase):
    def test_hidden(self):
        import echo

        lo = [160, 162, 164, 166]
        hi = [60, 70, 90, 80]
        p = echo.predict(lo, hi, 0)
        self.assertEqual(p, (161, 164, 79))
        lo[0], hi[0] = 9999, 9999
        self.assertEqual(echo.predict(lo, hi, 0), p)
        self.assertEqual(echo.predict([160, 160, 160, 160], hi, 3)[0], 160)

    def test_extrema(self):
        import echo

        rng = np.random.default_rng(5)
        v = rng.normal(size=600)
        a = np.pad(v, (0, 250))
        for k in (60, 250):
            b = a - 0.9 * np.roll(a, k)
            self.assertEqual(echo.votes(b, 0, 600)[0], k)
        with self.assertRaises(ValueError):
            echo.votes(np.zeros(850), 0, 600)

    def test_no_wrap(self):
        import echo

        a = np.arange(20, dtype=float)
        with self.assertRaises(ValueError):
            echo.cosines(a[:8], a, -1, 10)
        with self.assertRaises(ValueError):
            echo.cosines(a[:8], a, 0, 13)
        a[3] = np.nan
        with self.assertRaises(ValueError):
            echo.cosines(a[:8], a, 0, 10)


class Scale(unittest.TestCase):
    def test_text_edge(self):
        self.assertTrue(get.expected_edge("0.5"))
        self.assertTrue(get.expected_edge(0.5))
        self.assertFalse(get.expected_edge(".38"))


class Reference(unittest.TestCase):
    def test_gates(self):
        import truth

        self.assertEqual(truth.gate([], 1200, 110), "missing")
        self.assertEqual(truth.gate([950], 1200, 110), "missing")
        self.assertEqual(truth.gate([799, 900], 1200, 110), "first")
        self.assertEqual(truth.gate([800, 880], 1200, 110), "ok")
        self.assertEqual(truth.gate([800, 879], 1200, 110), "gap")
        self.assertEqual(truth.gate([1600, 1740], 1200, 110), "ok")

    def test_peaks(self):
        import truth

        v = np.zeros(300)
        v[[3, 63, 100, 182, 290]] = [0.15, -0.4, 0.25, 0.5, 0.14999]
        self.assertEqual(truth.peaks(v, 4000), [4003, 4063, 4182])

    def test_window_weights(self):
        import truth

        r = [(0, 10), (0, 11), (1, 20), (1, 12), (1, 12)]
        h, m = truth.metrics(r)
        self.assertAlmostEqual(h, 0.25)
        self.assertAlmostEqual(m, (10.5 + 44 / 3) / 2)
        self.assertIsNone(truth.metrics([]))


class Calibration(unittest.TestCase):
    def test_sign(self):
        import truth

        rng = np.random.default_rng(822)
        tx = rng.normal(size=25000)
        rx = np.zeros(48000)
        rx[5100:30100] = tx
        rx[5260:30260] -= 0.5 * tx
        direct = truth.reference(tx, rx, 0, 0, 5100, 160)
        self.assertEqual(direct[:4], (5100, 160, "ok", 1))
        self.assertEqual(truth.reference(tx, rx, 0, 0, 5100, 160, 13700)[2], "missing")

    def test_support(self):
        import truth

        self.assertFalse(truth.enough({1: 7, 4: 16}, 0, 128))
        self.assertTrue(truth.enough({1: 8, 4: 8}, 12, 128))
        self.assertFalse(truth.enough({1: 8, 4: 8}, 13, 128))

    def test_gate_gain(self):
        import truth

        self.assertFalse(truth.passes([0.74, 1], 0.2, 0.3))
        self.assertFalse(truth.passes([0.75, 0.8], 0.1, 0.72))
        self.assertTrue(truth.passes([0.75, 0.75], 0.65, 0.6))


class Summary(unittest.TestCase):
    def test_empty(self):
        from contextlib import redirect_stdout
        from io import StringIO

        import truth

        lines = [
            {
                "id": i,
                "start": 0,
                "status": "missing",
                "sham": 0,
                "shift_peaks": 0,
                "flip": None,
                "four": 0,
            }
            for i in (0, 1, 4)
        ]
        buf = StringIO()
        with redirect_stdout(buf):
            truth.report(lines)
        self.assertIn("inconclusive", buf.getvalue())

    def test_single_scored_window(self):
        from contextlib import redirect_stdout
        from io import StringIO

        import truth

        lines = [
            dict(
                id=i,
                start=0,
                status="ok",
                sham=0,
                shift_peaks=0,
                flip=1,
                four=0,
                gap=70,
                phone="A",
                **{m: 80 for m in truth.METHODS},
            )
            for i in (0, 1, 4)
        ]
        buf = StringIO()
        with redirect_stdout(buf):
            truth.report(lines)
        self.assertIn("inconclusive", buf.getvalue())
        self.assertIn("1.000000 10.000000", buf.getvalue())


class Replay(unittest.TestCase):
    def test_spread(self):
        import truth

        def make(a):
            return [(x, 120, "ok", 1, 2) for x in [100, 98, 110, a]]

        self.assertTrue(truth.fourway(make(134)))
        self.assertFalse(truth.fourway(make(135)))
        self.assertFalse(truth.fourway(make(100)[:3]))
        self.assertFalse(
            truth.fourway(make(100)[:3] + [(None, None, "missing", None, 0)])
        )

    def test_bad_issue_table(self):
        import truth

        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.csv"
            bad.write_text("id,start,phone\n0,600000,A\n0,600000,A\n")
            with self.assertRaises(ValueError):
                truth.read_table(bad)


class Independent(unittest.TestCase):
    def test_direct_vote(self):
        import cross

        rng = np.random.default_rng(14)
        x = rng.normal(size=1200)
        x[0] = 400
        x[100] = 350
        x[180] = -380
        a, b = cross.local(x, 0, 600)
        self.assertEqual((a, b), (180, 100))

    def test_other_sides(self):
        import cross

        self.assertEqual(cross.leave([0, 160, 161, 175], 0), (158, 161))
        self.assertEqual(cross.leave([170, 160, 161, 175], 0), (158, 161))

    def test_scores(self):
        import cross

        expected = [(100, 20, 0), (100, 5, 30), (101, 0, 5)]
        self.assertEqual(cross.independent(expected, 1), (0.75, 6.25))
        self.assertEqual(cross.independent(expected, 2), (0.75, 10))
        self.assertIsNone(cross.independent([], 1))


class Stress(unittest.TestCase):
    def test_upper(self):
        import cross

        self.assertEqual(cross.bounds(3, 5, 8), (0.375, 0.75))
        self.assertEqual(cross.bounds(0, 0, 8), (0.0, 1.0))
        self.assertEqual(cross.bounds(5, 5, 5), (1.0, 1.0))

    def test_independent_lags(self):
        import cross

        rng = np.random.default_rng(8)
        x = rng.normal(size=25000)
        y = np.zeros(40000)
        y[5400:30400] = x
        y[5460:30460] -= x * 0.7
        self.assertEqual(cross.find(x, y, 4000), ([5400, 5460], 1))
