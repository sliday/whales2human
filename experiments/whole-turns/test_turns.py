import unittest

import turns as t


class Tests(unittest.TestCase):
    """Check the frozen contract."""

    def test_signed_pace(self):
        self.assertEqual([t.sign(110, k) for k in (100, 101, 120, 121)], [-1, 0, 0, 1])

    def test_one_track_only(self):
        a = [
            t.Call(i, x, g)
            for i, (x, g) in enumerate(
                [
                    (0, (20000, 280000)),
                    (300000, (150000, 150000)),
                    (3300000, (200000, 200000)),
                    (6300000, (150000, 150000)),
                    (14300000, (600000, 600000)),
                    (22300001, (200000, 200000)),
                    (24000000, ()),
                    (25000000, (150000, 150000)),
                ]
            )
        ]
        bins = t.pools(a)
        self.assertEqual(set(bins), {2, 3, 4})
        self.assertEqual(bins[2], (1, (1, -1)))
        self.assertEqual(bins[4], (1, (1,)))
        self.assertEqual(t.pools(a, True)[2], (1, (1, -1, 1)))

    def test_graph_and_copy_filter(self):
        a = [t.Call(1, 0, (100000, 100000))]
        b = [
            t.Call(i, x, (100000 + delta, 99000))
            for i, (x, delta) in enumerate(
                [
                    (20000, 0),
                    (20001, 1001),
                    (100000, 1000),
                    (100001, 1000),
                    (1500000, 0),
                    (1500001, 0),
                ]
            )
        ]
        self.assertEqual(set(t.graph(a, b)), {(0, 1), (0, 2), (0, 3), (0, 4)})
        self.assertEqual(
            t.graph(a, b, True), {(0, 1): 20001, (0, 3): 100001, (0, 4): 1500000}
        )

    def test_must_finish_before_both(self):
        a = [t.Call(2, 0, (120000, 120000)), t.Call(3, 400000, (80000, 80000))]

        def get(end):
            b = [
                t.Call(4, 100000, (150000, 150000)),
                t.Call(5, 600000, (180000, 180000)),
            ]
            q = [a[0], t.Call(3, end, a[1].gaps)]
            return t.steps(q, b, t.graph(q, b))

        self.assertFalse(get(400000))
        self.assertEqual(get(400001), {(1, 1): t.Step(-1, -1, False)})

    def test_greedy_costs_a_round(self):
        self.assertEqual(
            t.greedy({(0, 0): 9, (0, 1): 1, (1, 1): 8, (2, 2): 7, (2, 3): 7}),
            ((0, 1), (2, 2)),
        )

    def test_optional_and_forced(self):
        links = {(0, 0): 3, (0, 1): 1, (1, 1): 1, (1, 2): 3, (3, 4): 2, (4, 5): 2}
        data = {
            (1, 1): t.Step(1, 0, True),
            (1, 2): t.Step(-1, 0, True),
            (4, 5): t.Step(0, 0, False),
        }
        x = t.solve(links, data)
        self.assertEqual(x.path, ((0, 0), (1, 1), (3, 4), (4, 5)))
        self.assertEqual(
            (x.count, x.use, x.low, x.high),
            (3, {(1, 1): 1, (1, 2): 1, (4, 5): 3}, -1, 1),
        )
        self.assertEqual(t.solve({}, {}).count, 1)

    def test_exact_step_decomposition(self):
        d = {
            (1, 1): t.Step(1, t.F(1, 2), True),
            (2, 2): t.Step(-1, 0, False),
            (2, 3): t.Step(0, t.F(1, 4), True),
        }
        self.assertEqual(
            t.summary(d, ((0, 0), (1, 1), (2, 3))), (1, 0, 0, t.F(1, 2), 1)
        )
        self.assertEqual(t.summary(d, None), (1, 1, 1, t.F(3, 4), 2))

    def test_whole_excerpt(self):
        calls = [
            (k, t.Call(k * 10 + i, x + k * 100000, (g, g)))
            for k in [1, 2, 3]
            for i, (x, g) in enumerate(
                [(0, 110000), (2000000, 100000), (4000000, 110000)]
            )
        ]
        q = t.match("sample", calls)
        self.assertEqual(q.roles, (1, 2))
        self.assertEqual((len(q.links), len(q.answer.path), q.answer.count), (3, 3, 1))
        self.assertEqual(q.scores["whole"], (2, 0, 0, 0, 2))
        self.assertEqual(q.answer.use, {(1, 1): 1, (2, 2): 1})
        self.assertEqual(t.match("copy", calls, veto=True).links, {})

    def test_parsing_and_coverage(self):
        rows = t.readrows(
            [
                "REC,Whale,nClicks,TsTo,ICI1,ICI2",
                "sw091bx,3,3,0.0100005,0.02,0.6",
                "sw091bx,4,2,1,0.13,0.1",
                "sw091by,3,3,2,0.14,0.1",
                "sw106ax,1,5,2,0.11,0.2",
            ]
        )
        self.assertEqual(
            rows["sw091bx"],
            [
                (3, t.Call(2, 10000, (20000, 600000))),
                (4, t.Call(3, 1000000, (130000,))),
            ],
        )
        clips, counts = t.panel(rows, t.LATE)
        self.assertEqual([len(v) for v in clips.values()], [1, 0, 0, 0, 0])
        self.assertEqual(counts, (4, 1, 1, 0, 0, 2))

    def test_nesting_and_empty_groups(self):

        def clip(n):
            return t.match(
                "sample",
                [
                    (k, t.Call(k * 10 + i, x + k * 100000, (g, g)))
                    for k in [1, 2]
                    for i, (x, g) in enumerate(
                        [(0, 110000), (2000000, 100000), (4000000, 110000)][:n]
                    )
                ],
            )

        a, b = t.aggregate([clip(3)]), t.aggregate([clip(2)])
        self.assertEqual(t.combine([a, b, t.aggregate([])]), (t.F(1, 2),) * 5)
        self.assertIsNone(t.combine([t.aggregate([])]))
        self.assertEqual(a.support, (2, 0, 0))

    def test_abstain_and_report(self):
        import io
        from contextlib import redirect_stdout

        text = io.StringIO()
        with redirect_stdout(text):
            panels = t.report({}, {})
        self.assertEqual(t.verdict(panels), "LOW")
        self.assertIn("S01 later", text.getvalue())
        self.assertIn("mean NA", text.getvalue())

    def test_reject_bad_bytes(self):
        import tempfile

        with tempfile.TemporaryDirectory() as d:
            (t.Path(d) / "dialogues.csv").write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "digest"):
                t.load(t.Path(d))
