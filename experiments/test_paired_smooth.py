"""Synthetic checks for paired_smooth.py. No recordings required."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

path = runpy.run_path(str(Path(__file__).with_name('paired_smooth.py')))
Mark = path['swing']['Mark']


def mark(line, start, role='A', gap=.25):
    return Mark(line, start, 99., (gap,)*4, role, 'test')


def pair(line, start, gap=.25):
    return mark(line, start, 'A', gap), mark(line+100, start, 'B', gap)


class TestSmooth(unittest.TestCase):
    def setUp(self):
        self.log = StringIO()
        self.enterContext(redirect_stdout(self.log))

    def test_fraction(self):
        score = path['fraction']
        data = np.full((50, 3), .1)
        self.assertIsNone(score(data, 48))
        self.assertIsNone(score(data, 50))
        self.assertIsNone(score(data, 49))
        data[:, 0] = np.repeat(np.arange(5), 10)
        self.assertEqual(score(data, 49), 0)
        data[:, 1] = np.tile([-1, 1], 25)
        # Between-block variance 2, within-block variance 1.
        for scale in (1, -3):
            self.assertAlmostEqual(score(data*scale, 49), 1/3)
        data[-1, 2] = np.inf
        self.assertIsNone(score(data, 49))

    def test_rotation(self):
        data = np.tile([[1., 0, 0], [0, 1., 0]], (25, 1))
        self.assertEqual(path['fraction'](data, 49), 1)
        self.assertIsNone(path['fraction'](data, 49, True))
        data[::2] *= 2
        self.assertEqual(path['fraction'](data, 49, True), 1)

    def test_prediction(self):
        self.assertEqual(path['predictions'](.25, .75, True, False),
                         (.625, .5, .75, .5, .625, .5))
        self.assertEqual(path['predictions'](1, 1, False, True), (1, 1, 1, .8, .8, .5))

    def test_links(self):
        links = path['links']
        a, b = pair(1, 20)
        credit = mark(9, 40, gap=.125)
        rival = mark(7, 20.25, '?')
        self.assertFalse(links([a], [b], 0, .5))
        self.assertFalse(links([a], [b, credit, rival], 0, .5))
        self.assertEqual(links([a], [b, credit, rival], 0, .1), [(a, b)])
        self.assertFalse(links([a], [b, mark(8, 400)], 0, .1))
        self.assertFalse(links([a], [credit, mark(6, 20.099, 'B', .252)], 0, .1))

    def test_prior(self):
        prior = path['predecessor']
        current = pair(9, 70)
        self.assertEqual(prior([pair(1, 9)], *current), pair(1, 9))
        self.assertIsNone(prior([pair(1, 8.99)], *current))
        overlap = mark(5, 69), mark(105, 69.1, 'B')
        self.assertEqual(prior([pair(2, 69), pair(1, 69), overlap], *current), pair(2, 69))

    def test_depth(self):
        start = path['run_start']
        p = np.full(101, 20.)
        self.assertIsNone(start(p, 100))
        p[0] = 19
        self.assertIsNone(start(p, 99))
        self.assertEqual(start(p, 100), 1)
        p[0] = np.nan
        self.assertIsNone(start(p, 100))

    def test_missing_still_rotates_and_blocks(self):
        a = np.random.default_rng(42).normal(0, .1, (600, 3))
        b = a.copy()
        b[250] = np.nan
        pairs = [pair(1, 16), pair(2, 20), pair(3, 21), pair(4, 40)]
        rows = path['select'](a, b, np.zeros(600), pairs[::-1], 0, 'a', 'b')
        self.assertIn('spacing_loss a 3', self.log.getvalue())
        self.assertIn('missing a 2', self.log.getvalue())
        row, = rows.values()
        self.assertEqual(row.prior, (3, 103))
        self.assertTrue(row.rotated)
        self.assertFalse(row.quick)
        base, cue, pure, always, rotated, half = row.errors[:6]
        self.assertEqual(base, cue)
        self.assertEqual(always, rotated)
        self.assertEqual(half, abs(row.outcome-.5))
        self.assertEqual(pure, abs(row.history[-1]-row.outcome))

    def test_spacing_and_flags(self):
        a = np.random.default_rng(42).normal(0, .1, (400, 3))
        pairs = [pair(1, 14), (mark(2, 19.99), mark(102, 20, 'B')), pair(3, 26)]
        for use_b in (False, True):
            rows = path['select'](a, a, np.zeros(400), pairs, 0, 'a', 'b', use_b)
            first, second = rows.values()
            self.assertEqual(first.quick, not use_b)
            self.assertEqual(second.rotated, first.quick)
            self.assertFalse(first.rotated)

    def test_shift_and_earlier_errors(self):
        a, b = np.random.default_rng(8).normal(size=(2, 300, 3))
        for shift in (-5, 0, 5):
            rows = path['select'](a, b, np.zeros(300), [pair(1, 18), pair(2, 20)],
                                  shift, 'a', 'b')
            row, = rows.values()
            self.assertEqual(row.before, path['fraction'](b, 199+shift))
            self.assertEqual(row.outcome, path['fraction'](b, 270+shift))
            a0, b0, _, current = row.history
            self.assertEqual(a0, path['fraction'](a, 160+shift))
            self.assertEqual(b0, path['fraction'](b, 170+shift))
            self.assertAlmostEqual(row.errors[7], abs(current-(a0+3*b0)/5))

    def test_equal_dates_and_verdict(self):
        row = path['Row']('090a', True, 1, None, (1, 2), (0,)*4, 0, False, (1, 0, 1, 1, 1, 1)+(0,)*6)
        other = row._replace(tag='091a', errors=(0,)*12)
        self.assertEqual(path['summary']('test', [row, row, other])[-2], .5)
        rows = [r._replace(quick=q) for r in (row, other) for q in (True, False)]*5
        scores = path['summary']('test', rows)
        verdict = path['verdict']
        self.assertEqual(verdict(rows[:-1], scores, [scores]), 'insufficient')
        self.assertEqual(verdict(rows, scores, [scores]), 'candidate')
        tied = scores.copy()
        tied[3] = tied[1]
        self.assertEqual(verdict(rows, tied, [scores]), 'retire')
        tied = scores.copy()
        tied[5] = tied[1]
        self.assertEqual(verdict(rows, tied, [scores]), 'inconclusive')
        self.assertEqual(verdict(rows, scores, [None]), 'inconclusive')
        self.assertEqual(verdict(rows, np.zeros(14), []), 'retire')


if __name__ == '__main__':
    unittest.main()
