"""Synthetic checks for paired_anchor.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_anchor.py')))
window = p['window']


def ramp(n):
    return np.arange(n, dtype=float)


class Anchor(unittest.TestCase):
    def test_windows(self):
        x = np.repeat([0., 4., 0., 10., 16.], 10)
        self.assertEqual(window(x, 49), (16, 16))
        x[49] += 20
        self.assertEqual(window(x, 49), (16, 16))
        self.assertEqual(window(x, 49, means=True), (18, 18))
        self.assertEqual(window(x[::-1], 49), (-16, 0))
        x[10] = np.inf
        self.assertEqual(window(x, 49), (None, None))

    def test_runs(self):
        x = np.r_[19., np.full(100, 20.)]
        self.assertIsNone(p['q']['run_start'](x, 99))
        self.assertEqual(p['q']['run_start'](x, 100), 1)
        x[0] = np.nan
        self.assertIsNone(p['q']['run_start'](x, 100))

    def test_missing_and_rotation(self):
        x = ramp(200)
        self.assertEqual(window(x, 48), (None, None))
        self.assertEqual(window(x, 200), (None, None))
        self.assertIn(None, p['history'](x, x, 98, 99))
        cases = [p['Issue'](('a', i, 'b', i), (), t, 99, 99, f, f, f, (.5, 1., .5, 2.)*2)
                 for i, (t, f) in enumerate([(100, False), (149, False), (199, True)])]
        issues = list(p['group'](cases))
        self.assertEqual([c.first for c in issues], [True, False, True])
        with redirect_stdout(StringIO()):
            rows = p['score'](issues, {'b': x})
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[cases[0].key].rotated)
        self.assertEqual(issues[0].pred[:6], (.5, .5, .5, .4, .4, .4))

    def test_direction_and_errors(self):
        x = ramp(350)
        cases = [p['Issue'](('a', i, '090b', i), (), 120+50*i, 99, 99,
                            flag, flag, flag, (1., 5., 5., 4., 2., la, 6., 8.))
                 for i, (flag, la) in enumerate([(True, 9), (False, 9),
                                                 (True, 7), (False, 7)])]
        with redirect_stdout(StringIO()):
            rows = p['score'](p['group'](cases), {'090b': x})
            checks = list(p['direction_checks'](rows.values()))
            row = rows.pop(cases[1].key)
            sparse = list(p['direction_checks'](rows.values()))
        self.assertEqual(row.outcome, 40)
        np.testing.assert_allclose(row.errors, [35, 35, 34, 34.9, 34.9, 34.9,
                                                2, 2, 1, 1.9, 1.9, 1.9, 40, 6])
        np.testing.assert_allclose([s[-2] for s in checks], [-.05, .05, .05])
        self.assertIsNone(sparse[1])
        self.assertIsNone(sparse[2])

    def test_pressure_bias(self):
        h = (1, 4, 5, 5, 2, 9, 6, 8)
        pred = p['forecasts'](h, True, False, 1)
        self.assertEqual(pred, (5, 5, 6, 5, 5, 5, 4, 4, 5, 4, 4, 4, 0, 0))
        self.assertEqual(p['forecasts'](h, True, False, 0)[1::6], (5.1, 3.9, 0))
        self.assertEqual(p['step'](8, 8, 0), 0)
        self.assertEqual(p['step'](8, 9.01, 1), -.1)

    def test_cutoff(self):
        Mark = p['q']['swing']['Mark']
        def pair(i, t, gap):
            D = p['D']
            gaps = tuple(map(D, (.2, gap, .2, .2)))
            return tuple(Mark(i+j, D(t), 1, gaps, role, '')
                         for j, role in enumerate('AB'))
        x = ramp(300)
        c, = p['freeze'](x, x, [pair(1, 2, .1), pair(3, 15, .2)], 'a', 'b')
        self.assertEqual((c.ja, c.jb, c.t), (141, 141, 168))
        self.assertTrue(c.flag)

    def test_symmetry(self):
        D = p['D']
        def mark(*gaps):
            return p['q']['swing']['Mark'](1, D(0), None, tuple(map(D, gaps)), 'A', '')
        old = mark(.1, .2, .3, .4)
        self.assertFalse(p['more_symmetric'](old, mark(.05, .1, .15, .2)))
        self.assertTrue(p['more_symmetric'](old, mark(.1, .3, .3, .4)))
        self.assertFalse(p['more_symmetric'](old, mark(.1, .2, .3, .5)))
        self.assertTrue(p['same'](old, mark('.102000000001', .2, .3, .4)))
        self.assertFalse(p['same'](old, mark('.1020000000011', .2, .3, .4)))

    def test_decision(self):
        Row = p['q']['Row']
        rows = [Row(tag, i < 5, 1, (), (), .5, False, (), (tag, i), True)
                for tag in ('078a', '090b') for i in range(10)]

        def decide(gain=.05, always=2, zero=2, prior=0, sample=rows, check=.05):
            scores = [1., 1.-gain, 2., always, 2., 2.]+[0]*6+[zero, .2, gain, prior]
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
        self.assertEqual(decide(zero=.95), 'inconclusive')
        self.assertEqual(decide(check=0), 'inconclusive')
        self.assertEqual(decide(), 'candidate')


if __name__ == '__main__':
    unittest.main()
