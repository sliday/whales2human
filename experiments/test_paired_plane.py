"""Synthetic checks for paired_plane.py. No recordings required."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

path = runpy.run_path(str(Path(__file__).with_name('paired_plane.py')))
Mark = path['swing']['Mark']


def mark(line, start, role='A', gap=.25):
    return Mark(line, start, 99., (gap,)*4, role, 'test')


def pair(line, start, gap=.25):
    return mark(line, start, 'A', gap), mark(line+100, start, 'B', gap)


class TestPlane(unittest.TestCase):
    def setUp(self):
        self.log = StringIO()
        self.enterContext(redirect_stdout(self.log))

    def test_geometry(self):
        score = path['tilt_share']
        data = np.zeros((60, 2))
        self.assertIsNone(score(data, 58))
        self.assertIsNone(score(data, 60))
        self.assertEqual(score(data, 59), .5)
        data[:, 0] = np.repeat(np.radians([160, 170, 180, -170, -160, -150]), 10)
        self.assertAlmostEqual(score(data, 59), 2.5/55)
        data[:, 0] = 0
        data[:, 1] = np.repeat(np.radians([0, 10, 20, 10, 0, 10]), 10)
        self.assertAlmostEqual(score(data, 59), 52.5/55)
        data[:5, 0] = np.pi
        self.assertIsNone(score(data, 59))
        data[:5, 0] = 0
        data[-1, 1] = np.inf
        self.assertIsNone(score(data, 59))

    def test_mixed_turn(self):
        # A quarter turn in heading from horizontal ends 30 degrees up.
        data = np.zeros((60, 2))
        data[-10:] = np.radians([90, 30])
        self.assertAlmostEqual(path['tilt_share'](data, 59), 32.5/95)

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
        a = np.zeros((600, 2))
        b = a.copy()
        b[250] = np.nan
        pairs = [pair(1, 1, .375), pair(2, 20), pair(3, 21), pair(4, 40)]
        rows = path['select'](a, b, np.zeros(600), pairs[::-1], 0, 'a', 'b')
        self.assertIn('spacing_loss a 3', self.log.getvalue())
        self.assertIn('missing a 2', self.log.getvalue())
        row, = rows.values()
        self.assertEqual(row.prior, (3, 103))
        self.assertTrue(row.rotated)
        self.assertFalse(row.shorter)
        self.assertEqual(row.errors, (0, 0, 0, .6-.5, .6-.5, 0)*2)

    def test_spacing_and_flags(self):
        a = np.zeros((400, 2))
        pairs = [pair(1, 1), (mark(2, 20, gap=.249), mark(102, 20, 'B')), pair(3, 25)]
        for use_b in (False, True):
            rows = path['select'](a, a, np.zeros(400), pairs, 0, 'a', 'b', use_b)
            first, second = rows.values()
            self.assertEqual(first.shorter, not use_b)
            self.assertEqual(second.rotated, first.shorter)
            self.assertFalse(first.rotated)

    def test_equal_dates_and_verdict(self):
        row = path['Row']('090a', True, 1, None, (1, 2), (0,)*4, 0, False, (1, 0, 1, 1, 1, 1)+(0,)*6)
        other = row._replace(tag='091a', errors=(0,)*12)
        self.assertEqual(path['summary']('test', [row, row, other])[-2], .5)
        rows = [r._replace(shorter=q) for r in (row, other) for q in (True, False)]*5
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
