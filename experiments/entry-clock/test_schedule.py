import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schedule as s


def quartet(i, t, l):
    return [
        s.r.Mark(
            "sw091b_1", i + j, j + 1, (t + j * l, t + j * l + 50000, t + j * l + 100000)
        )
        for j in (0, 1)
    ]


class Schedule(unittest.TestCase):
    def setUp(self):
        self.seq = (
            quartet(0, 0, 30000)
            + quartet(2, 2000000, 100000)
            + quartet(4, 4000000, 150000)
        )

    def test_both_histories(self):
        changed = s.shift(self.seq, {3: 50000, 5: -50000})
        self.assertEqual(s.signature(self.seq), s.signature(changed))
        self.assertEqual(changed[3].t, (2150000, 2200000, 2250000))
        self.assertEqual(changed[5].t, (4100000, 4150000, 4200000))
        self.assertNotEqual(
            s.signature(self.seq), s.signature(s.shift(self.seq, {3: 400001}))
        )

    def test_order(self):
        self.assertNotEqual(
            s.signature(self.seq), s.signature(s.shift(self.seq, {3: -100000}))
        )
        seq = self.seq[:2] + [s.r.Mark("sw091b_1", 23, 2, (200000,))]
        self.assertNotEqual(s.signature(seq), s.signature(s.shift(seq, {1: 70000})))

    def test_solve(self):
        upper, moves, failed = s.solve(self.seq)
        self.assertEqual((upper, moves, failed), ((2, 2), {3: 50000, 5: -50000}, False))
        self.assertEqual(s.solve(self.seq[:4]), ((0, 0), {}, False))

    def test_tie_priority(self):
        self.assertEqual(s.objective(49999, 7), 1)
        self.assertEqual(s.objective(-50000, 7), 9)
        self.assertEqual(s.objective(0, 7), 0)
