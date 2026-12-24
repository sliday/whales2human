"""Exact expected ranking under equal reference counts for fixed audio winners."""
from collections import defaultdict, Counter
from itertools import product
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import id_blockreject as br

def write(label,rows):
    with (here/f'id-audiosize-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

features,x = br.inputs(Path(sys.argv[1]))
meta = br.read(Path(sys.argv[2]),'9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
from sklearn.preprocessing import StandardScaler

from itertools import combinations
from math import comb
from fractions import Fraction
from bisect import bisect_right

def strict_shared(a,b,k):
    total = 0
    blocked = set()
    for i in sorted(range(len(a)),key=a.__getitem__):
        blocked.add(i)
        if b[i]>a[i]:
            total += comb(sum(j not in blocked and v>a[i] for j,v in enumerate(b)),k-1)
    return total


def strict_separate(a,b,k):
    x,y = sorted(a),sorted(b)
    return sum(comb(len(x)-i-1,k-1)*comb(len(y)-bisect_right(y,v),k)
               for i,v in enumerate(x[:len(x)-k+1]))


def expected(a,b,k,shared):
    if shared:
        assert len(a)==len(b)
    denominator = comb(len(a),k)*(1 if shared else comb(len(b),k))
    strict = strict_shared if shared else strict_separate
    wins,loss = strict(a,b,k),strict(b,a,k)
    assert wins+loss<=denominator
    return Fraction(denominator+wins-loss,2*denominator)


def credit(a,b):
    return int(a>b)+.5*int(a==b)


for a,b in [([1,1,3,4],[1,2,2,3]),([4,3,2,1],[1,4,0,9]),([1,1,1],[1,1,1]),([0,2,4],[4,2,1,1])]:
    for k in range(1,min(len(a),len(b))+1):
        for shared in (False,True):
            if shared and len(a)!=len(b):
                continue
            values = [credit(-min(a[i] for i in u),-min(b[j] for j in v))
                      for u,v in product(combinations(range(len(a)),k),combinations(range(len(b)),k))
                      if not shared or u==v]
            assert float(expected(a,b,k,shared))==mean(values)

prior = br.read(Path(sys.argv[3]),'617ba50364b3ef16d556bdc5be8765dad3ebd20bd733a8ae8d179bdd9d8c14c4')
assert len(prior)==1084
assert all(r['clip']==v['clip'] for r,v in zip(meta,features,strict=True))
day = np.array([r['day'] for r in meta])
label = np.array([r['label'] for r in meta])
block = np.array([r['component'] for r in meta])
mixed = np.array([r['mixed']=='1' for r in meta])
index = {v['clip']:i for i,v in enumerate(meta)}
batches = defaultdict(list)
for r in prior:
    batches[r['day'],r['omit'],r['arm'],r['method']].append(r)
panels = defaultdict(list)
support = []
for (d,omit,arm,method),batch in batches.items():
    train = (day<d)&(label!=omit)
    if arm=='purge':
        train &= ~np.isin(block,block[(day<d)&(label==omit)])
    data = x if method=='full' else x[:,10:]
    z = StandardScaler().fit(data[train]).transform(data)
    for gallery in ('all','clean'):
        pool = train if gallery=='all' else train & ~mixed
        refs = {w:np.flatnonzero(pool&(label==w)) for w in sorted(set(label[train]))}
        k = min(map(len,refs.values()))
        support.append(dict(day=d,omit=omit,arm=arm,method=method,gallery=gallery,k=k,
                            counts=' '.join(f'{w}={len(v)}' for w,v in refs.items())))
        if not k:
            continue
        def distances(r):
            arr = np.linalg.norm(z[refs[r['winner']]]-z[index[r['clip']]],axis=1).tolist()
            if gallery=='all':
                assert abs(min(arr)+float(r['near']))<1e-10
            return arr
        dist = {r['clip']:distances(r) for r in batch}
        cache = {}
        for target in ('known','correct'):
            for r,s in product(batch,repeat=2):
                if r[target]!='1' or s[target]!='0':
                    continue
                a,b = r['clip'],s['clip']
                same = r['winner']==s['winner']
                if (a,b) not in cache:
                    left,right = dist[a],dist[b]
                    cache[a,b] = dict(prob=credit(float(r['prob']),float(s['prob'])),
                                      logit=credit(float(r['logit']),float(s['logit'])),
                                      size=credit(len(left),len(right)),near=credit(-min(left),-min(right)),
                                      equal=float(expected(left,right,k,same)))
                mix = ('clean','discordant','mixed')[int(mixed[index[a]])+int(mixed[index[b]])]
                panels[target,arm,method,gallery].append(dict(day=d,omit=omit,clips=(a,b),
                    labels=(r['label'],s['label']),winners=(r['winner'],s['winner']),
                    group='same' if same else 'different',mix=mix,**cache[a,b]))
write('support',support)
summary = []
for (target,arm,method,gallery),pairs in sorted(panels.items()):
    cuts = [('all','all')]+[('mix',v) for v in ('mixed','discordant','clean')]
    for f in ('day','omit','labels','winners'):
        vals = sorted({v for r in pairs for v in (r[f] if isinstance(r[f],tuple) else (r[f],))})
        cuts.extend([('drop_'+f,v) for v in vals])
        if f=='day':
            cuts.extend([('day',v) for v in vals])
    for group in ('all','same','different'):
        for cut,value in cuts:
            sub = []
            for r in pairs:
                if group!='all' and r['group']!=group:
                    continue
                if cut.startswith('drop_'):
                    q = r[cut[5:]]
                    if value in (q if isinstance(q,tuple) else (q,)):
                        continue
                elif cut!='all' and r[cut]!=value:
                    continue
                sub.append(r)
            daily = defaultdict(lambda:defaultdict(list))
            for r in sub:
                daily[r['day']][r['omit']].append(r)
            rec = dict(target=target,arm=arm,method=method,gallery=gallery,group=group,cut=cut,value=value,
                days=len(daily),masks=sum(map(len,daily.values())),pairs=len(sub),
                clips=len({v for r in sub for v in r['clips']}))
            for key in ('prob','logit','size','near','equal'):
                rec[key]=mean(mean(mean(v[key] for v in cell) for cell in f.values())
                              for f in daily.values()) if daily else ''
            summary.append(rec)
write('summary',summary)
for v in summary:
    if v['gallery']=='all' and v['group']!='different' and v['cut']=='all':
        rows = [r for r in summary if all(r[k]==v[k] for k in ('target','arm','method','gallery','group'))
                and r['cut'].startswith('drop_') and r['days']>=3]
        print(v['target'],v['arm'],v['method'],v['group'],'omissions',len(rows),
              *[min((round(r['equal']-r[k],5),r['cut'],r['value']) for r in rows) if rows else 'NA' for k in ('prob','size')])
