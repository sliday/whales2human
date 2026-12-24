"""Synthetic checks for paired_speed_change.py. No recordings required."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

path = runpy.run_path(str(Path(__file__).with_name('paired_speed_change.py')))
Mark = path['swing']['Mark']


def mark(line, start, role='A', gap=.25):
    return Mark(line, start, 99., (gap,)*4, role, 'test')


def pair(line, start, gap=.25):
    return mark(line, start, 'A', gap), mark(line+100, start, 'B', gap)


def select(a, b, pairs, shift, caller, tag, use_b=False):
    frozen = path['freeze'](a, b, pairs, shift, caller, tag, use_b)
    return path['score'](b, tag, False, *frozen)


class TestSpeedChange(unittest.TestCase):
    def setUp(self):
        self.log = StringIO()
        self.enterContext(redirect_stdout(self.log))

    def test_speed(self):
        speed = path['speed']
        for ols, end in [(False, 54), (True, 50)]:
            data = -np.arange(end+1)/10
            self.assertIsNone(speed(data, end-1, ols))
            self.assertIsNone(speed(data, end+1, ols))
            self.assertAlmostEqual(speed(data, end, ols), -1)
            data[20] = np.inf
            self.assertIsNone(speed(data, end, ols))
        data = np.arange(55, dtype=float)
        data[-1] = -100
        self.assertEqual(speed(data, 54), 49/5)

    def test_prediction(self):
        f = (4, 0, 3, 2, 1, 0)
        current, early = path['forecasts'](f, True, False)
        self.assertEqual(current, (-.25, -.5, 0, -.5, .25, 0))
        self.assertEqual(early, (1.875, 1.75, 2, 1.75, 2.25, 2))
        self.assertEqual(path['forecasts'](f, False, True)[0], (-.25, 0, 0, -.5, 0, -.5))
        opposite = path['opposite']
        self.assertTrue(opposite(f, True))
        self.assertTrue(opposite(tuple(-x for x in f), True))
        self.assertFalse(opposite(f, False))
        for b in (1, 2):
            self.assertFalse(opposite(f[:-1]+(b,), True))
        self.assertFalse(opposite(f[:4]+(3, 0), True))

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
        a = np.arange(411, dtype=float)
        pairs = [pair(i, t) for i, t in enumerate([14, 20, 21, 24.5, 29, 34, 36], 1)]
        pairs[-1] = pair(7, 36, .24)  # Last issue lacks follow-up but rotates to first.
        rows = select(a, a, pairs[::-1], 0, 'a', 'b')
        self.assertIn('missing a 7', self.log.getvalue())
        self.assertEqual([r.burst for r in rows.values()], [('b', 102)]*4+[('b', 106)])
        self.assertEqual([r.first for r in rows.values()], [True, False, False, False, True])
        first = next(iter(rows.values()))
        self.assertTrue(first.rotated)
        self.assertEqual(first.prior, (1, 101))

    def test_missing_first_preserves_id(self):
        data = np.arange(400, dtype=float)
        pairs = [pair(1, 14), pair(2, 20), pair(3, 24)]
        frozen = path['freeze'](data, data, pairs, 0, 'a', 'b')
        followup = data.copy()
        followup[240] = np.nan  # Isolate scoring after eligibility is fixed.
        row, = path['score'](followup, 'b', False, *frozen).values()
        self.assertEqual(row.burst, ('b', 102))
        self.assertFalse(row.first)

    def test_exact_threshold(self):
        prior = mark(1, 1)
        self.assertFalse(path['shortened'](prior, mark(2, 2, gap=.249)))
        self.assertTrue(path['shortened'](prior, mark(2, 2, gap=.248999)))

    def test_flags(self):
        a = np.random.default_rng(42).normal(0, .1, 400)
        pairs = [pair(1, 14), (mark(2, 20, gap=.248), mark(102, 20, 'B', .249)), pair(3, 26)]
        for use_b in (False, True):
            rows = select(a, a, pairs, 0, 'a', 'b', use_b)
            first, second = rows.values()
            self.assertEqual(first.shorter, not use_b)
            self.assertEqual(second.rotated, first.shorter)
            self.assertFalse(first.rotated)

    def test_shift_and_earlier_errors(self):
        a, b = np.random.default_rng(8).normal(size=(2, 300))
        for shift in (-5, 0, 5):
            rows = select(a, b, [pair(1, 18, .26), pair(2, 20)],
                                  shift, 'a', 'b')
            row, = rows.values()
            self.assertEqual(row.before, path['speed'](b, 199+shift))
            self.assertEqual(row.outcome, path['speed'](b, 270+shift))
            a1, _, a0, b0, _, current = row.history
            self.assertEqual(a0, path['speed'](a, 160+shift))
            self.assertEqual(b0, path['speed'](b, 170+shift))
            self.assertAlmostEqual(row.errors[7], abs(current-b0-(a0-a1)/4))

    def test_equal_dates_and_verdict(self):
        row = path['Row']('090a', True, 1, None, (1, 2), (0,)*6, 0, False, (1, 0, 1, 1, 1, 1)+(0,)*6, ("090a", 1), True)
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
        boundary = scores.copy()
        boundary[0] = boundary[-2] = .005
        self.assertEqual(verdict(rows, boundary, [boundary]), 'candidate')
        boundary[0] = boundary[-2] = .00499
        self.assertEqual(verdict(rows, boundary, [boundary]), 'inconclusive')
        tied = scores.copy()
        tied[3] = tied[1]
        self.assertEqual(verdict(rows, tied, [scores]), 'inconclusive')
        tied = scores.copy()
        tied[2] = tied[1]
        self.assertEqual(verdict(rows, tied, [scores]), 'retire')
        tied = scores.copy()
        tied[5] = tied[1]
        self.assertEqual(verdict(rows, tied, [scores]), 'inconclusive')
        self.assertEqual(verdict(rows, scores, [None]), 'inconclusive')
        self.assertEqual(verdict(rows, np.zeros(14), []), 'retire')


if __name__ == '__main__':
    unittest.main()
