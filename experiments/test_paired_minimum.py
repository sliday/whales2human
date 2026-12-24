"""Synthetic checks for paired_minimum.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_minimum.py')))
minimum = p['minimum']


def ramp(n):
    return np.arange(n, dtype=float)


class Minimum(unittest.TestCase):
    def test_windows(self):
        x = np.repeat([0., 4., 0., 10., 16.], 10)
        self.assertEqual(minimum(x, 49), 0)
        self.assertEqual(minimum(x, 49, path=True), 4)
        x[29] += 20
        self.assertEqual(minimum(x, 49), 0)
        self.assertEqual(minimum(x, 49, means=True), 1)
        for i in range(3):
            d = ramp(5)*10
            d[i+2] = d[i]+2
            self.assertEqual(minimum(np.repeat(d, 10), 49), 1)
        x[10] = np.inf
        self.assertIsNone(minimum(x, 49))

    def test_runs(self):
        x = np.r_[19., np.full(100, 20.)]
        self.assertIsNone(p['q']['run_start'](x, 99))
        self.assertEqual(p['q']['run_start'](x, 100), 1)
        x[0] = np.nan
        self.assertIsNone(p['q']['run_start'](x, 100))

    def test_missing_and_rotation(self):
        x = ramp(200)
        self.assertIsNone(minimum(x, 48))
        self.assertIsNone(minimum(x, 200))
        self.assertIn(None, p['history'](x, x, 98, 99))
        cases = [p['Issue'](('a', i, 'b', i), (), t, 99, 99, f, f, f, (.5,)*4)
                 for i, (t, f) in enumerate([(100, False), (149, False), (199, True)])]
        issues = list(p['group'](cases))
        self.assertEqual([c.first for c in issues], [True, False, True])
        with redirect_stdout(StringIO()):
            rows = p['score'](issues, {'b': x})
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[cases[0].key].rotated)
        self.assertEqual(issues[0].pred[:6], (.5, .5, .5, .45, .45, .45))

    def test_duration_and_errors(self):
        x = ramp(350)
        cases = [p['Issue'](('a', i, '090b', i), (), 120+50*i, 99, 99,
                            flag, flag, flag, (1., 5., 2., 6.), i >= 2)
                 for i, flag in enumerate((True, False, True, False))]
        issues = {c.key: c for c in p['group'](cases)}
        with redirect_stdout(StringIO()):
            rows = p['score'](issues.values(), {'090b': x})
            checks = list(p['duration_checks'](issues, rows))
            row = rows.pop(cases[-1].key)
            sparse = list(p['duration_checks'](issues, rows))
        self.assertEqual(row.outcome, 10)
        np.testing.assert_allclose(row.errors, [5, 5, 4, 5.5, 5.5, 5.5,
                                                2, 2, 1, 2.4, 2.4, 2.4, 10, 6])
        self.assertEqual([s[-2] for s in checks], [-.25, -.25])
        self.assertIsNone(sparse[1])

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
        self.assertTrue(c.stretch and c.longer)
        self.assertEqual(p['predictions'](1, 5, True, False),
                         (4, 3.6, 5, 3.6, 4, 4))

    def test_stretch(self):
        D = p['D']
        def mark(*gaps):
            return p['q']['swing']['Mark'](1, D(0), None, tuple(map(D, gaps)), 'A', '')
        old = mark(.1, .2, .3, .4)
        self.assertFalse(p['stretches'](old, mark(.05, .1, .15, .2)))
        self.assertTrue(p['stretches'](old, mark(.1, .3, .3, .4)))
        self.assertFalse(p['stretches'](old, mark(.1, .2, .3, .5)))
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
