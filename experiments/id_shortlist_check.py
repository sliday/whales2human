"""Audit lists against the earlier label counts and exact shuffle bounds."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment


def read(key):
    with (Path(__file__).parent/key).open() as f:
        return list(csv.DictReader(f))


records = read('id-pooledlag-features.csv')
for k in (2,3):
    rows = [r for r in read('id-shortlist-decisions.csv') if int(r['k'])==k]
    assert len({r['clip'] for r in rows})==len(rows)==144
    for r in rows:
        counts = Counter(x['label'] for x in records if x['day']<r['date'])
        freq = sorted(counts,key=lambda x:(-counts[x],int(x)))
        order = r['ranked'].split()
        assert len(order)==len(counts)>k and set(counts)==set(order)
        assert sorted(map(float,r['scores'].split()),reverse=True)==list(map(float,r['scores'].split()))
        assert r['winner']==order[0] and freq==r['frequency'].split()
        assert [x for x in freq if x!=order[0]]==r['fixed'].split()[1:]
        assert int(r['extra'])==int(r['actual'] in order[1:k])
    for key in ('all','err'):
        groups = defaultdict(list)
        for r in rows:
            if key=='all' or int(r['rank'])>1:
                groups[r['date'],r['winner']].append(r)
        lo = hi = 0
        expected = Fraction()
        for group in groups.values():
            mat = np.array([[int(a['actual'] in b['ranked'].split()[1:k])
                             for b in group] for a in group])
            lo += int(mat[linear_sum_assignment(mat)].sum())
            hi += int(mat[linear_sum_assignment(-mat)].sum())
            expected += Fraction(int(mat.sum()),len(group))
        assert abs(sum(float(r[key+'_expected']) for r in rows)-float(expected))<1e-10
        print(k,key,'min mean max',lo,expected,hi)
