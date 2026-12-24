import unittest
from io import StringIO
from unittest.mock import Mock, patch

import inputs
import numpy as np


class Test(unittest.TestCase):
    def test_panel(self):
        self.assertEqual(
            [len(inputs.schedule(k)[1]) for k in ("jan", "nov26", "nov27")], [3, 5, 4]
        )
        with self.assertRaises(KeyError):
            inputs.schedule("extra")

    def test_wrong_slice(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cut"
            p.write_bytes(b"bad")
            with self.assertRaises(ValueError):
                inputs.verify(p, "0" * 64)
            with self.assertRaises(FileExistsError):
                inputs.save(p, b"different")
            self.assertEqual(p.read_bytes(), b"bad")

    def test_one_pattern(self):
        import detect

        v = np.random.default_rng(40).normal(size=(1, 25000))
        x = v * np.array([1, 3, -2, 4])[:, None]
        np.testing.assert_allclose(detect.scores(x), [0, 0], atol=1e-12)
        z = x.copy()
        z[2:] = np.random.default_rng(41).normal(size=(2, 25000))
        full, two = detect.scores(z)
        self.assertGreater(full, 0.01)
        self.assertAlmostEqual(two, 0)
        np.testing.assert_allclose(detect.scores(z), detect.scores(-7 * z), atol=1e-12)

    def test_panel_counts(self):
        import detect

        rows = list(detect.keys(3))
        self.assertEqual(len(rows), 48 + 3 * 3 * 3 * 8)
        self.assertEqual(len(set(rows)), len(rows))
        self.assertIn(("weak", 1, 2, 7), rows)
        self.assertIn(("single", 2, 2, 15), rows)
        a = np.array([[3.0, 4.0]])
        b = np.array([[1.0, 0.0]])
        np.testing.assert_allclose(detect.mix(a, b, "raw"), a + b)
        np.testing.assert_allclose(detect.mix(a, b, "equal"), a / 5 + b)
        np.testing.assert_allclose(detect.mix(a, b, "weak"), a / 5 + 10 ** (-0.6) * b)

    def test_cutoffs_and_ties(self):
        import detect

        table = {
            (m, 0, 0, j): (j / 20, j / 50)
            for m in ("single", "raw", "equal", "weak")
            for j in range(20)
        }
        table["equal", 0, 1, 0] = (1.0, 1.0)
        self.assertEqual(detect.thresholds(table), (0.9, 0.36))
        self.assertFalse(detect.beats([0.2, 0.4], [0.1, 0.2]))
        self.assertTrue(detect.beats([0.3, 0.4], [0.1, 0.2]))
        self.assertFalse(detect.positive(0.2, 0.2))

    def test_window_edges(self):
        import detect

        self.assertEqual(
            detect.starts(np.array([14.5, 29.0, 43.5, 58.0])).tolist(),
            [100000 + j * 25000 + 1000 * (j // 4 + 1) for j in range(16)],
        )
        with self.assertRaises(ValueError):
            detect.band(np.ones(599999))
        with self.assertRaises(ValueError):
            detect.band(np.full(600000, np.nan))
        with self.assertRaises(ValueError):
            detect.scores(np.zeros((4, 25000)))
        self.assertEqual(detect.run_length(np.array([1, 1, 1, -2, -2, 2, 1])), 2)

    def test_windows_skip_voltage(self):
        import detect

        *phones, drive, ranges = inputs.names("jan", 0)
        verified = []

        def verify(path, digest):
            verified.append(path.name)
            return path

        def read(path, dtype):
            self.assertNotEqual(path.name, drive)
            return np.ones(4 if path.name == ranges else 600000, dtype)

        with (
            patch.object(inputs, "schedule", return_value=("", (0,))),
            patch.object(inputs, "verify", verify),
            patch.object(np, "fromfile", read),
        ):
            inputs.files(inputs.HERE, "jan", 0)
            self.assertEqual(verified, [*phones, drive, ranges])
            verified.clear()
            detect.windows(inputs.HERE, "jan")
            self.assertEqual(verified, [*phones, ranges])

    def test_decision_summary(self):
        import detect

        d = {k: (0.9 if k[1] != k[2] else 0.5, 0.5) for k in detect.keys(3)}
        tab = detect.summary(d, 3, (0.5, 0.5), "raw")
        self.assertEqual(tab, ((48, 48, 0, 24, 24, 24), (0, 48, 0, 24, 0, 24)))
        self.assertEqual(
            detect.switch([True, True, False], [True, False, False]), (1, 1, 0, 1)
        )
        with self.assertRaises(ValueError):
            detect.switch([True], [])

    def test_linear_guard(self):
        import audit

        x = np.array([1.0, 0.0, 0.0, 0.0, 0.0])
        y = x[::-1]
        self.assertAlmostEqual(audit.cross(x, y), 1.0)
        with self.assertRaises(ValueError):
            audit.cross(x, x * 0)
        v = np.random.default_rng(2).normal(size=3000)
        self.assertAlmostEqual(audit.peak(v[800:1700], v, 400), 1.0)
        self.assertAlmostEqual(audit.peak(v[800:1700], v, 1200), 1.0)
        with self.assertRaises(ValueError):
            audit.peak(v[800:1700], v, 1701)

    def test_reconstruction(self):
        import audit
        import detect

        u = np.random.default_rng(9).normal(size=(4, 25000))
        y = np.random.default_rng(8).normal(size=(4, 25000))
        for m in ("single", "raw", "equal", "weak"):
            main = detect.scores(u if m == "single" else detect.mix(u, y, m))
            np.testing.assert_allclose(audit.rebuild(u, y, m), main, atol=1e-12, rtol=0)

    def test_bound(self):
        import audit

        single = [0.1] * 19 + [0.9]
        same = [0.2] * 18 + [0.6, 0.6]
        self.assertEqual(audit.best([0.6, 0.61, 0.91], single, same), (0.6, 2, 1, 0))
        self.assertEqual(audit.best([0.8], single[:-1], same[:5]), (0.2, 1, 0, 0))
        with self.assertRaises(ValueError):
            audit.best([0.8], [], same)
        with self.assertRaises(ValueError):
            audit.best([np.nan], single, same)

    def test_guard(self):
        import audit

        self.assertTrue(audit.usable([12, 16], 1, [(1, 20), (0, 20)]))
        self.assertFalse(audit.usable([11, 16], 1, [(0, 20), (0, 20)]))
        self.assertFalse(audit.usable([12, 16], 2, [(0, 20), (0, 20)]))
        self.assertFalse(audit.usable([12, 16], 0, [(1, 19), (0, 20)]))
        self.assertTrue(audit.passes((0.75, 0.05, 0.05)))
        self.assertFalse(audit.passes((0.75, 0.05, 0.051)))

    def test_added_value_boundary(self):
        import audit
        import detect

        for four, two, passed, added in [
            (120, 104, True, True),
            (120, 105, True, False),
            (119, 100, False, False),
        ]:
            tables = []
            rows = ["header\n"]
            for day, x, y in [("jan", 0, 0), ("nov26", four, two), ("nov27", 73, 73)]:
                table = {}
                hits = 0
                for m, a, b, j in detect.keys(len(inputs.schedule(day)[1])):
                    p = q = 0
                    if m == "raw" and a != b:
                        p, q = int(hits < x), int(hits < y)
                        hits += 1
                    table[m, a, b, j] = p, q
                    rows.append(f"{day},{m},{a},{b},{j},{p},{q},{p},{q}\n")
                tables.append(table)
            src = Mock()
            src.open.return_value = StringIO("".join(rows))
            with (
                patch.object(inputs, "verify"),
                patch.object(audit, "control", return_value=({}, True)),
                patch.object(audit, "reconstruct", side_effect=tables),
                patch("builtins.print") as report,
            ):
                audit.main(None, src)
            report.assert_called_with(
                "support", True, "digital gate", passed, "four added value", added
            )

    def test_offset(self):
        import offset

        r = np.random.default_rng(81).normal(size=1500)
        v = r[800:900]
        for start in [600, 1000]:
            value, k = offset.locate(v, r, start, 200)
            self.assertEqual(k, 800 - start)
            self.assertAlmostEqual(value, 1)
        self.assertIsNone(offset.estimate([(1.0, 70)] * 11 + [(0.14, 200)]))
        self.assertEqual(offset.estimate([(0.15, 70)] * 6 + [(0.9, 71)] * 6), 70)

    def test_shift_gate(self):
        import pairing

        self.assertTrue(pairing.good([0, 1, 0, 0, 12, 1, 0, 0], 0))
        self.assertFalse(pairing.good([0, 1, 0, 0, 12, 2, 0, 0], 0))
        self.assertFalse(pairing.good([0, 1, 0, 0, 12, 0, 0, 0], 1))
        self.assertFalse(pairing.good([0, 1, 0, 0, 0, 0, 0, 11], 3))
