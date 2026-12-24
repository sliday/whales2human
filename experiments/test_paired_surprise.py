"""Synthetic checks for paired_surprise.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_surprise.py')))
window = p['window']


def ramp(n):
    return np.arange(n, dtype=float)


class Surprise(unittest.TestCase):
    def test_windows(self):
        x = np.repeat([0., 4., 0., 10., 16.], 10)
        self.assertEqual(window(x, 49), 16)
        x[49] += 20
        self.assertEqual(window(x, 49), 16)
        self.assertEqual(window(x, 49, means=True), 18)
        self.assertEqual(window(x[::-1], 49), -16)
        x[10] = np.inf
        self.assertEqual(window(x, 49), None)

    def test_runs(self):
        x = np.r_[19., np.full(100, 20.)]
        self.assertIsNone(p['q']['run_start'](x, 99))
        self.assertEqual(p['q']['run_start'](x, 100), 1)
        x[0] = np.nan
        self.assertIsNone(p['q']['run_start'](x, 100))

    def test_missing_and_rotation(self):
        x = ramp(200)
        self.assertEqual(window(x, 48), None)
        self.assertEqual(window(x, 200), None)
        self.assertIn(None, p['history'](x, x, 148, 99))
        cases = [p['Issue'](('a', i, 'b', i), (), t, 99, 99, f, f, f, (2., 0., 1., 0., .5, .5))
                 for i, (t, f) in enumerate([(100, False), (149, False), (199, True)])]
        issues = list(p['group'](cases))
        self.assertEqual([c.first for c in issues], [True, False, True])
        with redirect_stdout(StringIO()):
            rows = p['score'](issues, {'b': x})
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[cases[0].key].rotated)
        self.assertEqual(issues[0].pred[:6], (.5, .5, .5, .6, .6, .6))

    def test_errors(self):
        h = (1., 3., 9., 5., 2., 6.)
        c = p['Issue'](('a', 1, 'b', 2), (), 150, 149, 149, True, True, True, h)
        with redirect_stdout(StringIO()):
            row = p['score'](p['group']([c]), {'b': ramp(250)})[c.key]
        self.assertEqual(row.outcome, 34)
        np.testing.assert_allclose(row.errors, [31.5, 31.4, 33, 31.4, 31.4, 31.5,
                                                2.5, 2.6, 1, 2.6, 2.6, 2.5, 34, 1])
        np.testing.assert_allclose(p['forecasts'](h, True, False, .05),
            [2.5, 2.55, 1, 2.55, 2.5, 2.5, 3.5, 3.55, 2, 3.55, 3.5, 3.5, 0, 0])

    def test_stability(self):
        rows = [p['q']['Row']('090b', flag, None, (), (0, 0, 0, 0, 0, v),
                             0, False, (1, 0)*7, ('b', i), True)
                for i, (flag, v) in enumerate([(True, .1), (False, 0), (True, .10001)])]
        with redirect_stdout(StringIO()):
            stable, changing = p['stability'](rows)
        self.assertEqual(stable[-2], 1)
        self.assertIsNone(changing)

    def test_cutoff(self):
        Mark = p['q']['swing']['Mark']
        def pair(i, t, gap):
            D = p['D']
            gaps = tuple(map(D, (.2, gap, .2, .2)))
            return tuple(Mark(i+j, D(t), 1, gaps, role, '')
                         for j, role in enumerate('AB'))
        x = ramp(300)
        c, = p['freeze'](x, x, [pair(1, 2, .1), pair(3, 16, .2)], 'a', 'b')
        self.assertEqual((c.ja, c.jb, c.t), (151, 151, 178))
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
