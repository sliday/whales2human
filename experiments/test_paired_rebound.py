"""Synthetic checks for paired_rebound.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_rebound.py')))
share = p['share']


def ramp(n):
    return np.column_stack((np.arange(n, dtype=float), np.zeros((n, 2))))


class Rebound(unittest.TestCase):
    def test_halves(self):
        x = ramp(50)
        x[25:, 0] = 100+3*x[25:, 0]
        self.assertEqual(share(x, 49), .75)
        x[:, 0] = (-1.)**np.arange(50)
        self.assertIsNone(share(x, 49))
        self.assertEqual(share(x, 49, True), .5)
        x[2] = np.nan
        self.assertIsNone(share(x, 49, True))

    def test_closed_mask(self):
        mark = p['q']['swing']['Mark'](1, .95, .1, (), '?', '')
        blocked = p['mask'](50, [mark])
        self.assertEqual(np.flatnonzero(blocked).tolist(), list(range(2, 20)))
        self.assertIsNone(share(ramp(50), 49, blocked=blocked))
        blocked[2:4] = False
        self.assertEqual(share(ramp(50), 49, blocked=blocked), .5)

    def test_missing_and_rotation(self):
        x = ramp(200)
        self.assertIsNone(share(x, 48))
        self.assertIsNone(share(x, 200))
        self.assertIn(None, p['history'](x, x, 98, 99))
        cases = [p['Issue'](('a', i, 'b', i), (), t, 99, 99, f, f, f, (.5,)*4)
                 for i, (t, f) in enumerate([(100, False), (149, False), (199, True)])]
        issues = list(p['group'](cases))
        self.assertEqual([c.first for c in issues], [True, False, True])
        with redirect_stdout(StringIO()):
            rows = p['score'](issues, {'b': (x, np.zeros(200))})
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[cases[0].key].rotated)
        self.assertEqual(issues[0].pred[:6], (.5, .5, .5, .55, .55, .55))

    def test_cutoff(self):
        Mark = p['q']['swing']['Mark']
        def pair(i, t, gap):
            return tuple(Mark(i+j, t, 1, (gap, .2, .2, .2), role, '')
                         for j, role in enumerate('AB'))
        x = ramp(300)
        c, = p['freeze'](x, x, [pair(1, 2, .3), pair(3, 15, .2)], 'a', 'b')
        self.assertEqual((c.ja, c.jb, c.t), (141, 141, 168))
        self.assertTrue(c.regular)
        self.assertEqual(p['predictions'](.2, .6, True, False)[1], .55)

    def test_decision(self):
        Row = p['q']['Row']
        rows = [Row(tag, i < 5, 1, (), (), .5, False, (), (tag, i), True)
                for tag in ('078a', '090b') for i in range(10)]

        def decide(gain=.01, always=.2, constant=.2, prior=0, sample=rows, check=.01):
            scores = [.1+gain, .1, .2, always, .2, .2]+[0]*6+[constant, .2, gain, prior]
            with redirect_stdout(StringIO()):
                return p['verdict'](sample, scores, [(check, 0)])
        self.assertEqual(decide(sample=rows[:-1]), 'insufficient')
        self.assertEqual(decide(0), 'retire')
        self.assertEqual(decide(always=.1), 'retire')
        self.assertEqual(decide(.00999), 'inconclusive')
        self.assertEqual(decide(prior=.01), 'inconclusive')
        self.assertEqual(decide(constant=.1), 'inconclusive')
        self.assertEqual(decide(check=0), 'inconclusive')
        self.assertEqual(decide(), 'candidate')


if __name__ == '__main__':
    unittest.main()
