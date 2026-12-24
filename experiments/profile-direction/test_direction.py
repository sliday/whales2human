"""Synthetic tests, including no decision, sign symmetry and a future-only match."""

import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import challenge, decide, reference_axes, score

X = (1.0, 0.0, 0.0, 0.0, 0.0)
Y = (0.0, 1.0, 0.0, 0.0, 0.0)


def history(x):
    return {day: {n: x for n in range(3)} for day in ("a", "b")}


class Direction(unittest.TestCase):
    def test_reverse(self):
        axes = reference_axes(history(X), history(Y))
        self.assertEqual(decide(X, Y, axes)[0], 1)
        self.assertEqual(decide(Y, X, axes)[0], -1)
        self.assertIsNone(decide(Y, Y, axes)[0])

    def test_unsupported(self):
        left = history(X)
        del left["b"]
        axes = reference_axes(left, history(Y))
        self.assertIsNone(decide(X, Y, axes)[0])

    def test_reversal(self):
        axes = {"full": X, "a": Y}
        self.assertIsNone(decide(X, Y, axes)[0])
        calls = {i: (i, -i, 0, 0, 0) for i in range(4)}
        result = challenge(calls, axes)
        self.assertEqual(result["flip"], 6)
        self.assertEqual(result["union_bound"], 3)

    def test_no_future(self):
        days = {
            (day, "U"): {"B": {n: X for n in range(3)}, "C": {n + 3: Y for n in range(3)}}
            for day in ("b", "a")
        }
        out = score(days, Counter())
        self.assertEqual([r["day"] for r in out["pairs"]], ["b"])


if __name__ == "__main__":
    unittest.main()
