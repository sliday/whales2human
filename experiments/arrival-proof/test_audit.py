import os
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))


class Nomination(unittest.TestCase):
    def test_no_reuse_and_decoy_matching(self):
        self.assertTrue(
            (Path(__file__).with_name("audit.py")).exists(), "missing matching rule"
        )
        import audit as a

        t = [
            (x, x + 3, x + h)
            for x, h in [
                (5000, 0),
                (14999, 0),
                (15000, 21),
                (16000, 10),
                (17000, 10),
                (18000, 20),
                (330000, 0),
                (630000, 20),
            ]
        ]
        p = np.ones((8, 2))
        p[3, 0] = 1.3
        p[4, 1] = 1.3
        p[1, 0] = 0
        expected = [(0, 5), (6, 7)]
        self.assertEqual(a.pair(t, p), expected)
        self.assertEqual(a.pair(t, p, True), expected)

    def test_spares(self):
        import audit as a

        self.assertEqual(a.spares((3, 4, 1)), (5, 0, 2))
        self.assertEqual(a.spares((1, 2, 4)), (0, 3, 5))
        with self.assertRaises(ValueError):
            a.spares((1, 2, 0))

    def test_spare_cut(self):
        import audit as a

        h = np.zeros(1400)
        h[[139, 140, 460, 940]] = 9
        h[1000] = 8
        for check in (False, True):
            z, p = a.cuts(h, np.array([300, 780]), check)
            self.assertEqual(p.tolist(), [140, 940])
            self.assertEqual(z[:, 50].tolist(), [9, 9])

    def test_direction_and_power(self):
        import audit as a

        u = np.random.default_rng(12).normal(size=(4, 100))
        u[-1] = 0
        u[1] = u[0, ::-1]
        u[2] = -2 * u[0] + 1
        for check in (False, True):
            z = a.bins(u, check)
            wave, mag, back = a.compare(z[[0, 0, 3]], z[[2, 1, 2]], check).T
            np.testing.assert_allclose(mag, [1, 1, 0], atol=1e-10)
            np.testing.assert_allclose(
                [wave[0], back[1], wave[2]], [1, 1, 0], atol=1e-10
            )
            self.assertLess(wave[1], 0.99)
            self.assertLess(back[0], 0.99)

    def test_matching_packets(self):
        import audit as a

        original = np.random.default_rng(13).normal(size=(4, 100))
        u = a.bins(original)
        v = u.copy()
        w = u[[1, 0, 2, 3]]
        for check in (False, True):
            score = a.grid(u, v, w, check)
            self.assertEqual(score.shape, (2, 3, 2, 2))
            self.assertAlmostEqual(score[0, 0, 0, 0], score[0, 0, 0, 1])
            self.assertAlmostEqual(score[1, 0, 0, 0], 1.0)
            self.assertLess(score[1, 0, 0, 1], 1.0)
            np.testing.assert_allclose(
                score[::-1],
                a.grid(u[[2, 3, 0, 1]], v[[2, 3, 0, 1]], w[[2, 3, 0, 1]], check),
            )

    def test_cutoff_and_per_link_accounting(self):
        import audit as a

        # Same-score blocks stay together. One of the two groups has two files.
        x = np.array([[[9, 2], [1, 8]], [[3, 1], [2, 0]]])
        y = np.array([[[3, 5], [2, 4]]])
        z = np.array([[[2, 4], [4, 2]]])
        train = {("a", 1): x, ("a", 2): y, ("b", 1): z}
        for check in (False, True):
            self.assertEqual(a.edge(train, check), 5)
            self.assertEqual(
                a.edge(
                    {("a", 1): np.array([[[9, i], [i, 9]] for i in range(10)])}, check
                ),
                8,
            )
            np.testing.assert_allclose(a.stats(x, 2, check), [0.75, 0.75, 0, 0.5])
            np.testing.assert_allclose(a.stats(y, 2, check), [0.5, 1, 0.5, 0])
            self.assertAlmostEqual(a.average(train, 2, check)[0], 0.3125)

    def test_training_disjoint(self):
        import audit as a

        specs = list(a.training())
        self.assertEqual(len(specs), 20)
        for key, channels, *_ in specs:
            self.assertEqual(set(channels + a.spares(channels)), set(range(6)))

    def test_audio_links(self):
        import audit as a

        s = np.zeros((3, 48000))
        coords = np.array([5000, 16000, 27000, 38500])
        for k, delay in enumerate([0, 1, 37]):
            s[k, coords + delay] = 1.0
        for check in (False, True):
            ticks, flow = a.nominate(s, "37.00", "24.270", check)
            self.assertEqual(flow, (4, 4, 4, 4, 4, 4))
            np.testing.assert_array_equal(ticks[:, 0], coords)
            np.testing.assert_array_equal(ticks[:, 2], coords + 37)
            empty, _ = a.nominate(np.zeros_like(s), "37.00", "24.270", check)
            self.assertEqual(empty.shape, (0, 3))

    def test_extract_sides(self):
        import audit as a

        loc = np.array([[4000, 4012, 4200], [16000, 16012, 16200]])
        x = np.zeros((3, 22000))
        raw = np.zeros((110000, 3), dtype=np.int16)
        for k in range(3):
            for i, tt in enumerate(loc[:, 0 if k == 0 else 2]):
                x[k, tt - 30 : tt + 30] = np.random.default_rng(i).normal(size=60)
        raw[21000, 1] = -32768
        for check in (False, True):
            scores, empty, clip = a.measure(x, raw, loc, check)
            self.assertEqual(scores.shape, (1, 5, 2, 2))
            self.assertEqual(empty, 0)
            self.assertEqual(clip, 1)
            self.assertEqual(scores[0, 0, 0, 0], 100000000)
            self.assertLess(scores[0, 0, 1, 0], 100000000)
            self.assertFalse(scores[:, 3:].any())

    def test_link_count_and_key(self):
        import audit as a

        train = list(a.training())
        self.assertEqual(a.spares(train[0][1]), (5, 0, 2))
        self.assertEqual(len(list(a.transfers(False))), 30)
        self.assertEqual(len({item[0][0] for item in a.transfers(False)}), 15)
        if os.getenv("ARRIVAL_DATA"):
            key, loc, score, flow = a.analyze(
                (Path(os.environ["ARRIVAL_DATA"]), train[0], True)
            )
            self.assertEqual(key, train[0][0])
            self.assertEqual(len(loc), 2 * len(score))
            self.assertGreater(len(loc), 0)
            self.assertLessEqual(len(loc), flow[5])

    def test_verdict(self):
        import audit as a

        rows = np.array(
            [
                [0.77, 0.5, 0.1, 0.2],
                [0.72, 0.52, 0.07, 0.2],
                [0.5, 0.11, 0.1, 0],
                [0.48, 0.1, 0.1, 0.02],
                [0.5, 0.1, 0.1, 0],
            ]
        )
        self.assertEqual(a.verdict([rows] * 9, [20] * 9, 5), ("PASS", "PASS"))
        self.assertEqual(a.verdict([rows] * 7, [20] * 7, 5), ("LOW", "LOW"))
        one = rows.copy()
        one[0] = [0.76, 0.49, 0.11, 0.1]
        self.assertEqual(a.verdict([rows] * 8 + [one], [20] * 9, 5), ("FAIL", "FAIL"))
        strong = rows.copy()
        strong[0] = [0.9, 0.8, 0, 0.6]
        self.assertEqual(
            a.verdict([rows] * 7 + [one, strong], [20] * 9, 5), ("PASS", "FAIL")
        )

    def test_report_counts(self):
        import audit as a

        x = np.array([[[9, 2], [1, 8]], [[3, 1], [2, 0]], [[3, 9], [5, 3]]])
        self.assertEqual(a.counts(x, 2), (1, 1, 1, 5, 2, 1))
        self.assertEqual(a.counts(x[:0], 2), (0,) * 6)

    def test_report_shape_and_omissions(self):
        import audit as a

        x = np.array([[[9, 2], [1, 8]], [[3, 1], [2, 0]]])
        data = {(g, 1): np.stack([x] * 5, axis=1) for g in ["A", "B"]}
        cuts = a.train_edges(data, True)
        self.assertEqual(cuts, [2] * 5)
        out = a.scored(data, cuts, True)
        self.assertEqual(out.shape, (5, 4))
        np.testing.assert_allclose(out[0], [0.75, 0.75, 0, 0.5])
        self.assertEqual(a.switches(data), [(0, 0)] * 4)

    def test_output_and_support(self):
        from contextlib import redirect_stdout
        from io import StringIO

        import audit as a

        matrices = np.array([[[[8, 2], [1, 9]]] * 5, [[[2, 9], [8, 1]]] * 5])
        tick = np.arange(12).reshape(-1, 3)
        rows = [((g, 1), tick, matrices, (4, 4, 4, 4, 4, 4, 0, 0)) for g in ["a", "b"]]
        rows.append((("c", 1), tick[:0], matrices[:0], (0,) * 8))
        f = StringIO()
        with redirect_stdout(f):
            a.report(rows, [5] * 5, True, 5)
        self.assertIn("omit a wave 0.500000 0.500000 0.500000 0.500000", f.getvalue())
        self.assertIn("all wave 2 0 2 4 4 2", f.getvalue())
        self.assertIn("decision LOW LOW", f.getvalue())
        self.assertIn(
            "hindsight wave 0.500000 0.000000 0.000000 0.000000", f.getvalue()
        )

    def test_cli_guard(self):
        import audit as a

        self.assertEqual(a.args(["d", "--calibrate"]).data, Path("d"))
        self.assertEqual(a.args(["d", "--check"]).check, True)


if __name__ == "__main__":
    unittest.main()
