"""Small boundary checks. The file verification also enumerates disjoint sets directly."""
import json
import itertools
import math
import sys
import unittest
from statistics import mean
from pathlib import Path
import numpy as np
from matched_settling import phase, distance, choose, valid, pitch_pair, match
from settling_overlap import largest
from quiet_offsets import windows


class Checks(unittest.TestCase):
    def test_bounds(self):
        self.assertEqual(list(map(phase,[-.31,-.3,.3,.31])),[-1,0,0,1])
        a = np.zeros((2,6))
        b = a.copy()
        b[1,:3] = 15,.3,20
        self.assertIsNotNone(distance(a,b))
        for i,v in enumerate([15.01,.31,20.01]):
            c=b.copy()
            c[1,i]=v
            self.assertIsNone(distance(a,c))
        self.assertEqual([s for s,_ in choose([(0,8,8,0),(0,8,-8,0),(0,9,9,0),
                                              (0,16,16,0),(0,17,-17,0)])],[-8,8,16])
        x = np.zeros((66000,5))
        self.assertTrue(valid(x,'091a',65000,65000))
        self.assertFalse(valid(x,'091a',64000,65000))
        self.assertFalse(valid(x,'091a',65700,65000))
        self.assertFalse(valid(x,'091a',99,99))

    def test_strict_drop_and_matching(self):
        a = np.zeros((5000,5))
        p = np.array([2000,2000])
        a[1980:2000,0]=np.arange(20)*5
        a[2020:2040,0]=np.arange(20)*4
        self.assertFalse(pitch_pair([a,a],p))
        tags = ('119a','119b')
        def choose_shifts():
            return [s for s,_ in match([a,a], tags, p, np.array([p]))[0]]
        before = choose_shifts()
        a[2000:2040,0]=np.arange(40)*3
        self.assertTrue(pitch_pair([a,a],p))
        self.assertEqual(before,choose_shifts())
        self.assertTrue(all(abs(u)>=8 for u in before))

    def test_largest(self):
        self.assertEqual(largest([{1},{0,2},{1}],[2,50,5]),(2,1,7,7))
        self.assertEqual(largest([{1},{0},set()],[2,50,5]),(2,2,7,55))


def direct(csv, source, posthoc):
    """Enumerate all maximal sets via compatible cliques, using the other selector."""
    data=json.loads(Path(source).read_text())
    check=json.loads(Path(posthoc).read_text())
    times={(a.line,b.line):(math.ceil(a.onset*10),math.ceil(b.onset*10))
           for a,b in windows(Path(csv))}
    alternatives=[]
    for day, expected in check['bydate'].items():
        rows=[e for e in data['events'] if e['date']==day]
        blocks=[{(tag, tick+10*s+k) for tag,tick in enumerate(times[tuple(e['rows'])])
                 for s in e['shifts'] for k in range(-40,40)} for e in rows]
        compat={i:{j for j,b in enumerate(blocks) if a.isdisjoint(b)} for i,a in enumerate(blocks)}
        def cliques(chosen, possible, previous):
            if not possible and not previous:
                yield chosen
                return
            pivot=max(possible|previous,key=lambda q:len(possible & compat[q]))
            for i in sorted(possible-compat[pivot]):
                yield from cliques(chosen|{i},possible&compat[i],previous&compat[i])
                possible.remove(i)
                previous.add(i)
        sets=list(cliques(set(),set(compat),set()))
        size=max(map(len,sets))
        values=[e['flags'][0]['pitch']-mean(y['pitch'] for y in e['flags'][1:]) for e in rows]
        gains=[mean(values[q] for q in chosen) for chosen in sets if len(chosen)==size]
        assert (size,len(gains))==(expected['n'],expected['alternatives'])
        assert np.allclose([min(gains),max(gains)],[expected['lo'],expected['hi']])
        alternatives.append(gains)
    no_april=[mean(group) for group in itertools.product(*alternatives[:-1])]
    assert len(no_april)==480
    print('All largest sets checked. Without April 1:',len(no_april),min(no_april),max(no_april),
          'meeting 0.10:',sum(x>=.1-1.e-12 for x in no_april))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    if len(sys.argv)>1:
        direct(*sys.argv[1:])
    unittest.main(argv=[sys.argv[0]])
