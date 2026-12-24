"""Relative pace in successive annotated pairs."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
from statistics import fmean
from random import Random
import sys
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
tag = run_path(str(exp/'onset-order/score.py'))
audit = run_path(str(exp/'half-second/sections.py'))
roles = root/'roles.csv'
data = tag['read'](roles,tag['DEV'],collapse_zeros=True,retagged=True)
meta = audit['rows'](roles,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
original = audit['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
keys = audit['crosswalk'](meta,original)
for i,event in data.pop('sw061b00').items():
    data.setdefault('sw061b00_'+keys[i],{})[i] = event
for rec in ('sw061b002_14375','sw085a001_1109','sw085a002_9376'):
    del data[rec]
S = tag['MS']*1000

import csv
from math import log
from statistics import median

with roles.open(encoding='utf-8-sig') as stream:
    kind = {i:r['guy_coda_type'] for i,r in enumerate(csv.DictReader(stream),2)}
pool, groups = defaultdict(list), defaultdict(list)
for rec,block in sorted(data.items()):
    for i,(a,x) in block.items():
        key = kind[i],len(x)
        pool[key].append((rec[2:6],i,(x[-1]-x[0])/(len(x)-1)))
        groups[rec,a,key].append(i)
value = {}
for rows in pool.values():
    for day in sorted({d for d,i,z in rows}):
        train = [z for d,i,z in rows if d!=day]
        if len(train)>=10:
            base = median(train)
            value.update({i:log(z/base) for d,i,z in rows if d==day})
moves = [g for g in groups.values() if len(g)>1 and g[0] in value]
mobile = {i for g in moves for i in g}


def windows(offset=0,separate=False):
    for rec,block in sorted(data.items()):
        seq = sorted(block,key=lambda i:(block[i][1][0],i))
        pairs = []
        for j in range(offset,len(seq)-1,2):
            i,k = seq[j:j+2]
            a,x = block[i]
            b,y = block[k]
            if (i not in value or k not in value or {a,b}!={1,2}
                    or not S//500<y[0]-x[0]<=8*S or (separate and x[-1]>=y[0])):
                pairs.append(None)
                continue
            pairs.append((x[0],y[0],max(x[-1],y[-1]),(i,k) if a==1 else (k,i)))
        for j,p in enumerate(pairs):
            if not p:
                continue
            run = [p[3]]
            for q in pairs[j+1:j+5]:
                if not q or p[2]>=q[0] or q[0]-p[1]>8*S:
                    break
                run.append(q[3])
                p=q
            if len(run)>1:
                yield rec,run


def score(panel,v,cap=3,details=False):
    used = Counter()
    out = defaultdict(list)
    for rec,run in panel:
        def add(test,n,*scores):
            used[rec,test]+=1
            if used[rec,test]<=cap:
                ids = [i for pair in run[:n] for i in pair]
                out[test].append((rec[2:6],scores))
                if details:
                    print('case',test,rec,','.join(map(str,ids)),sum(i in mobile for i in ids),*scores)
        a,b = run[:2]
        x,y = [v[k]-v[i] for i,k in (a,b)]
        change = any(kind[i]!=kind[j] for i,j in zip(a,b))
        add('switch' if change else 'same',2,abs(y-x),abs(y),abs(y-x/2),
            int(x*y>0)+.5*int(x*y==0))
        if len(run)<3:
            continue
        i,k = run[2]
        z = v[k]-v[i]
        if x*y<0 and min(abs(x),abs(y))>log(1.02):
            add('swap',3,int(y*z>0)+.5*int(z==0))
        for r in (0,1):
            d = v[b[r]]-v[a[r]]
            if abs(d)<log(1.10) or abs(v[b[1-r]]-v[a[1-r]])>log(1.05):
                continue
            def follows(pair):
                return all((v[j]-v[i])*(1 if d>0 else -1)>=log(1.10) for i,j in zip(a,pair))
            add('move',3,int(follows(run[2])),r+1)
            if len(run)==5:
                add('delay',5,next((h for h,p in enumerate(run[2:],1) if follows(p)),0))
    return out


def means(rows):
    byday = defaultdict(list)
    for day,s in rows:
        byday[day].append(s)
    return [list(map(fmean,zip(*g))) for g in byday.values()]


def metric(key,rows):
    if not rows:
        return None
    s = list(map(fmean,zip(*means(rows))))
    return 1-s[0]/s[1] if key in ('switch','same') else s[0]


basepanel = list(windows())
for label,panel,cap in [('main',basepanel,3),('one',basepanel,1),
                        ('offset',list(windows(1)),3),('separate',list(windows(0,True)),3)]:
    results = score(panel,value,cap,label=='main')
    for key,rows in results.items():
        print(label,key,len(rows),len(means(rows)),metric(key,rows))
        if label=='main':
            print('summary',key,list(map(fmean,zip(*means(rows)))),list(map(sum,zip(*(s for d,s in rows)))))
            if key=='delay':
                print('lags',Counter(s[0] for d,s in rows))
            for day in sorted({d for d,s in rows}):
                subset = [(d,s) for d,s in rows if d==day]
                print('day',key,day,len(subset),metric(key,subset),
                      metric(key,[(d,s) for d,s in rows if d!=day]))

rng = Random(1701)
stats = defaultdict(list)
for _ in range(499):
    v = value.copy()
    for group in moves:
        v.update(zip(group,rng.sample([value[i] for i in group],len(group))))
    for key,rows in score(basepanel,v).items():
        stats[key].append(metric(key,rows))
for key,vals in stats.items():
    print('shuffle',key,len(vals),fmean(vals),np.quantile(vals,[.025,.975]))

for line in (0,1):
    for key,rows in score(list(windows(line)),value).items():
        if key in ('same','switch'):
            print('rank',line,key,len(rows),sum(s[3] for d,s in rows))

def diagnostic():
    both = list(windows())+list(windows(1))
    def start(i):
        return data[rec][i][1][0]
    both.sort(key=lambda item:(item[0],min(data[item[0]][i][1][0] for i in item[1][0])))
    results,seen = defaultdict(list),defaultdict(set)
    counts = Counter()
    for rec,run in both:
        def ratio(pair):
            return value[pair[1]]-value[pair[0]]
        a,b = run[:2]
        x,y = ratio(a),ratio(b)
        ids = a+b
        def add(name,*scores):
            if counts[rec,name]>=3:
                return
            counts[rec,name]+=1
            results[name].append((rec[2:6],scores))
            print('diag',name,rec,','.join(map(str,ids)),*scores)
        if any(kind[i]!=kind[j] for i,j in zip(a,b)):
            add('changed',abs(y-x),abs(y),int(x*y>0))
            continue
        add('pooled',abs(y-x),abs(y),int(x*y>0))
        if not seen[rec].intersection(ids):
            add('disjoint',abs(y-x),abs(y),int(x*y>0))
            seen[rec].update(ids)
        if len({(kind[i],len(data[rec][i][1])) for i in ids})==1:
            add('identical',abs(y-x),abs(y),int(x*y>0))
        if (start(a[0])-start(a[1]))*(start(b[0])-start(b[1]))<0:
            add('order',abs(y-x),abs(y+x),int(x*y>0))
        past = [[value[i] for i,(r,z) in data[rec].items()
                 if r==role and i in value and z[-1]<min(map(start,a))] for role in (1,2)]
        if min(map(len,past))>=2:
            prior = median(past[1])-median(past[0])
            add('history',abs(y-x),abs(y-prior),int(x*y>0))
        if len(run)>2 and all(kind[i]==kind[j] for i,j in zip(b,run[2])):
            c = run[2]
            # Compare both directions of staggered alignment to the two aligned transitions.
            da,db = [value[j]-value[i] for i,j in zip(a,b)]
            ea,eb = [value[j]-value[i] for i,j in zip(b,c)]
            add('stagger', (abs(db-da)+abs(eb-ea))/2,(abs(db-ea)+abs(eb-da))/2)
    for name,rows in results.items():
        print('test',name,len(rows),len(means(rows)),list(map(fmean,zip(*means(rows)))),
              list(map(sum,zip(*(s for _,s in rows)))))


    return results["stagger"]

from itertools import product

bydate = defaultdict(list)
for day,(aligned,staggered) in diagnostic():
    bydate[day].append(staggered-aligned)
gains = []
for day,values in sorted(bydate.items()):
    gains.append(fmean(values))
    print('alignment',day,len(values),gains[-1])
null = [fmean(v*s for v,s in zip(gains,signs)) for signs in product([-1,1],repeat=len(gains))]
print('date-swaps',len(null),sum(x>=fmean(gains) for x in null))
for key,rows in score(list(windows(1)),value).items():
    if key in ('swap','move','delay'):
        print('offset-count',key,Counter(s[0] for d,s in rows))
