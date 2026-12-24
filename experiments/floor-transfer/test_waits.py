import unittest
from fractions import Fraction as F
from itertools import permutations, product

import waits as w


class Waits(unittest.TestCase):
    def test_exact(self):
        for limits in product(range(3), repeat=4):
            for gaps in ((2, 3, 3, 1), (1, 3, 2, 2)):
                good = [
                    p
                    for p in permutations(range(4))
                    if all(gaps[j] > limits[i] for i, j in enumerate(p))
                ]
                if not good:
                    with self.assertRaises(ValueError):
                        w.margins(limits, gaps)
                    continue
                mat = w.margins(limits, gaps)
                self.assertEqual(
                    mat,
                    [
                        [F(sum(p[i] == j for p in good), len(good)) for j in range(4)]
                        for i in range(4)
                    ],
                )

    def test_shared_anchor(self):
        from test_handoff import example, mark

        r = example() + [mark(6, 2, 4), mark(7, 1, 5), mark(8, 3, 6)]
        cases = w.build({"sw061b": r})
        rows = [a for a in cases if a.case.q.c.role == 3]
        self.assertEqual([a.pattern for a in rows], ["ABA"] * 3)
        self.assertEqual([a.prob for a in rows], [0, 0, 1])
        self.assertEqual(len({a.anchor for a in rows}), 1)
        self.assertEqual(w.paired(cases), (0, 0, 0, 0, 0, None, None))

    def test_bba_late_and_competitor_tie(self):
        from test_handoff import example, mark

        r = example()[:3] + [mark(5, 2, 3), mark(6, 1, 4), mark(7, 3, 5), mark(8, 2, 5)]
        rows = w.build({"sw061b": r})
        a = next(x for x in rows if x.case.q.a.i == 6)
        self.assertEqual((a.pattern, a.prob), ("BBA", 0))
        self.assertEqual(w.build({"sw061b": r[:5]})[-1].prob, None)

    def test_matching(self):
        from dataclasses import replace

        from test_handoff import example, mark

        a = next(
            x
            for x in w.build({"sw061b": example() + [mark(6, 3, 4)]})
            if x.case.q.a.i == 5
        )
        self.assertEqual(a.pattern, "ABA")
        b = replace(a, pattern="BBA", case=replace(a.case, result="B"))
        self.assertEqual(w.paired([a, a, b]), (1, 1, 2, 1, 1, 1, 0))

    def test_reconcile(self):
        from test_handoff import example, mark

        cases = w.build({"sw061b": example() + [mark(6, 3, 4), mark(7, 1, 5)]})
        self.assertEqual(
            w.tab([a for a in cases if a.pattern == "ABA"]), (2, 1, 1, 0, 1, 1, 1, 1, 0)
        )
