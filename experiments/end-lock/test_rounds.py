import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rounds as r


class Marks(unittest.TestCase):
    def test_decimal(self):
        self.assertEqual(r.tick("1.0000005"), 1000000)
        self.assertEqual(r.tick("1.0000015"), 1000002)

    def test_incomplete(self):
        x = r.from_csv(
            2,
            {
                "REC": "sw061b_1",
                "TsTo": "1",
                "Whale": "1",
                "nClicks": "4",
                "ICI1": ".03",
                "ICI2": ".50",
            },
        )
        self.assertEqual(x.t, (1000000, 1030000, 1530000))
        self.assertFalse(x.complete)
        self.assertFalse(x.usable)

    def test_stop(self):
        x = r.from_csv(
            2,
            {
                "REC": "sw061b_1",
                "TsTo": "0",
                "Whale": "1",
                "nClicks": "4",
                "ICI1": ".03",
                "ICI2": "0",
                "ICI3": ".05",
            },
        )
        self.assertEqual(x.t, (0, 30000))
        self.assertFalse(x.complete)

    def test_absolute(self):
        x = r.from_sheet("sw140a_1", 3, [3.0, 0.0, "", "", 1.0, 1.02, 1.62, 9.0])
        self.assertEqual(x.t, (1000000, 1020000, 1620000))
        self.assertTrue(x.usable)
        self.assertIsNone(r.from_sheet("sw140a_1", 5, ["", "", "", "", ""]))


from dataclasses import replace


def row(i, role, start, tail=(100000, 300000)):
    return r.Mark("sw061b1", i, role, (start,) + tuple(start + x for x in tail))


def four():
    return [
        row(1, 1, 0),
        row(2, 2, 100000, (150000, 400000)),
        row(3, 1, 1100000),
        row(4, 2, 1300000),
    ]


class Decisions(unittest.TestCase):
    def test_order(self):
        p, q, a, b = four()
        h = r.decide(four(), set())
        self.assertEqual((h.pa, h.pb, h.lag, h.shift), (300000, 400000, 200000, 100000))
        h = r.decide([replace(p, role=2), replace(q, role=1), a, b], set())
        self.assertEqual((h.pa, h.pb, h.shift), (400000, 300000, 300000))

    def test_suffix(self):
        p, q, a, b = four()
        base = r.decide(four(), set())
        self.assertEqual(
            r.decide(
                [
                    replace(p, t=p.t + (1300001,)),
                    q,
                    replace(a, t=(a.start,)),
                    replace(b, t=(b.start,)),
                ],
                set(),
            ),
            base,
        )
        self.assertEqual(
            r.decide([replace(p, t=p.t + (1300000,)), q, a, b], set()), "history"
        )

    def test_inactivity(self):
        p, q, a, b = four()
        self.assertNotEqual(
            r.decide([p, replace(q, t=q.t + (700000,)), a, b], set()), "history"
        )
        self.assertEqual(
            r.decide([p, replace(q, t=q.t + (700001,)), a, b], set()), "history"
        )

    def test_boundaries(self):
        p, q, a, b = four()
        self.assertEqual(r.decide([p, q, a, row(4, 2, 1119999)], set()), "lag")
        self.assertEqual(r.decide([p, q, a, row(4, 2, 1120000)], set()).shift, -80000)
        self.assertEqual(r.decide([p, q, a, row(4, 2, 1600000)], set()).shift, 400000)
        self.assertEqual(
            r.decide([p, q, row(3, 1, 8100001), row(4, 2, 8200001)], set()), "between"
        )
        self.assertEqual(r.decide([p, q, replace(a, role=3), b], set()), "roles")

    def test_tie_outside(self):
        issues, rejected = r.issue(four() + [row(5, 3, 1300000)])
        self.assertEqual((issues, rejected), ([], {"tie": 2}))

    def test_reserve_before_scoring(self):
        p, q, a, b = four()
        cases, _ = r.issue(
            [
                p,
                q,
                a,
                replace(b, complete=False),
                row(5, 1, 2400000),
                row(6, 2, 2700000),
            ]
        )
        self.assertEqual([c.disjoint for c in cases], [True, False])
        self.assertEqual([c.b.usable for c in cases], [False, True])


class Scores(unittest.TestCase):
    def test_preds(self):
        c = r.issue(four())[0][0]
        self.assertEqual(r.errors(c), (100000, 50000, 0, 150000, 0, 0))
        self.assertEqual(
            r.errors(replace(c, h=r.Forecast(1, 1, 500000, -500000)))[1], 300000
        )

    def test_rounding(self):
        c = r.issue(four())[0][0]
        self.assertEqual(
            r.errors(replace(c, h=r.Forecast(100, 400000, 99999, 0)))[1], 50000.5
        )

    def test_equal_groups(self):
        c = r.issue(four())[0][0]
        d = replace(c, w=tuple(replace(x, rec="sw085a2") for x in c.w))
        e = replace(c, w=tuple(replace(x, rec="sw078a1") for x in c.w))
        self.assertEqual(r.weighted([c, d, e], lambda x: 4 if x == c else 0), 2)

    def test_rotation(self):
        c = r.issue(four())[0][0]
        d = replace(
            c,
            w=tuple(replace(x, row=x.row + 10) for x in c.w),
            h=r.Forecast(300000, 300000, 200000, 300000),
        )
        self.assertEqual(
            r.drift([c, d]), (100000, 50000, 150000, 100000, 200000, 200000, 0, 2)
        )
        e = replace(d, h=r.Forecast(300000, 300000, 200000, -300000))
        self.assertEqual(r.drift([c, e])[-1], 0)

    def test_gate(self):
        self.assertEqual(
            r.verdict(29, 5, 6000, 2, 2, 1, 1, 1, True, True), "INSUFFICIENT"
        )
        self.assertEqual(r.verdict(30, 4, 5000, 2, 2, 1, 1, 1, True, True), "CANDIDATE")
        self.assertEqual(r.verdict(30, 4, 5000, 0, 2, 1, 1, 1, True, True), "FAIL")
        self.assertEqual(
            r.verdict(30, 4, 5000, 1, 2, 1, 1, 1, False, True), "UNCONFIRMED"
        )

    def test_missing_a(self):
        p, q, a, b = four()
        cases, _ = r.issue([p, q, replace(a, complete=False), b])
        self.assertEqual(r.subsets(cases)["all"], cases)
        self.assertEqual(r.paired(cases), [])
        self.assertEqual(r.account(cases), (1, 0, 1, 0, 0))

    def test_miss(self):
        p, q, a, b = four()
        cases, _ = r.issue([p, q, a, replace(b, t=(1300000, 1450000, 1700000))])
        self.assertEqual(r.misses(cases), ["sw061b1:1/2/3/4"])
