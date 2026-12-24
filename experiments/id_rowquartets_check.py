"""Recount via sorted spacings and subtract every day independently."""
from collections import defaultdict
from pathlib import Path
import csv

def read(key):
    with Path(__file__).with_name(f'id-rowquartets-{key}.csv').open() as f:
        return list(csv.DictReader(f))

def key(r):
    return r['panel'],r['file'],r['second']

support = {key(r):r for r in read('support')}
decisions = read('decisions')
assert len(support)==7414 and len(decisions)==2*len(support)
assert len({(*key(r),r['method']) for r in decisions})==len(decisions)
for r in decisions:
    s = support[key(r)]
    assert r['category']==s['category'] and r['day']==s['day']
    v = list(map(float,r['values'].split()))
    if r['method']=='lag':
        v = [round(x*(60 if r['panel']=='S04' else 96)) for x in v]
    if len(v)<4:
        assert int(r['unavailable']) and not int(r['issued'])
        continue
    a,b,c,d = sorted(v)
    total = d-a+c-b
    gain = 2*(c-b)/total if total else 0
    assert abs(gain-float(r['gain']))<1e-10
    assert int(r['issued'])==(gain>=.75)
    if gain>=.75:
        pair = next(i for i in [1,2,3] if (v[0]<=b)==(v[i]<=b))
        assert pair+1==int(r['paired_rank'])
        lines = s['lines'].split()
        assert bool(int(r['exact']))==(s['category']=='2+2' and lines[0]==lines[pair])

for panel in ['Remote','S04']:
    group = [r for r in decisions if r['panel']==panel]
    deltas,offers = [],[]
    for day in sorted({r['day'] for r in group}):
        reduced = [r for r in group if r['day']!=day]
        deltas.append(sum(int(r['exact'])*(1 if r['method']=='lag' else -1) for r in reduced))
        def rate(cat):
            subset = [r for r in reduced if r['category']==cat and r['method']=='lag']
            return sum(int(r['issued']) for r in subset)/len(subset)
        offers.append(rate('2+2')-rate('4+0'))
    print(panel,len(deltas),'exact difference',min(deltas),max(deltas),
          'lag offer difference',round(min(offers),4),round(max(offers),4))
