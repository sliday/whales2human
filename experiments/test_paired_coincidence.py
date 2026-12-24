"""Synthetic checks. Run with python3 -I experiments/test_paired_coincidence.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

replay = runpy.run_path(str(Path(__file__).with_name('paired_coincidence.py')))
Mark = replay['swing']['Mark']
coincidence = replay['coincidence']


def motion(n):
    x = np.zeros((n, 6))
    x[:, 0] = np.arange(n)
    x[:, 3] = (-1.)**np.arange(n) * (1 + np.arange(n))
    return x


def mark(line, end, role, slow=False):
    gaps = (.125, .375, .25, .25) if slow else (.25,)*4
    return Mark(line, end-1, 1, gaps, role, 'test')


class TestReplay(unittest.TestCase):
    def test_alignment(self):
        x = motion(51)
        self.assertAlmostEqual(coincidence(x, 50), 0)
        x[:, 3] = 1
        x[10:, 3] = -7
        x[:, 0] = 0
        x[10:, 0] = 2
        self.assertAlmostEqual(coincidence(x, 50), .8)
        x[10, 0] = 0  # Move acceleration one bin later.
        self.assertAlmostEqual(coincidence(x, 50), -.2)
        self.assertAlmostEqual(coincidence(x, 50, 1), .8)

    def test_abstain(self):
        self.assertIsNone(coincidence(motion(51), 49))
        self.assertIsNone(coincidence(motion(51), 51))
        for col, value in [(0, 0), (3, 1), (3, 0), (2, np.nan), (4, np.inf)]:
            x = motion(51)
            x[:, col] = value
            self.assertIsNone(coincidence(x, 50))

    def test_roles_after_degree_and_global_dispute(self):
        links = replay['links']
        a, b = mark(1, 20, 'A'), mark(2, 22, 'B')
        credit = mark(3, 100, 'A', True)
        with redirect_stdout(StringIO()):
            other = [b, credit, mark(4, 22.2, '?')]
            self.assertEqual(links([a], other, 2, .5), [])
            self.assertEqual(links([a], other, 2, .1), [(a, b)])
            self.assertEqual(links([a], [b, mark(5, 100, 'A')], 2, .5), [])
            self.assertEqual(links([a], [b], 2, .5), [])

    def test_run(self):
        start = replay['run_start']
        p = np.full(101, 20.)
        self.assertIsNone(start(p, 100))
        p[0] = 19
        self.assertIsNone(start(p, 99))
        self.assertEqual(start(p, 100), 1)
        p[0] = np.nan
        self.assertIsNone(start(p, 100))

    def test_rotation_includes_missing_and_spacing_uses_last_kept(self):
        pairs = [(mark(i, end, 'A', slow), mark(i+10, end, 'B', slow))
                 for i, end, slow in [(2, 12, True), (1, 12, False),
                                      (3, 16.9, True), (4, 17, False), (5, 22, True)]]
        x = motion(231)
        with redirect_stdout(StringIO()):
            rows = replay['select'](x, x, np.zeros(len(x)), pairs, 0, 'a', 'b')
        self.assertEqual(list(rows), [('a', 1, 'b', 11), ('a', 4, 'b', 14)])
        first, second = rows.values()
        self.assertTrue(first.rotated)
        self.assertFalse(second.rotated)
        np.testing.assert_allclose(first.errors, (0, 0, 0, .02, .02)*2, atol=1e-14)

    def test_dates_have_equal_weight(self):
        def row(tag, error):
            return replay['Row'](tag, True, None, None, (), 0, False, (error,) + (0,)*9)

        rows = [row('078a', .1), row('078c', .3), row('090b', .6)]
        with redirect_stdout(StringIO()):
            scores = replay['summary']('test', rows)
        self.assertAlmostEqual(scores[-2], .4)

    def test_cap_and_weights(self):
        predict = replay['predictions']
        self.assertEqual(predict(.76, .8, True, False)[1], .8)
        np.testing.assert_allclose(predict(.4, 0, False, True), (.1, .1, 0, .12, .12))


if __name__ == '__main__':
    unittest.main()
