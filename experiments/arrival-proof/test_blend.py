import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


class TestBlends(unittest.TestCase):
    def test_endpoints_and_tie(self):
        import blend as b

        left = (2, 2, 2, -1, 7)
        right = (2, 2, 2, 1, 5)
        out = b.scan([(left, right), (right, left)], True)
        self.assertEqual(
            [(t, n) for _, _, t, n, s in out],
            [(0, 1), (F(1, 4), 1), (F(1, 2), 0), (F(3, 4), 1), (1, 1)],
        )
        self.assertTrue(all(k == 2 for _, _, _, _, k in out))
        self.assertEqual(b.interval(left, left, 3), (0, 1, True, True))
        self.assertIsNone(b.interval(left, left, 4))

    def test_strict_bounds(self):
        import blend as b

        u = (-1, 1, 1, -2, 3)
        v = (2, 1, 1, 1, 3)
        self.assertEqual(b.interval(u, v, 3), (F(1, 3), F(2, 3), False, False))
        self.assertIsNone(b.interval((0, 1, 1, -3, 5), (0, 1, 1, -3, 5), 3))
        self.assertEqual(
            [n for _, _, _, n, _ in b.scan([(u, v)], True)], [0, 0, 0, 1, 0, 0, 0]
        )
        self.assertTrue(all(n == k == 0 for _, _, _, n, k in b.scan([], True)))

    def test_report(self):
        from contextlib import redirect_stdout
        from io import StringIO

        import blend as b

        x = (1, 2, 3, 9, -3)
        f = StringIO()
        with redirect_stdout(f):
            b.report([(("file", 1, 100, 200, 300), x, x)], True)
        self.assertIn(
            "blend triangles min max t strict universal 1 1 1 0 1 1", f.getvalue()
        )
        self.assertIn("span file 1 100 200 300 backward [0,1]", f.getvalue())
