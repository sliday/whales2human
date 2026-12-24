import unittest
from collections import Counter
from itertools import product

import streak as s


def trial(text, bits=None):
    bits = bits or [1] * len(text)
    rows = [
        s.c.Mark(i, role, i * 1000000, 150000 + 50000 * sign, 150000 - 50000 * sign)
        for i, (role, sign) in enumerate(zip(text, bits, strict=True), 2)
    ]
    return [
        s.c.Case(
            "sw061b",
            q,
            rows[i + 1].i if i + 1 < len(rows) else None,
            w,
            False,
            (0,) if w in ("B", "C") else (),
        )
        for i, q in s.c.decisions(rows)[0]
        for w in [s.c.outcome(q, rows, i)]
    ]


class Links(unittest.TestCase):
    def test_miss(self):
        rows = trial("cbacb", [-1, 1, 1, 1, 1])
        self.assertEqual(s.linked(rows), (2, 1, 0, 1, 0, 0))
        self.assertEqual(s.linked(rows, True), (1, 1, 0, 1, 0, 0))

    def test_hit(self):
        rows = trial("cbab", [-1, 1, 1, -1])
        self.assertEqual(s.linked(rows), (1, 1, 1, 0, 0, 0))
        self.assertEqual(s.linked(rows, True), (0, 0, 0, 0, 0, 0))

    def test_run_counts(self):
        rows = trial("cbabca", [-1, 1, 1, -1, -1, 1])
        self.assertEqual(s.run_counts(rows), {3: 1})
        self.assertEqual(s.run_counts(rows[:1] + rows[2:]), {1: 2})

    def test_zero(self):
        rows = trial("cbab", [-1, 1, 1, 0])
        self.assertEqual(s.linked(rows), (1, 0, 0, 0, 0, 0))
        self.assertEqual(s.bounds(trial("cbab", [0, 1, 1, 1])), (0, 0))

    def test_repeats(self):
        rows = trial("cbabbbca", [-1, 1, 1, 1, 1, -1, -1, 1])
        self.assertEqual([len(x) for x in s.paths(rows)], [3])
        self.assertEqual(s.bounds(rows), (3, 2))
        self.assertEqual([len(x) for x in s.paths([rows[0], rows[-2]])], [1, 1])

    def test_independent_bits(self):
        self.assertEqual(s.four_bits(), ((8, 4, 4, 4), (8, 4, 4, 4)))
        self.assertEqual(s.distribution([]), {0: 1})
        self.assertEqual(s.distribution([1, 1]), {0: 16})
        self.assertEqual(s.distribution([2]), {0: 6, 1: 2})
        self.assertEqual(
            s.distribution([3, 2]),
            Counter(
                a * b + b * c + d * e
                for a, b, c, d, e in product([0, 1], repeat=5)
                for _ in range(4)
            ),
        )

    def test_brute(self):
        for text in ["cbabcac", "abcdcbabc", "cbaacbc", "abcdccbad", "abcaabcacb"]:
            rows = trial(text)
            raw = [
                (
                    sum(bool(t.loss and t.hit) for t in cases),
                    sum(bool(t.loss and t.q.vote and not t.hit) for t in cases),
                )
                for signs in product([-1, 1], repeat=len(text))
                for cases in [trial(text, signs)]
            ]
            self.assertEqual(s.bounds(rows), tuple(map(max, zip(*raw, strict=True))))
