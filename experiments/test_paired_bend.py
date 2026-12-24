"""Synthetic checks for paired_bend.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_bend.py')))
bend = p['bend']


def ramp(n):
    return np.arange(n, dtype=float)


class Bend(unittest.TestCase):
    def test_windows(self):
        x = ramp(50)
        self.assertEqual(bend(x, 49), 0)
        x[10:20] += 3
        x[30:40] -= 6
        self.assertEqual(bend(x, 49), 3)
        x[29] += 30
        self.assertEqual(bend(x, 49), 3)
        self.assertEqual(bend(x, 49, True), 4)
        x[0] = np.inf
        self.assertIsNone(bend(x, 49))

    def test_runs(self):
        x = np.r_[19., np.full(100, 20.)]
        self.assertIsNone(p['q']['run_start'](x, 99))
        self.assertEqual(p['q']['run_start'](x, 100), 1)
        x[0] = np.nan
        self.assertIsNone(p['q']['run_start'](x, 100))

    def test_missing_and_rotation(self):
        x = ramp(200)
        self.assertIsNone(bend(x, 48))
        self.assertIsNone(bend(x, 200))
        self.assertIn(None, p['history'](x, x, 98, 99))
        cases = [p['Issue'](('a', i, 'b', i), (), t, 99, 99, f, f, f, (.5,)*4)
                 for i, (t, f) in enumerate([(100, False), (149, False), (199, True)])]
        issues = list(p['group'](cases))
        self.assertEqual([c.first for c in issues], [True, False, True])
        with redirect_stdout(StringIO()):
            rows = p['score'](issues, {'b': x})
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[cases[0].key].rotated)
        self.assertEqual(issues[0].pred[:6], (.5, .5, .5, .625, .625, .625))

    def test_cutoff(self):
        Mark = p['q']['swing']['Mark']
        def pair(i, t, gap):
            return tuple(Mark(i+j, t, 1, (.2, gap, .2, .2), role, '')
                         for j, role in enumerate('AB'))
        x = ramp(300)
        c, = p['freeze'](x, x, [pair(1, 2, .3), pair(3, 15, .2)], 'a', 'b')
        self.assertEqual((c.ja, c.jb, c.t), (141, 141, 168))
        self.assertTrue(c.switch)
        self.assertEqual(p['predictions'](1, 5, True, False)[1], 5)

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
