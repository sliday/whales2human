import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import challenge as c


class Geometry(unittest.TestCase):
    def test_strict(self):
        self.assertEqual(c.metrics(100, 100, 50), (0, 1, 1))
        self.assertEqual(c.metrics(100, 99, 50), (1, 0, -1))
        self.assertEqual(c.metrics(-1, -1, 40), (0, 1, 0))
        self.assertEqual(c.metrics(99, 100, 50), (0, 0, 0))

    def test_floor(self):
        self.assertEqual(c.free(40000, 40001), (1, 1))
        self.assertEqual(c.free(40001, 40002), (0, 1))
        self.assertEqual(c.free(0, 39999), (0, 0))
        self.assertEqual(c.free(1000000, 999999), (0, 1))

    def test_assignment(self):
        from itertools import permutations

        for mat in (
            [[1, -1, -1], [1, -1, 0], [-1, 0, 1]],
            [[1, 1], [0, 1]],
            [[1]],
            [[0, -1], [1, 0]],
        ):
            vals = [
                sum(row[j] for row, j in zip(mat, order, strict=True))
                for order in permutations(range(len(mat)))
            ]
            a, b, m, d = c.bounds(mat)
            self.assertEqual(
                (a, b, m, d), (vals[0], min(vals), c.F(sum(vals), len(vals)), max(vals))
            )

    def test_movable_not_span(self):
        rows = [
            c.Pair("g", ("a",), -100, 0, 40000),
            c.Pair("g", ("a",), -500, 0, 60000),
        ]
        summary = c.audit(rows, "distance")
        self.assertEqual((summary.vary, summary.span, summary.move), (2, 0, 2))
        self.assertEqual(summary.total, (100600,) * 4)

    def test_weight_and_scope(self):
        rows = [
            c.Pair("g", ("a",), 40000, 0, 20000),
            c.Pair("g", ("b",), 40000, 0, 20000),
            c.Pair("h", ("c",), 20000, 0, 20000),
        ]
        self.assertEqual(c.audit(rows, "correct").weighted, (0.5,) * 4)
        self.assertEqual(c.audit(rows, "correct").total, (2,) * 4)

    def test_local(self):
        rows = [
            c.Pair("g", ("a",), 40000, 0, 20000),
            c.Pair("g", ("b",), 80000, 0, 40000),
        ]
        self.assertEqual(c.audit(rows, "correct").total, (2,) * 4)
        self.assertEqual(c.audit(rows, "correct", True).total, (2, 1, 1.5, 2))

    def test_sort_not_normalized_mass(self):
        p = (0.1, 0.1, 0.1, 0.1, 0.6)
        a = c.timing(p, 440000, 1)
        self.assertEqual(a[1], a[3])
        self.assertLess(a[2], a[0])
        self.assertGreater(a[1], a[2])
        self.assertEqual(c.timing(p, 440000, 0)[:4], (0,) * 4)

    def test_link_by_rec_and_row(self):
        e = c.e
        p = e.r.Mark("sw091b_1", 1, 2, (0, 100000, 500000))
        q = e.r.Mark(p.rec, 2, 1, (200000, 300000, 450000))
        a = e.r.Mark(p.rec, 3, 2, (1300000, 1400000, 1450000))
        b = e.r.Mark(p.rec, 4, 1, (1400000, 1550000, 1670000))
        other = e.r.Mark("sw091b_2", 3, 1, (1300000,))
        marks = [other, a, p, b, q]
        rows = e.score(e.collect(marks)[0], [])
        pair = c.delays(rows, marks)[0]
        self.assertEqual((pair.d, pair.lag), (250000, 100000))
        self.assertEqual(
            c.parent(marks, False),
            [c.Pair("091b", (p.rec, 2, 1, True), 250000, -120000, 100000)],
        )
