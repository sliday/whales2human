import sys
import unittest
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo as e


def mark(i, times, role=None):
    return e.r.Mark("sw091bX", i, role or i, tuple(t * 1000 for t in times))


a = mark(2, [0, 100, 300])
b = mark(3, [60, 170, 320, 500])


def ex():
    return e.issue(a, b, set())


class Test(unittest.TestCase):
    def test_decide(self):
        t = ex()
        self.assertEqual(
            (t.x, t.y, t.u, t.v, t.s, t.k, t.age, t.lag),
            (110000, 150000, 100000, 200000, 1, 3, 20000, 60000),
        )
        self.assertEqual(e.outcome(b), 180000)

    def test_min_age(self):
        self.assertEqual(e.issue(replace(a, t=(0, 100000, 300001)), b, set()), "age")

    def test_max_age(self):
        t = mark(3, [60, 260, 600])
        self.assertEqual(e.issue(a, t, set()).age, 300000)
        self.assertEqual(e.issue(a, replace(t, t=t.t[:2] + (600001,)), set()), "age")

    def test_suffix(self):
        self.assertEqual(
            e.issue(
                replace(a, t=a.t + (320001,), complete=False),
                replace(b, t=b.t[:3], complete=False),
                set(),
            ),
            ex(),
        )
        self.assertEqual(e.issue(replace(a, t=a.t + (320000,)), b, set()), "age")

    def test_reject(self):
        self.assertEqual(e.issue(a, b, {0}), "tie")
        self.assertEqual(e.issue(a, replace(b, role=2), set()), "role")
        self.assertEqual(e.issue(a, mark(3, [19, 160, 320]), set()), "lag")
        self.assertEqual(e.issue(a, mark(3, [60, 70, 320]), set()), "B")
        self.assertEqual(e.issue(mark(2, [0, 10, 300]), b, set()), "A")

    def test_horizon(self):
        for gap, want in (
            (19999, "invalid"),
            (20000, 20000),
            (600000, 600000),
            (600001, "invalid"),
        ):
            self.assertEqual(e.outcome(replace(b, t=b.t[:3] + (320000 + gap,))), want)
        self.assertEqual(e.outcome(replace(b, t=b.t[:3])), "missing")

    def test_mirror(self):
        q = ex()
        z = e.issue(mark(2, [0, 200, 300]), b, set())
        self.assertEqual(z.s, -1)
        self.assertEqual(e.distance(q, z, True), 0)
        self.assertEqual(q.end, z.end)
        self.assertEqual(e.distance(q, replace(q, k=5, age=24000), True), 404000)

    def test_tied_onset(self):
        hits, d = e.build([b, a, mark(4, [60, 170, 320])])
        self.assertEqual(hits, [])
        self.assertEqual(d, {"tie": 2})

    def test_reserve(self):
        q = ex()
        later = replace(q, end=q.end + 999999, row=5)
        other = replace(later, row=6, end=q.end + 1000000)
        self.assertEqual(e.screen([other, later, q], "space"), [q, other])

    def test_copy(self):
        self.assertFalse(ex().close)
        self.assertTrue(e.issue(mark(2, [0, 168, 300]), b, set()).close)
        self.assertTrue(e.issue(mark(2, [0, 110, 260]), b, set()).close)

    def test_forecast(self):
        q = ex()
        train = [(replace(q, row=i, u=140000, v=140000), 110000) for i in range(25)]
        self.assertIsNone(e.fit(q, train[:-1]))
        p = e.fit(q, train)
        self.assertEqual((p.base, p.guess(1), p.guess(-1)), (110000, 120000, 100000))
        self.assertEqual(replace(p, base=21000).guess(-1), 20000)

    def test_no_innovation(self):
        t = ex()
        p = e.fit(t, [(replace(t, row=i), 110000) for i in range(25)])
        self.assertEqual(p.guess(1), p.base)
        self.assertEqual(p.guess(-1), 90000)

    def test_controls(self):
        t = ex()
        p = e.Fit(120000, 120000, 0, 10000)
        rows = [
            (replace(t, row=i, u=u, v=v), p, 110000)
            for i, (u, v) in enumerate(
                [(100000, 200000), (200000, 100000), (100000, 100000)], 1
            )
        ]
        rows[-1] = (rows[-1][0], replace(p, scale=0), 110000)
        out = e.errors(rows)
        self.assertEqual([v.move for v in out], [True, True, False])
        self.assertEqual([v.loss[-1] for v in out], [10000, 10000, 10000])
        self.assertEqual(out[0].loss[2], 20000)
        self.assertEqual(out[1].loss[2], 0)

    def test_group_weights(self):
        t = ex()
        p = e.Fit(120000, 120000, 0, 10000)
        rows = [
            (replace(t, row=i, rec="sw" + g + "X"), p, y)
            for i, (g, y) in enumerate(
                [("091b", 110000), ("091b", 110000), ("100b", 130000)]
            )
        ]
        a = e.errors(rows)
        self.assertEqual(e.losses(a)[2], 10000)
        self.assertEqual(e.losses(a, False)[2], F(40000, 3))
