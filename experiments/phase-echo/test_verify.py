import sys
import unittest
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo as e
import verify as v
from test_echo import a, b, ex, mark


class TestIndependent(unittest.TestCase):
    def test_slope(self):
        # A moves from 30 to 20, then saturates; B peaks at k=2.
        self.assertEqual(
            v.slope([(30000, 30000, -10000, F(1, 3)), (60000, 80000, 10000, F(2, 3))]),
            (10000, 2),
        )

    def test_independent(self):
        self.assertEqual(v.see(a, b, False), ex())
        self.assertEqual(v.see(a, b, True), "tie")
        self.assertEqual(v.see(replace(a, t=a.t + (320001,)), b, False), ex())

    def test_reject(self):
        self.assertEqual(v.see(mark(2, [0, 100, 301]), b, False), "age")
        self.assertEqual(v.see(a, replace(b, role=a.role), False), "role")

    def test_screen(self):
        # reflection is 1ms before a target click: order preserved but screen changes
        c = mark(3, [60, 201, 320, 440])
        t = e.issue(a, c, set())
        base = v.signature([a, c])
        new = v.changes([a, c], [t])
        ok, detail = v.compare(base, v.signature(new), {t.key})
        self.assertEqual(ok, (True, True, False, True, True, False))
        self.assertIn("close", str(detail))

    def test_interleave(self):
        self.assertEqual(
            v.compare(
                v.signature([a, b]), v.signature(v.changes([a, b], [ex()])), {ex().key}
            )[0],
            (True, True, True, False, False, False),
        )

    def test_hold_second(self):
        c = mark(3, [60, 230, 320, 440])
        t = e.issue(a, c, set())
        self.assertTrue(
            all(
                v.compare(
                    v.signature([a, c]), v.signature(v.changes([a, c], [t])), {t.key}
                )[0]
            )
        )

    def test_check_duplicate(self):
        with self.assertRaises(AssertionError):
            v.audit([a, a, b])
