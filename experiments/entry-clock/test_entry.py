import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import entry as e


def mark(row, role, start, *tail):
    return e.r.Mark("sw091b_demo", row, role, (start, *tail))


P = mark(1, 7, 0, 200000, 600000)
Q = mark(2, 3, 100000, 200000, 400000)
A = mark(3, 7, 1200000)


class Opportunity(unittest.TestCase):
    def test_cutoff(self):
        key = e.decide((P, Q, A), set())
        self.assertEqual(key, e.X(A.rec, 3, 7, 3, 600000, 300000, 100000, 1100000))
        for t in [600001, 1200000]:
            self.assertEqual(
                e.decide((mark(1, 7, 0, 200000, 600000, t), Q, A), set()), "history"
            )
        self.assertEqual(
            e.decide(
                (
                    mark(1, 7, 0, 200000, 600000, 1200001),
                    Q,
                    mark(3, 7, 1200000, 1230000),
                ),
                set(),
            ),
            key,
        )

    def test_switch(self):
        x = e.decide((P, Q, mark(3, 3, A.start)), set())
        self.assertEqual((x.h, x.d, x.age, x.b), (-100000, -300000, 1200000, 7))

    def test_rejections(self):
        self.assertEqual(e.decide((P, Q, A), {0}), "tie")
        self.assertEqual(e.decide((P, Q, mark(3, 5, A.start)), set()), "roles")
        self.assertEqual(e.decide((P, mark(2, 3, 19999), A), set()), "lag")
        self.assertEqual(e.decide((P, Q, mark(3, 7, 1099999)), set()), "between")
        self.assertEqual(e.decide((P, Q, mark(3, 7, 8100001)), set()), "between")
        self.assertEqual(
            e.decide((mark(1, 7, 0, 19999, 500000), Q, A), set()), "history"
        )

    def test_horizon(self):
        for t, y in [
            (19999, 0),
            (20000, 1),
            (139999, 1),
            (140000, 2),
            (260000, 3),
            (380000, 4),
            (500000, 4),
            (500001, 0),
        ]:
            self.assertEqual(e.label(A.start, 3, mark(4, 3, A.start + t), set())[0], y)
        for role, ties, why in [
            (3, {1220000}, "tie"),
            (7, set(), "other"),
            (3, set(), "early"),
        ]:
            u = 1220000 if ties else 1219999
            self.assertEqual(e.label(A.start, 3, mark(4, role, u), ties), (0, why))
        self.assertEqual(e.label(A.start, 3, None, set()), (0, "end"))

    def test_reserve_even_on_miss(self):
        marks = [
            mark(
                2 * i + j,
                role,
                i * 2000000 + off,
                i * 2000000 + off + 50000,
                i * 2000000 + off + 100000,
            )
            for i in range(4)
            for j, role, off in [(0, 7, 0), (1, 3, 100000)]
        ]
        marks[3] = mark(3, 3, 2010000 + 10000, 2060000, 2110000)
        cases, _ = e.collect(marks[:-1])
        self.assertEqual([v.keep for v in cases], [True, False, True])
        self.assertEqual(cases[-1].why, "end")

    def test_no_forward_scan(self):
        cases, rejected = e.collect([Q, A, P, mark(4, 7, 1200001), mark(5, 3, 1300000)])
        self.assertEqual(
            (len(cases), cases[0].why, sum(rejected.values())), (1, "other", 2)
        )
        self.assertEqual(e.collect([P, Q, A, mark(4, 3, A.start)])[0], [])


class Scores(unittest.TestCase):
    def setUp(self):
        self.x = e.decide((P, Q, A), set())
        self.u = (0.2,) * 5

    def test_scale(self):
        from dataclasses import replace

        y = replace(self.x, age=self.x.age + 1000000, pb=100000, h=-50000)
        self.assertEqual(e.distance(self.x, y, False), 6000000)
        self.assertEqual(e.distance(self.x, y, True), 15000000)

    def test_neighbors(self):
        from dataclasses import replace

        rows = [
            e.Case(replace(self.x, row=i), False, int(i < 37), "x")
            for i in range(37, 0, -1)
        ]
        self.assertEqual(
            e.knn(self.x, rows, True), (1 / 41, 37 / 41, 1 / 41, 1 / 41, 1 / 41)
        )
        self.assertEqual(
            e.knn(self.x, rows[:1], False), (2 / 6, 1 / 6, 1 / 6, 1 / 6, 1 / 6)
        )

    def test_direction(self):
        pred = e.tilt(self.u, 200000)
        self.assertAlmostEqual(pred[2] / pred[0], 2)
        self.assertAlmostEqual(pred[1] / pred[0], 2**-0.5)
        self.assertAlmostEqual(sum(pred), 1)
        self.assertAlmostEqual(
            e.tilt(self.u, 140000)[2] / e.tilt(self.u, 140000)[0], 2**0.25
        )
        self.assertEqual(e.tilt(self.u, -200000), e.tilt(self.u, 800000))

    def test_decomposition(self):
        import math

        a = e.loss(self.u, 0)
        b = e.loss(self.u, 2)
        self.assertEqual(a[2], 0)
        self.assertAlmostEqual(b[2], math.log(4))
        self.assertAlmostEqual(b[0], b[1] + b[2])

    def test_rotated_loss_not_probability(self):
        from dataclasses import replace

        first = e.Case(self.x, True, 3, "join")
        second = e.Case(replace(self.x, row=4, pa=100000), False, 2, "join")
        third = e.Case(replace(self.x, row=5, h=-100000), False, 0, "end")
        a, b, c = e.score([first, second, third], [])
        self.assertTrue(a.move and b.move)
        self.assertFalse(c.move)
        self.assertAlmostEqual(
            a.losses["rotate"][0],
            (
                e.loss(e.tilt(self.u, 300000), 3)[0]
                + e.loss(e.tilt(self.u, -200000), 3)[0]
            )
            / 2,
        )
        self.assertEqual(c.losses["rotate"], c.losses["finish"])

    def test_group_weights(self):
        from dataclasses import replace

        f = lambda x: e.Case(x, True, 0, "end")
        rows = e.score(
            [
                f(self.x),
                f(replace(self.x, row=8)),
                f(replace(self.x, rec="sw133b_1", pa=30000)),
            ],
            [],
        )
        self.assertAlmostEqual(e.avg(rows, lambda t: t.c.x.pa), 315000)

    def test_gate(self):
        self.assertEqual(
            e.gate(59, 40, 5, 0.02, 0.001, True, True, True), "inconclusive"
        )
        self.assertEqual(e.gate(60, 25, 4, 0.005, 0.001, True, True, True), "candidate")
        self.assertEqual(e.gate(60, 25, 4, 0.005, 0, True, True, True), "fail")
        self.assertEqual(e.gate(60, 25, 4, 0.005, 0.002, False, True, True), "fail")
        self.assertEqual(
            e.gate(60, 25, 4, 0.005, 0.001, True, False, True), "secondary unsupported"
        )


class Accounting(unittest.TestCase):
    def test_drop_and_refit_rotations(self):
        from dataclasses import replace

        x = e.decide((P, Q, A), set())
        end = e.Case(x, True, 0, "end")
        other = e.Case(replace(x, row=4, pa=100000), False, 0, "other")
        views = e.screens([end, other], [])
        self.assertEqual([len(part) for part in views.values()], [2, 1, 1])
        self.assertEqual(views["observed"][0].c, other)
        self.assertEqual(views["spaced"][0].c, end)
        self.assertFalse(views["observed"][0].move)
        self.assertTrue(views["all"][0].move)
        self.assertEqual(list(dict(e.slices(views["all"]))), ["all", "091b"])

    def test_omit(self):
        from dataclasses import replace

        x = e.decide((P, Q, A), set())
        end = e.Case(x, True, 0, "end")
        other = e.Case(replace(x, rec="sw134a_1"), False, 0, "other")
        v = dict(e.slices(e.score([end, other], [])))
        self.assertEqual(v["-091b"][0].c, other)
        self.assertEqual(v["-133b"][0].c, end)
