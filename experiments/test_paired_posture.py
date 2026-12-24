"""Synthetic checks for the frozen paired posture replay."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_posture.py')))
Mark = p['swing']['Mark']


def mark(line, start, role, gaps=(.25,)*4):
    return Mark(line, start, sum(gaps), gaps, role, 'R')


class Posture(unittest.TestCase):
    def setUp(self):
        self.data = np.zeros((400, 3))
        self.output = StringIO()
        self.enterContext(redirect_stdout(self.output))

    def test_graph(self):
        a, b = mark(1, 10, 'A'), mark(2, 9, 'B')
        credit = mark(3, 90, 'A', (.5,)*4)
        other = mark(4, 9.2, '?')
        links = p['links']
        self.assertFalse(links([a], [b], -1, .5))
        self.assertFalse(links([a], [b, credit, other], -1, .5))
        self.assertEqual(links([a], [b, credit, other], -1, .1), [(a, b)])
        self.assertFalse(links([a], [b, mark(5, 90, 'A')], -1, .1))
        self.assertFalse(links([a], [credit, mark(6, 9.099, 'B', (.252,)*4)], -1, .1))

    def test_blocks(self):
        d = self.data
        block = p['block']
        self.assertIsNone(block(d, 8))
        level = block(d, 9)
        d[:5, 2] = np.pi
        self.assertIsNone(block(d, 9))
        d[:10, 1] = np.pi/2
        self.assertAlmostEqual(p['angle'](level, block(d, 9)), 90)
        self.assertIsNone(p['history'](d, 108))
        self.assertIsNotNone(p['history'](d, 109))
        d[20, 0] = np.nan
        self.assertIsNone(p['history'](d, 109))

    def test_precall_and_fixed_target(self):
        a, b = self.data, self.data.copy()
        b[100:, 1] = np.pi/2
        u, v = mark(1, 10, 'A'), mark(2, 10, 'B')
        self.assertEqual(p['diagnostic'](a, b, u, v, 0), 0)
        a[111:] = np.nan
        row = p['select'](a, b, [(u, v)], 0, '090b')[1, 2]
        self.assertAlmostEqual(row.errors[0], 18)
        self.assertAlmostEqual(row.errors[2], 0)
        self.assertEqual(row.gain, 0)

    def test_spacing_rotation_and_missing(self):
        a, b = self.data, self.data.copy()
        b[:, 1] = np.pi/2
        # A gap in follow-up would also spoil the next history. Use a
        # cancelling final block instead, between the next history blocks.
        b[161:166, 1] = -np.pi/2
        slow = (.125, .375, .25, .25)
        pairs = [(mark(1, 10, 'A'), mark(5, 10, 'B')),
                 (mark(2, 10, 'A', slow), mark(4, 10, 'B')),
                 (mark(3, 14.9, 'A'), mark(6, 14.9, 'B')),
                 (mark(7, 17, 'A'), mark(8, 17, 'B')),
                 (mark(9, 22, 'A'), mark(10, 22, 'B'))]
        rows = p['select'](a, b, pairs, 0, '090b')
        self.assertEqual(list(rows), [(7, 8), (9, 10)])
        self.assertAlmostEqual(rows[7, 8].errors[4], 18)
        self.assertAlmostEqual(rows[9, 10].errors[4], 0)
        b[161:166, 1] = np.pi/2
        b[136, 0] = np.nan
        self.assertFalse(p['select'](a, b, pairs[:3], 0, '090b'))

    def test_runs(self):
        depth = np.full(120, 20.)
        start = p['run_start']
        self.assertIsNone(start(depth, 110))
        depth[10] = 19
        self.assertIsNone(start(depth, 109))
        self.assertEqual(start(depth, 110), 11)
        depth[10] = np.nan
        self.assertIsNone(start(depth, 110))

    def test_controls_and_date_weights(self):
        self.assertEqual(p['errors'](50, 55, 39, 20, 15, True, False),
                         (11, 1, 16, 1, 11, 5, 1))
        row = p['Row']
        rows = [row('090b', True, 10, None, (11, 1, 16, 1, 11, 5, 1))]*3
        rows.append(row('091a', False, None, 25, (2, 2, 1, 4, 4, 3, 3)))
        scores, omissions = p['report'](rows)
        self.assertEqual(scores[7], 5)
        self.assertEqual(omissions[-1][7], 0)
        self.assertIn('tail 2 4', self.output.getvalue())


if __name__ == '__main__':
    unittest.main()
