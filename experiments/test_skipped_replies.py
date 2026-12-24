"""Small closed cases. With two JSON paths also check the independent recount."""
import json
from itertools import combinations
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import skipped_replies as sr

U = sr.SEC


def toy(a, b):
    # Two synthetic tag positions exactly 10 sound-seconds apart.
    return [[sr.Event(round(t*U), 1000*tag+i, (15000*tag, 0, 0))
             for i, t in enumerate(times)] for tag, times in enumerate([a,b])]


def modes(events):
    return sr.variants(events, sr.intervals(events))


class TestSkipped(unittest.TestCase):
    def test_exact_endpoint(self):
        rows = modes(toy([0,30],[10]))['all']
        self.assertEqual(sr.at(rows, -1), [])
        self.assertEqual(sr.at(rows, 10*U+1), [])
        self.assertEqual([len(sr.at(rows,d)) for d in (0,10*U)], [1,1])

    def test_reverse_direction(self):
        a = modes(toy([0,20],[12]))['all']
        b = modes(toy([12],[0,20]))['all']
        self.assertEqual(sr.best(sr.sweep(a)), [1,-2*U])
        self.assertEqual(sr.best(sr.sweep(b)), [1,2*U])

    def test_single_clock(self):
        rows = modes(toy([0,20,60,80],[12,68]))['all']
        self.assertEqual(sr.best(sr.sweep(rows)), [1,-2*U])

    def test_missing_position_blocks_adjacency(self):
        ev = toy([0,30],[5,17])
        ev[1][0] = sr.replace(ev[1][0], pos=(float('nan'),0,0))
        choices = modes(ev)
        self.assertEqual(len(sr.at(choices['all'],0)),1)
        self.assertFalse(sr.at(choices['adjacent'],0))

    def test_endpoint_tie(self):
        v = modes(toy([0,30],[0,16]))
        self.assertFalse(sr.at(v['adjacent'],0))
        self.assertEqual(len(sr.at(v['adjacent'],-1)),1)

    def test_inclusive_asymmetry(self):
        v = modes(toy([0,30],[16]))
        self.assertEqual(len(sr.at(v['short'],0)),1)
        self.assertFalse(sr.at(v['short'],-1))
        self.assertEqual(len(sr.at(v['long'],-2*U)),1)
        self.assertFalse(sr.at(v['long'],-2*U+1))

    def test_intervals_touch(self):
        rows = modes(toy([0,30,60],[15,45]))['all']
        self.assertEqual(len(sr.at(rows,0)),1)

    def test_cross_clock_contact(self):
        # A span fixed at 0..10 ticks. B starts at 10+u.
        a = sr.Chain((1,2,3),False,0,4,10,0,0,-2,2)
        b = sr.Chain((4,5,6),True,10,15,20,0,0,-2,2)
        self.assertEqual(sr.best(sr.sweep([a,b]),0,2),[2,1])

    def test_exhaustive_small_packings(self):
        rand = Random(213)
        for rep in range(50):
            rows = []
            for i in range(6):
                a = rand.randint(0,45)
                l, h = sorted(rand.sample(range(-6,7),2))
                rows.append(sr.Chain((i,),i%2,a,a+2,a+rand.randint(4,16),0,0,l,h))
            def brute(u):
                seq = [(c.start+c.outer_b*u,c.end+c.outer_b*u)
                       for c in rows if c.lo<=u<=c.hi]
                return max(len(g) for n in range(len(seq)+1) for g in combinations(seq,n)
                           if all(q<r or s<p for (p,q),(r,s) in combinations(g,2)))
            curve = sr.sweep(rows)
            scores = {u: brute(u) for u in range(-6,7)}
            for u, k in scores.items():
                self.assertEqual(sr.best(curve,u,0),[k,0])
            k, _, u = min((-k,abs(u),u) for u,k in scores.items())
            self.assertEqual(sr.best(curve,0,6),[-k,u])

    def test_planted_chains(self):
        # 12 separated exchanges. A makes an extra start ten seconds in.
        ev = toy([600*i+t for i in range(12) for t in (0,10,30)],
                 [600*i+17 for i in range(12)])
        v = modes(ev)
        full = sr.bank(v['all'])[0]
        self.assertEqual((full['k'],full['high']), (12,0))
        self.assertEqual(sr.best(sr.sweep(v['adjacent']))[0], 0)
        self.assertEqual(sr.best(sr.sweep(v['short']))[0], 12)
        self.assertEqual(sr.best(sr.sweep(v['long']))[0], 0)


def compare(file1, file2):
    x, y = [json.loads(Path(p).read_text()) for p in (file1,file2)]
    for d in ('182','186'):
        a, b = x[d], y[d]
        for k in ('timed','timed_located'):
            assert a['counts'][k] == b[k]
        assert a['located'] == b['located']
        assert a['nominal_candidates'] == b['latency']
        assert a['stats']['all']['zero'] == b['zero']
        assert a['results'] == b['results']
        print(d, 'matched', len(b['results'])*4, 'counts and chosen corrections')


if __name__ == '__main__':
    if len(sys.argv) == 3:
        compare(*sys.argv[1:])
    else:
        unittest.main()
