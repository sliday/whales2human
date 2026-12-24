"""Synthetic checks for paired_reversal.py. No recordings required."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

path = runpy.run_path(str(Path(__file__).with_name('paired_reversal.py')))
Mark = path['swing']['Mark']


def mark(line, start, role='A', gap=.25):
    return Mark(line, start, 99., (gap,)*4, role, 'test')


def pair(line, start, gap=.25):
    return mark(line, start, 'A', gap), mark(line+100, start, 'B', gap)


def select(a, b, depth, pairs, shift, caller, tag, use_b=False):
    frozen = path['freeze'](a, b, depth, pairs, shift, caller, tag, use_b)
    return path['score'](b, tag, False, *frozen)


class TestReversal(unittest.TestCase):
    def setUp(self):
        self.log = StringIO()
        self.enterContext(redirect_stdout(self.log))

    def test_alternation(self):
        score = path['alternation']
        data = np.full((50, 3), .1)
        self.assertIsNone(score(data, 49))
        for half in (False, True):
            data[:, 0] = np.arange(50)
            self.assertEqual(score(data, 49, half), 0)
            data[:, 0] = np.arange(50)//(5 if half else 10) % 2
            self.assertEqual(score(data, 49, half), 1)
        for end in (48, 50):
            self.assertIsNone(score(data, end))
        data[0, 0] = np.inf
        self.assertIsNone(score(data, 49))

    def test_relative_energy(self):
        # Orthogonal steps of length 1 and 2, then two equal steps of length 2.
        means = [[0, 0, 0], [1, 0, 0], [1, 2, 0], [1, 4, 0], [1, 6, 0]]
        self.assertAlmostEqual(path['alternation'](np.repeat(means, 10, axis=0), 49), 5/42)

    def test_prediction(self):
        self.assertEqual(path['predictions'](.25, .75, True, False),
                         (.625, .7, .75, .7, .625, .5))
        self.assertEqual(path['predictions'](1, 1, False, True), (1, 1, 1, 1, 1, .5))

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

    def test_missing_and_chaining(self):
        a = np.random.default_rng(42).normal(size=(600, 3))
        b = a.copy()
        b[221:271] = 0  # first eligible outcome has zero energy
        pairs = [pair(i, t) for i, t in enumerate([14, 20, 21, 24.5, 29, 34], 1)]
        pairs[0] = pair(1, 14, .26)  # Only the missing outcome has a shorter label.
        rows = select(a, b, np.zeros(600), pairs[::-1], 0, 'a', 'b')
        self.assertIn('missing a 2', self.log.getvalue())
        self.assertEqual([r.burst for r in rows.values()], [('b', 102)]*3+[('b', 106)])
        self.assertEqual([r.first for r in rows.values()], [False]*3+[True])
        third = next(iter(rows.values()))
        self.assertTrue(third.rotated)
        self.assertEqual(third.prior, (2, 102))

    def test_exact_threshold(self):
        prior = mark(1, 1)
        self.assertFalse(path['shortened'](prior, mark(2, 2, gap=.249)))
        self.assertTrue(path['shortened'](prior, mark(2, 2, gap=.248999)))

    def test_flags(self):
        a = np.random.default_rng(42).normal(0, .1, (400, 3))
        pairs = [pair(1, 14), (mark(2, 20, gap=.248), mark(102, 20, 'B', .249)), pair(3, 26)]
        for use_b in (False, True):
            rows = select(a, a, np.zeros(400), pairs, 0, 'a', 'b', use_b)
            first, second = rows.values()
            self.assertEqual(first.shorter, not use_b)
            self.assertEqual(second.rotated, first.shorter)
            self.assertFalse(first.rotated)

    def test_shift_and_earlier_errors(self):
        a, b = np.random.default_rng(8).normal(size=(2, 300, 3))
        for shift in (-5, 0, 5):
            rows = select(a, b, np.zeros(300), [pair(1, 18, .26), pair(2, 20)],
                                  shift, 'a', 'b')
            row, = rows.values()
            self.assertEqual(row.before, path['alternation'](b, 199+shift))
            self.assertEqual(row.outcome, path['alternation'](b, 270+shift))
            a0, b0, _, current = row.history
            self.assertEqual(a0, path['alternation'](a, 160+shift))
            self.assertEqual(b0, path['alternation'](b, 170+shift))
            self.assertAlmostEqual(row.errors[7], abs(current-.2-(a0+3*b0)/5))

    def test_equal_dates_and_verdict(self):
        row = path['Row']('090a', True, 1, None, (1, 2), (0,)*4, 0, False, (1, 0, 1, 1, 1, 1)+(0,)*6, ("090a", 1), True)
        other = row._replace(tag='091a', burst=('091a', 2), errors=(0,)*12)
        self.assertEqual(path['summary']('test', [row, row, other])[-2], .5)
        rows = [r._replace(shorter=q) for r in (row, other) for q in (True, False)]*5
        zero = other._replace(tag='090b', burst=('090b', 1))
        sample = [row, row, zero, other]
        self.assertEqual(path['summary']('test', sample)[-2], .25)
        self.assertAlmostEqual(path['summary']('test', sample, True)[-2], 1/3)
        self.assertEqual(path['verdict'](rows, None, []), 'insufficient')
        rows = [r._replace(burst=(r.tag, i)) for i, r in enumerate(rows)]
        scores = path['summary']('test', rows)
        phase = path['phase_check']
        cells = [r._replace(phase=1) for r in rows]
        self.assertEqual(phase(cells)[-2], .5)  # one winning date and one tie
        self.assertIsNone(phase([r._replace(phase=-1) if r.tag == '091a' and r.shorter
                                 else r for r in cells]))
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
