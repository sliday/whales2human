import contextlib
import io
import unittest

import numpy as np


class Report(unittest.TestCase):
    def test_verdict_and_report(self):
        import twin as t

        self.assertTrue(hasattr(t, "report"), "report not defined")

        def fixture(correct):
            return t.Result(
                ((11000,) * 3, (22000,) * 3), (correct, 0, 1, 0, 0, 0), False, False
            )

        d = {
            (k, g): [fixture(1)] * 18 + [fixture(0)] * 2
            for k in (4, 5)
            for g in "abcde"
        }
        self.assertEqual(t.verdict(d), "pass")
        s = io.StringIO()
        with contextlib.redirect_stdout(s):
            t.report(d)
        self.assertIn("0.9000", s.getvalue())
        self.assertIn("11000", s.getvalue())
        for k in list(d):
            if k[0] == 4:
                d[k] = [fixture(0)] * 20
        self.assertEqual(t.verdict(d), "fail")
        self.assertAlmostEqual(t.summarize(d)[0], np.mean([0, 0.9]))
