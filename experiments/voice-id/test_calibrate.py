import itertools
import runpy
import unittest
from pathlib import Path

f = runpy.run_path(str(Path(__file__).with_name("calibrate.py")))


class Tests(unittest.TestCase):
    def test_exact(self):
        # (row, observed, threshold, need higher); check all 3-row panels incl ties
        for panel in itertools.product(
            itertools.product([0, 1], [0, 1], [False, True]), repeat=3
        ):
            q = [(i, *p) for i, p in enumerate(panel)]
            ans = f["bound"](q)

            def score(pair, q=q):
                return sum(
                    (pair[x] > 2 * t if up else pair[x] < 2 * t) for _, x, t, up in q
                )

            self.assertEqual(
                ans[0],
                max(map(score, itertools.combinations_with_replacement((-1, 1, 3), 2))),
            )
            self.assertEqual(ans[0] + len(ans[1]), 3)
            self.assertEqual(
                f["shift"](q), max(score((b, b + 2)) for b in range(-3, 4))
            )

    def test_fusion(self):
        self.assertEqual(f["combine"]("A", "-", "B"), ("B", "-"))
        self.assertEqual(f["combine"]("A", "A", "B"), ("A", "-"))
        self.assertEqual(f["combine"]("A", "A", "A"), ("A", "A"))
        self.assertEqual(f["combine"]("B", "B", "="), ("B", "-"))


if __name__ == "__main__":
    unittest.main()
