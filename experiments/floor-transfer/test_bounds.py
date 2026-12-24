import itertools
import unittest

import bounds as b


class Exact(unittest.TestCase):
    def test_sparse(self):
        for mask in itertools.product((False, True), repeat=9):
            costs = [
                [
                    ((i * 5 + j * 7) % 9 - 4) if mask[3 * i + j] else None
                    for j in range(3)
                ]
                for i in range(3)
            ]
            options = [
                sum(costs[i][j] for i, j in enumerate(p))
                for p in itertools.permutations(range(3))
                if all(costs[i][j] is not None for i, j in enumerate(p))
            ]
            if options:
                self.assertEqual(b.assign(costs)[0], min(options))
            else:
                with self.assertRaises(ValueError):
                    b.assign(costs)

    def test_two_waits(self):
        from test_handoff import example, mark

        r = example() + [
            mark(6, 3, 4),
            mark(7, 1, 5),
            mark(8, 2, 6),
            mark(9, 1, 7),
            mark(10, 3, 9),
        ]
        pools = b.prepare({"sw061b": r})
        pool = next(
            group
            for group in pools
            if len(group) == 2 and group[0][0][0].case.q.c.role == 3
        )
        # The second anchor also carries a nonfinal CBA issue on row 8.
        # Moving the five-second wait to the first makes a tie on row 7.
        self.assertEqual(b.replaceable([pool], False), (2, 3, 2))
        self.assertEqual(b.replaceable([pool], True), (0, 0, 0))
        self.assertEqual(b.interval([pool], {"ABA": 1}, False), (1, 2))
        self.assertEqual(b.contrast([pool], False), (-1, -0.5))
        self.assertIsNone(b.contrast([pool], True))
