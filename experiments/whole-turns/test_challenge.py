import unittest

import challenge as t


class Tests(unittest.TestCase):
    """Check the frozen contract."""

    def test_width_path_and_deletion(self):
        c = t.t.match(
            "sw091bX",
            [
                (r, t.t.Call(i + r * 10, x + r * 100000, (g, g)))
                for r in [1, 2]
                for i, (x, g) in enumerate(
                    [(0, 120000), (2000000, 100000), (4000000, 120000)]
                )
            ],
        )
        base = {"group": [c]}
        rows = list(t.bands(base))
        self.assertEqual([q[0] for q in rows], [1500000, 1900000, 2100000, 3000000])
        self.assertEqual(rows[0][2], (1, 1, 1, 1, 1))
        self.assertEqual(t.drops(base), (0, 1, 0, t.F(1, 2)))

    def test_weight_identity(self):
        a = {1: (1, t.F(1, 3), t.F(1, 2)), 2: (0, t.F(1, 2), t.F(1, 2))}
        b = {1: (0, t.F(1, 2), 1)}
        self.assertEqual(
            t.parts(a, b), (t.F(1, 4), 0, -t.F(1, 2), -t.F(1, 12), -t.F(1, 4))
        )

    def test_unique_round_key(self):
        c = t.t.match(
            "sw091bX",
            [
                (r, t.t.Call(i + r * 10, x + r * 100000, (g, g)))
                for r in [1, 2]
                for i, (x, g) in enumerate([(0, 120000), (2000000, 100000)])
            ],
        )
        a, b = t.ledger({"day": [c]})
        k = ("sw091b", (1, 2), 100000, 200000, 2100000, 2200000)
        self.assertEqual(a[k], (1, 1, 1))
        self.assertEqual(b[k][0], "sw091bX")
        with self.assertRaises(ValueError):
            t.ledger({"day": [c, c]})

    def test_splits(self):
        rows = {
            "sw091bX": [
                (1, t.t.Call(i, x, ())) for i, x in enumerate([2, 8000002, 16000003])
            ]
        }
        result = t.cut(rows)
        self.assertEqual(list(map(len, result.values())), [2, 1])
        self.assertEqual(t.cut(result), result)

    def test_fixed_reference_when_split(self):
        rows = {
            "sw091bX": [
                (k, t.t.Call(k * 10 + i, x + k * 100000, (g, g)))
                for k in [1, 2]
                for i, (x, g) in enumerate(
                    [
                        (0, 110000),
                        (2000000, 100000),
                        (14000000, 100000),
                        (16000000, 110000),
                    ]
                )
            ]
        }
        p, _ = t.t.panel(t.cut(rows), t.t.LATE)
        self.assertEqual(t.value(p)[2], 0)
        self.assertEqual(t.value(t.freeze(p, rows))[2], 1)

    def test_three_section_exchange(self):
        m = {t.LONG: [(1, t.t.Call(i, i * 9000000, (10, 20))) for i in range(3)]}
        r = {
            name: [(1, t.t.Call(i + 10, i * 9000000, (10, 20)))]
            for i, name in enumerate(t.SHORT)
        }
        a, b, gaps = t.exchange(m, r)
        self.assertEqual(gaps, [9000000, 9000000])
        self.assertEqual(a[t.SHORT[1]][0][1].row, 1)
        self.assertEqual(b[t.LONG][1][1].row, 11)
        r[t.SHORT[1]][0] = (2, r[t.SHORT[1]][0][1])
        with self.assertRaises(ValueError):
            t.exchange(m, r)

    def test_cut_envelope(self):
        rows = {
            "sw" + g.split("+")[0] + "X": [
                (k, t.t.Call(k * 10 + i, x + k * 100000, (g0, g0)))
                for k in [1, 2]
                for i, (x, g0) in enumerate(
                    [
                        (0, 110000),
                        (2000000, 100000),
                        (14000000, 100000),
                        (16000000, 110000),
                    ]
                )
            ]
            for g in t.t.LATE
        }
        e = t.envelope(rows)
        self.assertEqual((len(e), min(e.values()), max(e.values())), (32, 0, 1))
        self.assertEqual({v for k, v in e.items() if k.bit_count() == 1}, {t.F(4, 5)})

    def test_signed_margins(self):
        self.assertEqual(t.margin(100, 110), 0)
        self.assertEqual(t.margin(120, 100), 100)
        self.assertEqual(t.margin(100, 100), -100)
        self.assertEqual(t.margin(100, 120), 100)

    def test_report_cut_sensitivity(self):
        self.assertEqual(
            t.range_summary({0: 0, 1: -2, 2: 3, 3: -3}), (4, 2, 1, 1, -3, 3, -2, 3)
        )
