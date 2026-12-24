"""Boundary cases using invented click times, not field observations."""
import runpy
import unittest
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).parent
code = HERE / 'score.py'
s = runpy.run_path(str(code)) if code.exists() else {}


class TestLoad(unittest.TestCase):
    def test_hash_before_decoding(self):
        with self.assertRaisesRegex(ValueError, 'S01'):
            s['load'](Path(__file__), False)


def row(i, role, start, *gaps):
    times = [D(str(start))]
    for g in gaps:
        times.append(times[-1] + D(str(g)))
    return i, role, tuple(times)


P = row(2, 1, 0, .1, .2, .1)
A = row(3, 2, 1, .1, .1, .2)
B = row(4, 1, 1.5, .2, .1, .1)


class TestIssue(unittest.TestCase):
    def test_scale_and_prediction(self):
        d = s['issue'](s['Clock']([P, A, B]), 1)
        self.assertEqual((d.h, d.c, d.f), (50, 50, 45))
        self.assertAlmostEqual(float(d.e), 140 / 3)
        self.assertEqual(s['share'](row(7, 1, 0, .2, .4, .2)), d.h)

    def test_no_skipping(self):
        self.assertIsInstance(s['issue'](s['Clock']([P, row(5, 1, .7), A]), 2), str)
        self.assertIsInstance(s['issue'](s['Clock']([P, A, row(5, 3, 1.4)]), 1), str)

    def test_only_visible_collisions(self):
        c = s['Clock']([P, A, row(5, 3, 1.401)])
        self.assertEqual(s['issue'](c, 1).f, 45)
        # A previous row has a late click at exactly 2 ms from P4.
        t = row(7, 3, -1, 1.402)
        self.assertIsInstance(s['issue'](s['Clock']([t, P, A]), 2), str)

    def test_context_and_precue(self):
        q = row(1, 1, -3, .1, .3, .1)
        d = s['issue'](s['Clock']([q, P, A]), 2)
        self.assertEqual((d.c, d.q), (51, 60))
        self.assertIsNone(s['issue'](s['Clock']([q, row(6, 1, -1), P, A]), 3).q)


class TestFollow(unittest.TestCase):
    def cases(self, rows, shift=0):
        return s['extract']({'sw106a001': rows}, shift)

    def test_scored_order_and_edges(self):
        for start in [1.5, 6.4]:
            target = row(4, 1, start, .2, .1, .1)
            cases, flow = self.cases([target, A, P])
            self.assertEqual(len(cases), 1)
            self.assertEqual((cases[0].ids, cases[0].y), ((2, 3, 4), 25))
            self.assertEqual(flow['106a']['scored'], 1)
        self.assertFalse(self.cases([P, A, B], 2)[0])
        self.assertEqual(len(self.cases([P, A, B], -2)[0]), 1)

    def test_next_only(self):
        for bad in [row(4, 1, 1.49), row(4, 1, 1.6), row(4, 3, 1.6)]:
            self.assertFalse(self.cases([P, A, bad, row(5, 1, 2, .1, .2, .1)])[0])
        self.assertFalse(self.cases([P, A, B, row(5, 3, 1.5)])[0])

    def test_full_clock_and_target_unseen(self):
        target = row(4, 1, 1.6, .2, .1, .1)
        for end in (2, 2.002):
            cases, flow = self.cases([P, A, target, row(5, 3, end)])
            self.assertFalse(cases)
            self.assertEqual(flow['106a']['contested_B'], 1)
        self.assertEqual(len(self.cases([P, A, target, row(5, 3, 2.003)])[0]), 1)


class TestScoring(unittest.TestCase):
    def make(self, tag, cue, y, i=1, prior=30):
        d = s['Forecast'](40, 42, 38, s['mix'](40, cue), prior, cue)
        return s['Case']('sw'+tag+'001', (2, 1), (i-1, i, i+1), D('.3'), d, y)

    def test_equal_day_not_pooling(self):
        a, b = self.make('106a', 50, 42), self.make('114b', 30, 48)
        m = s['summary']([a, a, a, b])
        self.assertEqual((m['n'], m['days'], m['H'], m['F']), (4, 2, 5, 5))
        self.assertEqual((m['wins'], m['ties'], m['losses']), (3, 0, 1))
        self.assertEqual(m['better_dates'], 1)
        self.assertEqual(s['summary']([])['n'], 0)

    def test_all_other_offsets_not_self(self):
        rows = [self.make('106a', n, y, i) for i, (n, y) in enumerate([(30, 38), (40, 40), (50, 42)])]
        rows.append(self.make('114b', 30, 33))
        m = s['rotation'](rows)
        self.assertEqual((m['n'], m['days'], m['real']), (3, 1, 0))
        self.assertAlmostEqual(m['shifted'], 8/3)
        self.assertEqual(s['rotation']([rows[0], rows[0]])['n'], 0)

    def test_backwards_same_subset(self):
        m = s['backwards']([self.make('106a', 50, 42), self.make('106a', 20, 42, prior=None)])
        self.assertEqual((m['n'], m['forward'], m['backward']), (1, 2, 4))

    def test_sign_tail(self):
        self.assertEqual(s['flips']([1, 1, 1]), (1, 8))
        self.assertEqual(s['flips']([-1, -1, -1]), (8, 8))


class TestVerdict(unittest.TestCase):
    def test_support_before_direction(self):
        p = {'n': 50, 'days': 4, 'up': 10, 'down': 10, 'better_dates': 3, 'F': 2, 'C': 2.25, 'E': 2.5, 'H': 3}
        guards = [p], p, {'n': 20, 'real': 2, 'shifted': 3}, {'n': 20, 'forward': 1, 'backward': 0}
        decide = s['verdict']
        self.assertEqual(decide(p, *guards), 'CANDIDATE')
        self.assertEqual(decide(dict(p, days=3, F=4), *guards), 'INSUFFICIENT')
        self.assertEqual(decide(dict(p, down=9), *guards), 'INSUFFICIENT')
        self.assertEqual(decide(dict(p, n=49), *guards), 'INSUFFICIENT')
        self.assertEqual(decide(dict(p, better_dates=2), *guards), 'RETIRE')
        self.assertEqual(decide(dict(p, C=2.249), *guards), 'RETIRE')
        self.assertEqual(decide(p, [dict(p, C=2)], *guards[1:]), 'INCONCLUSIVE')
        self.assertEqual(decide(p, *guards[:2], {'n': 19}, guards[3]), 'INCONCLUSIVE')
        self.assertEqual(decide(p, *guards[:3], {'n': 0}), 'INCONCLUSIVE')
        self.assertEqual(decide(p, *guards[:3], {'n': 20, 'forward': 1, 'backward': 1}), 'INCONCLUSIVE')


class TestOutput(unittest.TestCase):
    def test_summary_and_private_rows(self):
        samples = {'sw106a001': [P, A, B]}
        public, rows = s['analyze'](samples, samples)
        self.assertEqual(public['verdict'], 'INSUFFICIENT')
        self.assertEqual(public['panels']['S01']['by_day']['106a']['H'], 25)
        self.assertEqual(public['panels']['S01']['by_day']['106a']['F'], 20)
        self.assertEqual(public['panels']['S01']['flow']['106a']['issued'], 2)
        self.assertEqual(public['panels']['S01']['flow']['106a']['no_next'], 1)
        self.assertEqual(rows[0]['ids'], [2, 3, 4])
        self.assertEqual(rows[0]['errors'][-1], '20')
        self.assertNotIn('sw106a001', str(public))
        self.assertIn('2014-04-16', s['as_csv'](public))

    def test_empty(self):
        public, rows = s['analyze']({}, {})
        self.assertEqual((public['verdict'], rows), ('INSUFFICIENT', []))
        self.assertIn('2015-03-02', s['as_csv'](public))


class TestVerifier(unittest.TestCase):
    def test_compare_exactly_once(self):
        checker = HERE / 'check.py'
        self.assertTrue(checker.exists(), 'need independent check.py')
        verify = runpy.run_path(str(checker))['compare_rows']
        row_a = {'ids': [2, 3, 4], 'tag': '106a', 'wait': '0.1', 'observed': '25',
                 'predicted': ['50', '50', '140/3', '45'], 'errors': ['25', '25', '65/3', '20']}
        self.assertEqual(verify([row_a], [row_a]), 1)
        for altered in [[], [row_a, row_a], [{**row_a, 'observed': '26'}],
                        [{**row_a, 'errors': ['25', '25', '65/3', '19']}]]:
            with self.assertRaises(ValueError):
                verify([row_a], altered)


if __name__ == '__main__':
    unittest.main()