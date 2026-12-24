"""Synthetic checks for paired_context.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
window = p['window']


def ramp(n):
    return np.arange(n, dtype=float)


class Context(unittest.TestCase):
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
                         (4, 3, 2, -4, -3, -2))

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
        cases = [p['Issue'](('a', i, 'b', i), (), t, 99, 99, None, f, (0.,)*6)
                 for i, (t, f) in enumerate([(200, False), (249, False), (299, True)])]
        issues = list(p['group'](cases))
        self.assertEqual([c.first for c in issues], [True, False, True])
        with redirect_stdout(StringIO()):
            rows = p['score'](issues, {'b': x})
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[cases[0].key].rotated)
        self.assertEqual(issues[0].pred[:6], (0.,)*6)

    def test_errors(self):
        h = (10., 3., -8., 2., 1., 0.)
        c = p['Issue'](('a', 1, 'b', 2), (3, 4), 300, 249, 249, p['D'](22), True, h)
        x = np.zeros(351)
        x[-10:] = 5
        x[300] = np.nan
        with redirect_stdout(StringIO()):
            row = p['score'](p['group']([c]), {'b': x})[c.key]
            x[301] = np.nan
            self.assertFalse(p['score'](p['group']([c]), {'b': x}))
        self.assertEqual(row.outcome, 5)
        self.assertEqual(row.errors, (2, 1, 3, 1, 1, 2, 2, 3, 1, 3, 3, 2, 5, 1))
        self.assertEqual(p['forecasts'](h, False, True),
                         (3, 3, 2, 4, 4, 4, -1, -1, 0, -2, -2, -2, 0, 0))
        Mark = p['q']['swing']['Mark']
        current = Mark(2, p['D'](26), None, (), 'B', '')
        for start, expected, between in [('22', False, False), ('23', False, True),
                ('26', False, False), ('30', False, False), ('30.001', True, False),
                ('35', True, False), ('35.01', False, False)]:
            mark = Mark(3, p['D'](start), None, (), '?', '')
            with redirect_stdout(StringIO()) as out:
                groups = p['later_calls']({c.key: row}, {c.key: c}, {'b': [current, mark]})
            self.assertEqual(groups[expected], [row])
            self.assertIn(f'intervening {between}', out.getvalue())

    def test_cutoff(self):
        D = p['D']
        Mark = p['q']['swing']['Mark']

        def pair(i, a, b):
            return tuple(Mark(i+j, D(t), None, (D('.2'),)*4, role, '')
                         for j, (t, role) in enumerate(zip((a, b), 'AB')))

        x = ramp(300)
        now = pair(3, 26, 26)
        old = pair(1, 21, 21)
        with redirect_stdout(StringIO()):
            control, c = p['freeze'](x, x, [now, old], 'a', 'b')
            x[60] = np.nan
            kept, = p['freeze'](x, x, [now, old], 'a', 'b')
        self.assertFalse(control.flag)
        self.assertEqual((c.ja, c.jb, c.t), (251, 251, 278))
        self.assertTrue(c.flag and kept.flag)
        find = p['predecessor']
        for clock, other in [('A', pair(5, 21, 20.99)), ('B', pair(7, 20.99, 21))]:
            self.assertIsNone(find([other], *now))
            self.assertEqual(find([other], *now, clock), other)
        tie = pair(9, 25.2, 25)
        self.assertEqual(find([old, tie, pair(5, 25.2, 25.2), pair(7, 25.21, 25)], *now), tie)

    def test_tolerance(self):
        D = p['D']
        def mark(*gaps):
            return p['q']['swing']['Mark'](1, D(0), None, tuple(map(D, gaps)), 'A', '')
        old = mark(.1, .2, .3, .4)
        self.assertTrue(p['same'](old, mark('.102000000001', .2, .3, .4)))
        self.assertFalse(p['same'](old, mark('.1020000000011', .2, .3, .4)))

    def test_decision(self):
        Row = p['q']['Row']
        rows = [Row(tag, i < 5, 1, (), (), .5, False, (), (tag, i), True)
                for tag in ('078a', '090b') for i in range(10)]

        def decide(gain=.05, always=2, b=2, zero=2, prior=0, sample=rows, check=.05):
            scores = [1., 1.-gain, b, always, 2., 2.]+[0]*6+[zero, .2, gain, prior]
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
        self.assertEqual(decide(b=.95), 'inconclusive')
        self.assertEqual(decide(zero=.95), 'inconclusive')
        self.assertEqual(decide(check=0), 'inconclusive')
        self.assertEqual(decide(), 'candidate')


if __name__ == '__main__':
    unittest.main()
