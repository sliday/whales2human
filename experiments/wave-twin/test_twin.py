import unittest
from pathlib import Path

import numpy as np


class Twin(unittest.TestCase):
    def test_assignment(self):
        self.assertTrue(
            Path(__file__).with_name("twin.py").is_file(), "no assignment rule"
        )
        import twin as t

        a, b = np.random.default_rng(9).normal(size=(2, 100))
        u = t.contrast(a, b)
        v = t.contrast(-30 * a, 0.1 * b)
        np.testing.assert_allclose(u, v, atol=1e-10)
        self.assertEqual(t.choice(u, v), 1)
        self.assertEqual(t.choice(u, -v), 0)
        self.assertEqual(t.choice(u, t.contrast(a, np.zeros(100))), 0.5)
        self.assertEqual(t.choice(u, t.contrast(a, 3 * a)), 0.5)
        self.assertEqual(t.choice(np.array([1e-9]), np.ones(1)), 0.5)
        self.assertEqual(len(u), 17)

    def test_graph_and_greedy(self):
        import twin as t

        self.assertTrue(hasattr(t, "links"), "no timing join")
        # Both ends of an edge must be unique. Two q anchors share a far peak.
        self.assertEqual(t.links([5000, 6200], [5030, 6200], [6200], 40, 24)[0], [])
        self.assertEqual(t.links([5000], [5010], [5300, 5500], 40, 24)[0], [])
        self.assertEqual(
            t.links([5000], [5080], [7600], 30, 26)[0], [(5000, 5080, 7600)]
        )
        self.assertEqual(t.links([5000], [5080], [7600], 30, 25.999)[0], [])
        self.assertEqual(t.links([5000], [5081], [7430], 30, 26)[0], [])
        self.assertEqual(
            t.links([5000], [4990], [5499], -30, 26)[0], [(5000, 4990, 5499)]
        )
        self.assertEqual(t.links([5000], [4990], [5501], -30, 26)[0], [])
        rows = [
            (x, x, x + h)
            for x, h in [
                (5000, 0),
                (10000, 0),
                (15000, 21),
                (20000, 20),
                (310000, -20),
                (610001, -20),
            ]
        ]
        self.assertEqual(t.pairs(rows), [(rows[0], rows[3]), (rows[1], rows[4])])

    def test_peaks(self):
        import twin as t

        x = np.zeros(50000)
        x[[3999, 4001, 19000, 46000]] = 1
        x[4001] = 2
        self.assertEqual(list(t.peaks(x)), [4001, 19000, 46000])
        x[4001] = 0
        self.assertEqual(list(t.peaks(x)), [19000, 46000])

    def test_rotated_and_level(self):
        import twin as t

        self.assertTrue(hasattr(t, "assign"), "missing paired scoring")
        a, b = np.random.default_rng(42).normal(size=(2, 100))
        s = np.zeros((3, 50000))
        raw = np.zeros((250000, 3), dtype=np.int16)
        raw[25000, 2] = -32768
        for peak, q, f in [
            (5000, a, 10 * a),
            (15000, 10 * b, b),
            (25000, b, b),
            (35000, a, a),
        ]:
            s[:, peak - 50 : peak + 50] = [q, q, f]
        pairs = [((5000,) * 3, (15000,) * 3), ((25000,) * 3, (35000,) * 3)]
        out = t.assign(s, raw, pairs)
        np.testing.assert_array_equal(out[0].scores, [1, 0, 1, 0.5, 0.5, 0])
        self.assertTrue(out[0].clip)
        self.assertFalse(out[1].clip)
        self.assertFalse(out[0].close)
        self.assertEqual(t.assign(s, raw, pairs[:1])[0].scores[-1], 0.5)
        self.assertEqual(t.assign(s, raw, []), [])

    def test_weights(self):
        import twin as t

        self.assertTrue(hasattr(t, "summarize"), "no nested support")

        def row(v):
            return t.Result((), (v,) * 6, False, False)

        d = {
            (4, "a"): [row(1)] * 30,
            (5, "a"): [row(0)],
            (4, "b"): [row(0)] * 6,
            (5, "c"): [],
        }
        self.assertEqual(t.summarize(d)[0], 0.25)
        self.assertTrue(np.isnan(t.summarize({})[0]))
        self.assertEqual(t.verdict(d), "inconclusive")

    def test_source(self):
        import twin as t

        self.assertTrue(hasattr(t, "read_audio"), "no digest guard")
        with self.assertRaisesRegex(ValueError, "digest"):
            t.read_audio(Path(__file__), "00" * 32, (0, 1, 2))
        self.assertEqual(len(list(t.sources())), 10)
        self.assertEqual(next(iter(t.sources()))[2], (3, 4, 1))
