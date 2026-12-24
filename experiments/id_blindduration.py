"""Audit support without reading any model forecasts."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from itertools import product
import csv
import sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from scipy.optimize import linear_sum_assignment

here = Path(__file__).parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-blindduration-{key}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


anchors = read(Path(sys.argv[1]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
bundles = read(Path(sys.argv[2]),'f6b1394a692bfea98812a2d8480c4303dd29873fe5405380b13ae147c5d26a78')
meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
times = defaultdict(list)
members = defaultdict(set)
for r in anchors:
    times[r['clip']].append(int(r['local']))
    members[r['component']].add(r['clip'])
dates = defaultdict(dict)
for r in bundles:
    if int(r['rivals']):
        clips = []
        for c in r['components'].split():
            i, = members[c]
            assert meta[i]['day']==r['day'] and meta[i]['label']==r['label']
            clips.append(i)
        dates[r['day']][r['label']] = clips
assert len(dates)==6


def links(day):
    names = sorted(dates[day])
    left,right = [dates[day][n] for n in names]
    assert set(left).isdisjoint(right)
    for a,b in product(left,right):
        x,y = [max(times[i])-min(times[i]) for i in (a,b)]
        u,v = [meta[i]['type'] for i in (a,b)]
        count = len(times[a])==len(times[b])
        kind = count and u==v
        close = min(x,y)>0 and 20*abs(x-y)<=x+y
        yield dict(day=day,pair='-'.join(names),a=a,b=b,type_a=u,type_b=v,n_a=len(times[a]),n_b=len(times[b]),
                   duration_a=x,duration_b=y,all=1,count=int(count),kind=int(kind),
                   close_type=int(kind and close),primary=int(kind and close and bool(u.strip()) and 'NOISE' not in u))


def summary(rows):
    for day in sorted(dates):
        sub = [r for r in rows if r['day']==day]
        a,b = [sorted({r[k] for r in sub}) for k in ('a','b')]
        for stage in ('all','count','kind','close_type','primary'):
            x = np.zeros((len(a),len(b)),int)
            for r in sub:
                x[a.index(r['a']),b.index(r['b'])] = r[stage]
            matched = sum(maximum_bipartite_matching(csr_matrix(x))>=0)
            assert x[linear_sum_assignment(-x)].sum()==matched
            yield dict(day=day,pair=sub[0]['pair'],stage=stage,links=x.sum(),
                       left=x.any(axis=1).sum(),right=x.any(axis=0).sum(),disjoint=matched)


rows = [r for day in dates for r in links(day)]
write('links',rows)
write('summary',list(summary(rows)))
