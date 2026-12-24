"""Synthetic checks for paired_horizon.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_horizon.py')))
window = p['window']


def ramp(n):
    return np.arange(n, dtype=float)


class Horizon(unittest.TestCase):
    def test_windows(self):
        x = np.repeat([0., 4., 0., 10., 16.], 10)
        self.assertEqual(window(x, 49), 16)
        x[49] += 20
        self.assertEqual(window(x, 49), 16)
        self.assertEqual(window(x, 49, means=True), 18)
        self.assertEqual(window(x[::-1], 49), -16)
        x[10] = np.inf
        self.assertEqual(window(x, 49), None)

    def test_history_order(self):
        x = np.zeros((5, 50))
        x[:, -10:] = ramp(5)[:, None]
        self.assertEqual(p['history'](x.ravel(), -x.ravel(), 249, 249),
                         (4, 3, 2, 1, 0, -4, -3, -2, -1, 0))

    def test_phase_support(self):
        rows = [p['q']['Row'](tag, flag, 10, (), (), 0, False, (1, 0)*7,
                              (tag, flag), True, 1)
                for tag in ('078a', '090b') for flag in (True, False)]
        with redirect_stdout(StringIO()):
            self.assertIsNone(p['q']['phase_check'](rows[:-1]+[rows[-1]._replace(phase=-1)]))
            self.assertEqual(p['q']['phase_check'](rows)[-2], 1)

    def test_runs(self):
        x = np.r_[19., np.full(100, 20.)]
        self.assertIsNone(p['q']['run_start'](x, 99))
        self.assertEqual(p['q']['run_start'](x, 100), 1)
        x[0] = np.nan
        self.assertIsNone(p['q']['run_start'](x, 100))

    def test_missing_and_rotation(self):
        x = ramp(300)
        self.assertEqual(window(x, 48), None)
        self.assertEqual(window(x, 300), None)
        self.assertIn(None, p['history'](x, x, 148, 99))
        cases = [p['Issue'](('a', i, 'b', i), (), t, 99, 99, f, f, f, (0.,)*10)
                 for i, (t, f) in enumerate([(100, False), (199, False), (299, True)])]
        issues = list(p['group'](cases))
        self.assertEqual([c.first for c in issues], [True, False, True])
        with redirect_stdout(StringIO()):
            rows = p['score'](issues, {'b': x})
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[cases[0].key].rotated)
        self.assertEqual(issues[0].pred[:6], (0., 0., 0., .1, .1, .1))

    def test_errors(self):
        h = (5., 2., 1., 3., 4., 2., 5., 3., 1., 2.)
        c = p['Issue'](('a', 1, 'b', 2), (), 300, 249, 249, True, True, True, h)
        x = ramp(401)
        x[-10:] += 3
        x[300] = np.nan  # Missing context alone cannot veto a forecast.
        with redirect_stdout(StringIO()):
            row = p['score'](p['group']([c]), {'b': x})[c.key]
        for tick in (301, 351):
            broken = x.copy()
            broken[tick] = np.nan
            with redirect_stdout(StringIO()):
                self.assertFalse(p['score'](p['group']([c]), {'b': broken}))
        self.assertEqual(row.outcome, 3)
        np.testing.assert_allclose(row.errors, [3, 2.9, 4, 2.9, 2.9, 3,
                                                1.5, 1.6, 1, 1.6, 1.6, 1.5, 3, 1])
        np.testing.assert_allclose(p['forecasts'](h, True, False, .05),
            [0, .05, -1, .05, 0, 0, .5, .55, 0, .55, .5, .5, 0, 0])
        for start, expected in [('30', False), ('30.001', True), ('40', True), ('40.01', False)]:
            mark = p['q']['swing']['Mark'](3, p['D'](start), None, (), '?', '')
            with redirect_stdout(StringIO()):
                groups = p['later_calls']({c.key: row}, {c.key: c}, {'b': [mark]})
            self.assertEqual(groups[expected], [row])

    def test_cutoff(self):
        Mark = p['q']['swing']['Mark']
        def pair(i, t, gap):
            D = p['D']
            gaps = tuple(map(D, (.2, gap, .2, .2)))
            return tuple(Mark(i+j, D(t), 1, gaps, role, '')
                         for j, role in enumerate('AB'))
        x = ramp(300)
        c, = p['freeze'](x, x, [pair(1, 2, .1), pair(3, 26, .2)], 'a', 'b')
        self.assertEqual((c.ja, c.jb, c.t), (251, 251, 278))
        self.assertTrue(c.flag)

    def test_change_and_tolerance(self):
        D = p['D']
        def mark(*gaps):
            return p['q']['swing']['Mark'](1, D(0), None, tuple(map(D, gaps)), 'A', '')
        old = mark(.1, .2, .3, .4)
        self.assertFalse(p['changed'](old, mark(.2, .4, .6, .8)))
        self.assertTrue(p['changed'](old, mark(.12, .18, .3, .4)))
        self.assertFalse(p['changed'](old, mark(.11999, .18001, .3, .4)))
        self.assertTrue(p['same'](old, mark('.102000000001', .2, .3, .4)))
        self.assertFalse(p['same'](old, mark('.1020000000011', .2, .3, .4)))

    def test_decision(self):
        Row = p['q']['Row']
        rows = [Row(tag, i < 5, 1, (), (), .5, False, (), (tag, i), True)
                for tag in ('078a', '090b') for i in range(10)]

        def decide(gain=.05, always=2, v=2, zero=2, prior=0, sample=rows, check=.05):
            scores = [1., 1.-gain, v, always, 2., 2.]+[0]*6+[zero, .2, gain, prior]
            with redirect_stdout(StringIO()):
                return p['verdict'](sample, scores, [(check, 0)])
        self.assertEqual(decide(sample=rows[:-1]), 'insufficient')
        one = [r._replace(start=None) if r.tag == '090b' else r for r in rows]
        self.assertEqual(decide(sample=one), 'insufficient')
        self.assertEqual(decide(
            sample=[rows[0]._replace(regular=False)]+rows[1:]), 'insufficient')
        self.assertEqual(decide(0), 'retire')
        self.assertEqual(decide(always=.95), 'retire')
        self.assertEqual(decide(.04999), 'inconclusive')
        self.assertEqual(decide(prior=.05), 'inconclusive')
        self.assertEqual(decide(v=.95), 'inconclusive')
        self.assertEqual(decide(zero=.95), 'inconclusive')
        self.assertEqual(decide(check=0), 'inconclusive')
        self.assertEqual(decide(), 'candidate')


if __name__ == '__main__':
    unittest.main()
