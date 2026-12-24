import unittest
from fractions import Fraction as F
from itertools import product

import rotate as r
import test_streak as fixture


class Rotation(unittest.TestCase):
    def test_exhaustive(self):
        word = "abcaacbcabca"
        actual = [1, 1, -1, -1, 1, 0, -1, 1, -1, 1, 1, 1]
        pos = [
            [j for j, s in enumerate(word) if s == role and actual[j]] for role in "abc"
        ]
        cases = fixture.trial(word, actual)
        rows = [
            r.c.Mark(i, role, i * 1000000, 150000 + 50000 * val, 150000 - 50000 * val)
            for i, (role, val) in enumerate(zip(word, actual, strict=True), 2)
        ]
        pred = r.evaluate(cases, r.donors([("toy", rows)]))
        sums = [0, 0, 0, F(0)]
        n = 0
        for offsets in product(*(range(len(ps)) for ps in pos)):
            bits = actual.copy()
            for ps, k in zip(pos, offsets, strict=True):
                for j, idx in enumerate(ps):
                    bits[idx] = actual[ps[(j + k) % len(ps)]]
            scored = [t for t in fixture.trial(word, bits) if t.loss]
            active = {t.q.a.i for t in scored if t.q.vote}
            sums[0] += len(active)
            sums[1] += sum(t.hit for t in scored)
            sums[2] += sum(t.target in active for t in scored if t.q.vote)
            sums[3] += sum(
                (t.q.probs()[4] - (t.result == "B")) ** 2 for t in scored
            ) / len(scored)
            n += 1
        self.assertGreater(sums[2], 0)
        self.assertEqual(pred[:4], tuple(F(x, n) for x in sums))

    def test_resets(self):
        rows = [fixture.s.c.Mark(i, 1, i * 1000000, 50000, 100000) for i in [2, 3]]
        pool = r.donors(
            [
                ("a", rows),
                (
                    "a",
                    [
                        r.c.Mark(4, 1, 0, 100000, 50000),
                        r.c.Mark(5, 1, 0, 50000, 50000),
                        r.c.Mark(6, 1, 0, 10000, 20000),
                    ],
                ),
            ]
        )
        self.assertEqual(pool[2], {-1: 2})
        self.assertEqual(pool[4], {1: 1})
        self.assertEqual(pool[5], {0: 1})
        self.assertNotIn(6, pool)
