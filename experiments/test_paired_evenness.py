"""Synthetic checks for paired_evenness.py. Run directly with python3 -I."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

replay = runpy.run_path(str(Path(__file__).with_name('paired_evenness.py')))
Mark = replay['swing']['Mark']


def mark(line, role, start, gaps=(.25,)*4):
    return Mark(line, start, 0, gaps, role, 'test')


class EvennessTests(unittest.TestCase):
    def setUp(self):
        self.log = StringIO()
        output = redirect_stdout(self.log)
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def test_lengths(self):
        score = replay['evenness']
        data = np.zeros((51, 3))
        self.assertIsNone(score(data, 50))
        data[1:] = [3, 4, 0]
        self.assertEqual(score(data, 50), 1)
        data[11:, 2] = 10
        self.assertAlmostEqual(score(data*7, 50), 9/5)
        self.assertIsNone(score(data, 49))
        self.assertIsNone(score(data, 51))
        data[0, 0] = np.nan
        self.assertIsNone(score(data, 50))

    def test_linkage(self):
        links = replay['links']
        x, y = mark(1, 'A', 10), mark(2, 'B', 8)
        credit = mark(3, 'A', 50, (.5,)*4)
        self.assertEqual(links([x], [y], -2, .5), [])
        other = mark(4, '?', 8.5)
        ys = [y, credit, other]
        self.assertEqual(links([x], ys, -2, .5), [])
        self.assertEqual(links([x], ys, -2, .1), [(x, y)])
        self.assertEqual(links([x], [y, mark(5, 'A', 60)], -2, .5), [])
        late = mark(6, 'B', 8.099, (.252,)*4)
        self.assertEqual(links([x], [late, credit], -2, .1), [])
        self.assertEqual(links([x], [late, credit], -2, .5), [(x, late)])

    def test_depth(self):
        start = replay['run_start']
        p = np.full(120, 20.)
        self.assertIsNone(start(p, 110))
        p[0] = 19
        self.assertIsNone(start(p, 99))
        self.assertEqual(start(p, 100), 1)
        p[5] = np.nan
        self.assertIsNone(start(p, 110))

    def test_freeze_spacing_rotation(self):
        # The slow call at tick 150 wins the line tie and blocks tick 199.
        # Its missing outcome must not remove its flag from the rotation.
        pairs = [(mark(i, 'A', t, gaps), mark(i+10, 'B', t, gaps))
                 for i, t, gaps in [(1, 13, (.125, .375, .25, .25)),
                                    (2, 13, (.25,)*4), (3, 17.9, (.25,)*4),
                                    (4, 29, (.25,)*4), (5, 34, (.25,)*4)]]
        data = np.arange(411.)[:, None] * np.array([1, 0, 0])
        b = data.copy()
        b[200, 0] = np.nan
        rows = replay['select'](data, b, np.full(411, np.nan),
                                pairs[::-1], 0, '001a', '001b')
        self.assertIn('missing 001a 1', self.log.getvalue())
        self.assertIn('spacing_loss 001a 2', self.log.getvalue())
        self.assertIn('spacing_loss 001a 3', self.log.getvalue())
        self.assertEqual([k[1] for k in rows], [4, 5])
        first, second = rows.values()
        self.assertTrue(first.rotated)
        self.assertFalse(second.rotated)
        self.assertEqual(first.history, (5,)*4)
        self.assertIsNone(first.start)

    def test_date_weights_and_decision(self):
        def row(day, gain, slow):
            errors = (gain, 0, 1, 1, 1, 0, 0, 0, 0, 0)
            return replay['Row'](day, slow, 1, None, (), 5, False, errors)

        rows = [row('001a', .12, i%2) for i in range(10)]
        rows += [row('002a', 0, i%2) for i in range(20)]
        scores = replay['summary']('test', rows)
        self.assertAlmostEqual(scores[-2], .06)
        verdict = replay['verdict']
        self.assertEqual(verdict(rows, scores, [scores]), 'candidate')
        self.assertEqual(verdict(rows, scores, [None]), 'inconclusive')
        self.assertEqual(verdict(rows[:10], scores, []), 'insufficient')
        scores[3] = 0
        self.assertEqual(verdict(rows, scores, []), 'retire')

    def test_forecast(self):
        predict = replay['predictions']
        self.assertEqual(predict(1, 3, True, False), (2.5, 3.125, 3, 3.125, 2.5))
        self.assertEqual(predict(1, 3, False, True), (2.5, 2.5, 3, 3.125, 3.125))


if __name__ == '__main__':
    unittest.main()
