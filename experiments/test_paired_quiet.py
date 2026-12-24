"""Synthetic checks for paired_quiet.py. No recordings required."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

path = runpy.run_path(str(Path(__file__).with_name('paired_quiet.py')))
Mark = path['swing']['Mark']


def mark(line, start, role='A', gap=.25):
    return Mark(line, start, 99., (gap,)*4, role, 'test')


def pair(line, start, gap=.25):
    return mark(line, start, 'A', gap), mark(line+100, start, 'B', gap)


def select(a, b, depth, pairs, shift, caller, tag, use_b=False):
    frozen = path['freeze'](a, b, depth, pairs, shift, caller, tag, use_b)
    return path['score'](b, tag, False, *frozen)


def uneven(line, start):
    return tuple(Mark(m.line, start, 99., (.2, .4, .4, .4), m.role, m.rec)
                 for m in pair(line, start))


class TestQuiet(unittest.TestCase):
    def setUp(self):
        self.log = StringIO()
        self.enterContext(redirect_stdout(self.log))

    def test_quiet(self):
        q = path['quiet']
        data = np.zeros((50, 3))
        data[:, 0] = 1
        data[-1] = (0, 1, 0)
        self.assertEqual(q(data, 49), 0)
        self.assertAlmostEqual(q(data, 49, True), np.sqrt(2)/49)
        data[-1, 1] = 3
        self.assertAlmostEqual(q(data, 49), 2/49)
        for end in (48, 50):
            self.assertIsNone(q(data, end))
        data[0, 0] = np.inf
        self.assertIsNone(q(data, 49))

    def test_prediction(self):
        predict = path['predictions']
        self.assertEqual(predict(.25, .75, True, False), (.625, .5, .75, .5, .625, .625))
        self.assertEqual(predict(.25, .75, False, True), (.625, .625, .75, .5, .5, .5))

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
        pairs = [uneven(1, 14), pair(2, 20), pair(3, 21), pair(4, 24.5),
                 pair(5, 29), pair(6, 34)]
        rows = select(a, b, np.zeros(600), pairs[::-1], 0, 'a', 'b')
        self.assertEqual([r.burst for r in rows.values()], [('b', 102)]*4+[('b', 106)])
        self.assertEqual([r.first for r in rows.values()], [True]+[False]*3+[True])
        b[221] = np.nan
        pairs = pairs[:2]+[pair(3, 21, 1.375)]
        rows = select(a, b, np.zeros(600), pairs, 0, 'a', 'b')
        self.assertIn('missing a 2', self.log.getvalue())
        third, = rows.values()
        self.assertTrue(third.rotated)
        self.assertTrue(third.first)
        self.assertEqual(third.burst, ('b', 103))
        self.assertEqual(third.prior, (2, 102))

    def test_exact_ratio(self):
        prior = uneven(1, 1)[0]
        regular = path['regularizes']
        scaled = prior.__class__(2, 2, 99., (.1, .2, .2, .2), 'A', 'test')
        self.assertFalse(regular(prior, scaled))
        self.assertTrue(regular(prior, mark(2, 2)))
        self.assertFalse(regular(mark(2, 2), prior))

    def test_flags(self):
        a = np.random.default_rng(42).normal(0, .1, (400, 3))
        pairs = [(uneven(1, 14)[0], pair(1, 14)[1]), pair(2, 20), pair(3, 26)]
        for use_b in (False, True):
            rows = select(a, a, np.zeros(400), pairs, 0, 'a', 'b', use_b)
            first, second = rows.values()
            self.assertEqual(first.regular, not use_b)
            self.assertEqual(second.rotated, first.regular)
            self.assertFalse(first.rotated)

    def test_shift_and_earlier_errors(self):
        a, b = np.random.default_rng(8).normal(size=(2, 300, 3))
        for shift in (-5, 0, 5):
            pairs = [uneven(1, 18), (mark(2, 20.01), mark(102, 20, 'B'))]
            rows = select(a, b, np.zeros(300), pairs, shift, 'a', 'b')
            row, = rows.values()
            q = path['quiet']
            self.assertEqual(row.outcome, q(b, 270+shift))
            a0, b0, pre_a, pre_b, current_a, current_b = row.history
            self.assertEqual(a0, q(a, 150+shift))
            self.assertEqual(b0, q(b, 149+shift))
            self.assertEqual(pre_a, q(a, 200+shift))
            self.assertEqual(pre_b, q(b, 199+shift))
            self.assertEqual(current_a, q(a, 210+shift))
            self.assertEqual(current_b, q(b, 220+shift))
            self.assertAlmostEqual(row.errors[7], abs(pre_b-(a0+3*b0)/5))

    def test_equal_dates_and_verdict(self):
        row = path['Row']('090a', True, 1, (1, 2), (0,)*6, 0, False, (1, 0, 1, 1, 1, 1)+(0,)*6, ("090a", 1), True)
        other = row._replace(tag='091a', burst=('091a', 2), errors=(0,)*12)
        self.assertEqual(path['summary']('test', [row, row, other])[-2], .5)
        rows = [r._replace(regular=q) for r in (row, other) for q in (True, False)]*5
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
        self.assertIsNone(phase([r._replace(phase=-1) if r.tag == '091a' and r.regular
                                 else r for r in cells]))
        verdict = path['verdict']
        self.assertEqual(verdict(rows[:-1], scores, [scores]), 'insufficient')
        self.assertEqual(verdict(rows, scores, [scores]), 'candidate')
        boundary = scores.copy()
        boundary[1] = .475
        boundary[-2] = .025
        self.assertEqual(verdict(rows, boundary, [scores]), 'candidate')
        boundary[-2] = np.nextafter(.025, 0)
        self.assertEqual(verdict(rows, boundary, [scores]), 'inconclusive')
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
