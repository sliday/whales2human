"""Daily pace triangles followed by tag context comparisons."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
from statistics import fmean
from random import Random
import sys
import numpy as np

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
from itertools import combinations, permutations
from statistics import median
from math import log
import csv

_,old,_ = run_path(str(exp/'caller-by-type/run.py'))['read'](root/'DominicaCodas.csv')
cells = defaultdict(lambda:defaultdict(list))
for (kind,n),calls in old.items():
    for c in calls:
        cells[c.unit,kind,n,c.day][c.name].append(round(1e7*fmean(c.gaps)))


def win(a,b):
    return int(a<b)+.5*int(a==b)


def triangle(minimum=1,randomize=False,detail=False,spaced=False):
    graph = defaultdict(list)
    result = []
    for key,group in sorted(cells.items()):
        unit,kind,n,day = key
        ids = sorted(i for i in group if len(group[i])>=minimum)
        if len(ids)<2:
            continue
        values = [median(group[i]) for i in ids]
        if randomize:
            rng.shuffle(values)
        v = dict(zip(ids,values))
        edges = graph[unit,kind,n]
        for x,y in combinations(ids,2):
            choices = []
            for t,i,j,u,w in edges:
                for s,k,l,q,r in edges:
                    if spaced and (ordinal(s)-ordinal(t)<2 or ordinal(day)-ordinal(s)<2):
                        continue
                    if t>=s:
                        continue
                    if j==k and {i,l}=={x,y}:
                        choices.append((s,t,j,i,l,u,r))
                    if l==i and {k,j}=={x,y}:
                        choices.append((s,t,i,k,j,q,w))
            if choices:
                s,t,b,a,c,h,f = max(choices,key=lambda z:(z[0],z[1],-int(z[2]),-int(z[3])))
                primary = win(v[a],v[c])
                direct = .5 if h==f else primary if h<f else 1-primary
                result.append((day,primary,direct))
                if detail:
                    print('edge',*key,t,s,a,b,c,primary,direct)
        edges.extend((day,i,j,v[i],v[j]) for i,j in permutations(ids,2) if v[i]<v[j])
    return result


def summary(rows):
    days = defaultdict(list)
    for d,*scores in rows:
        days[d].append(scores)
    means = [list(map(fmean,zip(*g))) for g in days.values()]
    return len(rows),len(days),list(map(sum,zip(*(s for d,*s in rows)))),list(map(fmean,zip(*means)))


main = triangle(detail=True)
print('cross',summary(main),'strict',summary(triangle(2)))
for day in sorted({r[0] for r in main}):
    print('omit',day,summary([r for r in main if r[0]!=day]))
rng = Random(1709)
null = []
for _ in range(999):
    m = summary(triangle(randomize=True))[-1]
    if m:
        null.append(m[0])
if null:
    print('null',len(null),fmean(null),np.quantile(null,[.025,.975]))
within = []
for key,group in sorted(cells.items()):
    for trio in combinations(sorted(i for i in group if len(group[i])>=2),3):
        train = sorted((median(group[i][::2]),i) for i in trio)
        if len({z for z,i in train})!=3:
            continue
        a,b,c = [i for z,i in train]
        hit = win(median(group[a][1::2]),median(group[c][1::2]))
        print('within',*key,a,b,c,hit)
        within.append((key[-1],hit))
print('split',summary(within))

from datetime import date

def ordinal(day):
    return date.fromisoformat(day).toordinal()


print('spaced',summary(triangle(spaced=True)))
history = {}
paired = []
for mode in ('odd','half'):
    strict = []
    for (unit,kind,n,day),group in sorted(cells.items()):
        batch = {}
        for i,g in group.items():
            if len(g)>=2:
                split = len(g)//2
                left,right = (g[::2],g[1::2]) if mode=='odd' else (g[:split],g[split:])
                batch[i] = median(left),median(right)
        for trio in combinations(sorted(batch),3):
            a,b,c = sorted(batch[i] for i in trio)
            if a[0]<b[0]<c[0]:
                strict.append((day,win(a[1],c[1]),int(a[1]<b[1]<c[1])))
        if mode=='odd':
            for i,j in combinations(sorted(batch),2):
                key = unit,kind,n,i,j
                if key in history:
                    target = win(batch[i][1],batch[j][1])
                    def credit(p):
                        return .5 if p==.5 else target if p==1 else 1-target
                    paired.append((day,credit(win(batch[i][0],batch[j][0])),credit(history[key])))
                    print('pair',*key,day,*paired[-1][1:])
                history[key] = win(median(group[i]),median(group[j]))
    print('strict',mode,summary(strict))
print('paired',summary(paired))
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
with roles.open(encoding='utf-8-sig') as stream:
    kind = {i:r['guy_coda_type'] for i,r in enumerate(csv.DictReader(stream),2)}


def context(cap=3,separate=False,detail=False,prior=False):
    result = defaultdict(list)
    for rec,block in sorted(data.items()):
        seq = sorted((x[0],i,a,x[-1],len(x)) for i,(a,x) in block.items())
        used = Counter()
        for j in range(len(seq)):
            for length in (3,4):
                rows = seq[j:j+length]
                if len(rows)!=length or any(not S//500<v[0]-u[0]<=8*S or
                        (separate and u[3]>=v[0]) for u,v in zip(rows,rows[1:])):
                    continue
                labels = [r[2] for r in rows]
                f = [r for r in rows if r[2]==1]
                if len({(kind[i],n) for _,i,_,_,n in f})!=1 or not kind[f[0][1]]:
                    continue
                gaps = [(e-s)/(n-1) for s,i,a,e,n in f]
                if length==4 and labels[0]>1 and labels[1]==labels[3]==1 and labels[2]>1:
                    test = 'change' if labels[0]!=labels[2] else 'repeat'
                    score = abs(log(gaps[1]/gaps[0]))
                elif labels==[1,1,1] or (length==4 and labels[0]==1 and labels[1]>1 and labels[2:]==[1,1]):
                    x,y,z = gaps
                    if 20*max(x,y)<21*min(x,y):
                        continue
                    test = 'after' if length==4 else 'alone'
                    score = win(abs(log(z/x)),abs(log(z/y)))
                else:
                    continue
                if prior:
                    previous = [(e-s)/(n-1) for s,i,a,e,n in seq if a==1 and e<f[0][0]
                                and kind[i]==kind[f[0][1]] and n==f[0][4]]
                    if len(previous)<2:
                        continue
                    baseline = median(previous)
                    if len(f)==2:
                        score = abs(log(gaps[-1]/baseline))
                    else:
                        if 20*max(y,baseline)<21*min(y,baseline):
                            continue
                        score = win(abs(log(z/baseline)),abs(log(z/y)))
                if used[test]<cap:
                    used[test]+=1
                    result[test].append((rec[2:6],score))
                    if detail:
                        print('window',test,rec,','.join(str(r[1]) for r in rows),score)
    return result


for caption,rows in [('main',context(detail=True)),('one',context(1)),('clean',context(separate=True)),('prior',context(prior=True))]:
    for key in ('change','repeat','after','alone'):
        print(caption,key,summary(rows[key]))
    for a,b in [('change','repeat'),('after','alone')]:
        def days(k):
            return {d:fmean(v for t,v in rows[k] if t==d) for d,_ in rows[k]}
        p,q = days(a),days(b)
        common = sorted(p.keys() & q.keys())
        gains = [p[d]-q[d] for d in common]
        print('delta',caption,a,common,gains,fmean(gains) if gains else None)
        if len(gains)>1:
            print('delete',caption,a,[fmean(gains[:j]+gains[j+1:]) for j in range(len(gains))])
