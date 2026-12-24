import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify as v


class Independent(unittest.TestCase):
    def test_optimality(self):
        M = [[2, -1], [1, 3]]
        self.assertEqual(v.certify(M, [0, 1], True), 5)
        self.assertEqual(v.certify(M, [1, 0], False), 0)
        with self.assertRaises(AssertionError):
            v.certify(M, [1, 0], True)
        with self.assertRaises(AssertionError):
            v.certify(M, [0, 0], False)

    def test_gradient(self):
        self.assertEqual(v.kernel(-60000), (0, 0, 0, 0))
        self.assertEqual(v.kernel(170000), (0.25, 0.75, 0, 0))

    def test_diff(self):
        self.assertEqual(v.altbits(0, 40000, 20000), (False, False))
        self.assertEqual(v.altbits(60000, 40000, 30000), (False, True))

    def test_dual_and_issue(self):
        from test_schedule import quartet

        marks = (
            quartet(0, 0, 30000)
            + quartet(2, 2000000, 100000)
            + quartet(4, 4000000, 150000)
        )
        rows, when, n = v.rebuild(marks)
        self.assertEqual(
            (n, len(rows), sorted(when.values())), (4, 2, [100000, 150000])
        )
        self.assertEqual([x.keep for x in rows], [True, False])
        self.assertEqual(
            v.verify_schedule(
                marks, {(marks[0].rec, 3): 50000, (marks[0].rec, 5): -50000}
            ),
            (2, 2),
        )
        with self.assertRaises(AssertionError):
            v.verify_schedule(marks, {(marks[0].rec, 5): -1000})

    def test_law(self):
        base = (0.2,) * 5
        self.assertEqual(v.probs(base, (0,) * 4), base)
        t = v.probs(base, v.features(80000))
        self.assertAlmostEqual(t[1] / t[0], 2)
        self.assertAlmostEqual(t[2] / t[0], 2**-0.5)

    def test_signed_certificates(self):
        rows = [
            v.ch.Pair("test", ("a",), 40000, 0, 20000),
            v.ch.Pair("test", ("a",), 80000, 0, 40000),
        ]
        self.assertEqual(v.verify_bounds(rows, "correct", False), (2, 1, 1.5, 2))
