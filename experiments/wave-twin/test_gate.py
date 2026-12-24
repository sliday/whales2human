import unittest
from pathlib import Path

import numpy as np

import twin as t


class Gate(unittest.TestCase):
    def test_switch(self):
        self.assertTrue(Path(__file__).with_name("gate.py").is_file(), "missing switch")
        import gate as g

        for close in [False, True]:
            x = t.Result((), (1, 0, 1, 0.5, 0.5, 1), False, close)
            expected = [1, 0.5, 0.5, 1] if close else [0, 0, 0, 0]
            self.assertEqual(list(g.extend(x).scores[6:]), expected)
        self.assertEqual(len(list(t.sources((6, 7)))), 10)

    def test_rivals(self):
        self.assertTrue(
            Path(__file__).with_name("gate.py").is_file(), "missing verdict"
        )
        import gate as g

        def pair(close):
            return g.extend(
                t.Result((), (float(close), float(not close), 1, 0, 0, 0), False, close)
            )

        d = {
            (k, j): [pair(True)] * 10 + [pair(False)] * 10
            for k in (6, 7)
            for j in "abcde"
        }
        self.assertEqual(g.decide(d), "pass")
        self.assertEqual(g.decide({}), "inconclusive")
        self.assertEqual(g.decide({k: [pair(True)] * 20 for k in d}), "inconclusive")
        for k in d:
            if k[0] == 6:
                d[k] = [pair(True)] * 20
        self.assertEqual(g.decide(d), "fail")
        self.assertAlmostEqual(t.summarize(d)[6], 1)

    def test_recount(self):
        self.assertTrue(
            Path(__file__).with_name("gate_check.py").is_file(),
            "missing second calculation",
        )
        import gate_check as c

        d = {
            (6, "a"): [t.Result((), (1, 0, 1, 0, 0, 1), False, True)],
            (7, "a"): [t.Result((), (0, 1, 1, 1, 1, 0), False, False)],
        }
        np.testing.assert_allclose(
            c.recount(d), [0.5, 0.5, 1, 0.5, 0.5, 0.5, 1, 0.5, 0.5, 1]
        )
