"""Synthetic boundaries for T-2017. No source data needed."""
import contextlib
import io
from pathlib import Path
import runpy
import unittest

import numpy as np

model = runpy.run_path(str(Path(__file__).with_name('paired_bearing.py')))


def mark(line, role, start, quick=True):
    gaps = (.3, .2, .2, .1) if quick else (.2,)*4
    return model['swing']['Mark'](line, start, .8, gaps, role, 'test')


class Bearing(unittest.TestCase):
    def setUp(self):
        self.data = np.zeros((400, 3))

    def test_heading(self):
        self.data[41:51, 2] = np.radians([179, -179]*5)
        self.assertAlmostEqual(abs(model['headings'](self.data, 100, 1)[0]), 180)
        self.data[70, 0] = np.nan
        self.assertIsNone(model['headings'](self.data, 100, 1))
        self.data[70, 0] = 0
        self.data[100, 1] = np.pi/2
        self.assertIsNone(model['headings'](self.data, 100, 1))
        self.data[100, 1] = 0
        self.data[91:101, 2] = [0, np.pi]*5
        self.assertIsNone(model['headings'](self.data, 100, 1))

    def test_links(self):
        xs = [mark(1, 'A', 1)]
        ys = [mark(2, 'B', 1), mark(3, '?', 1.4), mark(4, 'A', 20, False)]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(model['links'](xs, ys, 0, .5))
            self.assertEqual(model['links'](xs, ys, 0, .1), [(xs[0], ys[0])])
            self.assertFalse(model['links'](xs, ys+[mark(5, 'A', 40)], 0, .1))

    def test_run(self):
        p = np.r_[0, np.full(100, 20.)]
        self.assertEqual(model['excursion'](p, 100), 1)
        self.assertIsNone(model['excursion'](p, 99))
        p[0] = np.nan
        self.assertIsNone(model['excursion'](p, 100))

    def test_freeze(self):
        pairs = [(mark(i, 'A', t, q), mark(i+1, 'B', t, q))
                 for i, t, q in [(1, 15, False), (3, 16, True), (5, 20, True)]]
        self.data[210, 1] = np.pi/2  # Invalid first outcome and second kept history.
        # Move the next eligible issue well beyond the invalid block.
        pairs.append((mark(7, 'A', 32), mark(8, 'B', 32)))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rows = model['select'](np.zeros_like(self.data), self.data, pairs, 0, 'test')
        self.assertIn('missing test 1 2 0', out.getvalue())
        self.assertIn('case test 7 8 338 1 0', out.getvalue())
        self.assertEqual(list(rows), [('test', 7, 8)])

    def test_errors(self):
        self.assertEqual(model['errors'](40, 10, 25, False, True), [10, 10, 25, 15, 0, 0])
        self.assertEqual(model['wrap'](180), -180)


if __name__ == '__main__':
    unittest.main()
