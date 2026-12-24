"""Relative phase and tempo in local role pairs."""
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

from bisect import bisect_left, bisect_right
from itertools import accumulate

panels = []
for rec, block in sorted(data.items()):
    streams = defaultdict(list)
    for row, (role, clicks) in block.items():
        streams[role].append((clicks[0], row))
    if 1 in streams and 2 in streams:
        panels.append((rec, {a: sorted(v) for a,v in streams.items()}))


def phase(a,b,wide):
    # P is in ticks. Half and quarter ticks are exactly representable.
    for i in range(2,len(a)):
        x = a[i-2:i+1]
        if not all(S <= t-s <= 8*S for s,t in zip(x,x[1:])):
            continue
        for j in range(max(2,bisect_left(b,x[2]-4*S)),bisect_right(b,x[2]+4*S)):
            y = b[j-2:j+1]
            if not all(S <= t-s <= 8*S for s,t in zip(y,y[1:])):
                continue
            p = (x[1]-x[0]+y[1]-y[0])/2
            d,e,f = [v-u for u,v in zip(x,y)]
            old = (d+e)/2
            if (2*max(abs(d),abs(e),abs(f)) > p or 20*abs(d-e)>(3 if wide else 2)*p
                    or 20*abs(f-old)<(2 if wide else 3)*p):
                continue
            def valid(k):
                return all(h+k < len(z) and S <= z[h+k]-z[h+k-1] <= 8*S
                           for z,h in ((a,i),(b,j)))
            if any(h+1<len(z) and z[h+1]<=max(x[2],y[2]) for z,h in ((a,i),(b,j))):
                continue
            if not valid(1):
                yield i,j,None
                continue
            def result(k):
                lag = b[j+k]-a[i+k]
                u,v = abs(lag-old),abs(lag-f)
                return (int(u<v)+.5*int(u==v),int(10*u<=p),u/S,v/S)
            yield i,j,(*result(1),*(result(2)[:2] if valid(2) else (-1,-1)))


def shuffle(z):
    gaps = [v-u for u,v in zip(z,z[1:])]
    for i in range(1,len(gaps),2):
        if rng.randrange(2):
            gaps[i-1],gaps[i] = gaps[i],gaps[i-1]
    return list(accumulate(gaps,initial=z[0]))


def collect(mode, shift=0, randomize=False, detail=False):
    rows = []
    for rec,streams in panels:
        times = {r:[s+(shift if r==2 else 0) for s,_ in seq] for r,seq in streams.items()}
        if randomize:
            for r in (1,2):
                times[r] = shuffle(times[r])
        if mode != 'tempo':
            used = set()
            for i,j,res in phase(times[1],times[2],mode=='wide'):
                if detail:
                    print(mode[0].upper(),rec,streams[1][i][1],streams[2][j][1],*(res or [-1]))
                if res is not None:
                    ids = {(r,k) for r,h in [(1,i),(2,j)] for k in range(h-2,h+2)}
                    fresh = used.isdisjoint(ids)
                    if fresh:
                        used.update(ids)
                    rows.append((rec[2:6],*res,fresh))
        else:
            rows.extend(tempo(rec,streams,times,detail))
    return rows


def summarize(rows,mode):
    if mode != 'tempo':
        return [fmean(x[1] for x in rows) if rows else None]
    return contrasts(rows)


def run(mode):
    global rng
    rng = Random(1640)
    rows = collect(mode,detail=True)
    if mode != 'tempo':
        for label,subset in [('all',rows),('disjoint',[r for r in rows if r[-1]])]:
            later = [r for r in subset if r[5]>=0]
            print(label,len(subset),*[sum(r[i] for r in subset) for i in range(1,5)],
                  len(later),sum(r[5] for r in later),sum(r[6] for r in later))
    for day in ['all']+sorted({r[0] for r in rows}):
        group = [r for r in rows if day=='all' or r[0]==day]
        print(mode,day,len(group),summarize(group,mode),
              'omit',summarize([r for r in rows if r[0]!=day],mode))
        if mode=='tempo':
            print('counts',day,Counter(r[1:4] for r in group))
    for shift in (-2,2):
        test = collect(mode,shift*S//1000)
        print('shift',shift,len(test),summarize(test,mode))
    sims = [summarize(collect(mode,randomize=True),mode) for _ in range(499)]
    for col in zip(*sims):
        vals = [v for v in col if v is not None]
        if vals:
            print('shuffle',len(vals),fmean(vals),np.quantile(vals,[.025,.975]))




def tempo(rec,streams,times,detail):
    end = max(z[-1] for z in times.values())
    for role in (1,2):
        a,b = times[role],times[3-role]
        others = [t for r,z in times.items() if r>2 for t in z]
        for i in range(2,len(a)):
            t = a[i]
            j = bisect_right(b,t)-1
            if j<2 or not all(S<=z[k]-z[k-1]<=8*S
                              for z,h in ((a,i),(b,j)) for k in (h,h-1)):
                continue
            pa,pb = (t-a[i-2])/2,(b[j]-b[j-2])/2
            age = 4*(t-b[j])
            if not 3*pb<=age<=12*pb:
                continue
            label = 'ordinary' if age<5*pb else 'late' if age<7*pb else 'silent'
            if 10*(end-t)<11*pa:
                if detail:
                    print('excluded',rec,streams[role][i][1],label)
                continue
            gap = a[i+1]-t if i+1<len(a) else float('inf')
            slow,fast = int(10*gap>11*pa),int(10*gap<9*pa)
            quiet = int(not any(b[j]<v<=t for v in others))
            trio = int(any(t-8*S<=v<=t for v in others))
            if detail:
                print('T',rec,streams[role][i][1],streams[3-role][j][1],label,slow,fast,quiet,trio)
            yield rec[2:6],label,slow,fast,quiet,trio,streams[role][i][1]


def contrasts(rows):
    out = []
    for index,label in [(2,'late'),(3,'silent')]:
        x,y = [[r[index] for r in rows if r[1]==key] for key in (label,'ordinary')]
        out.append(fmean(x)-fmean(y) if x and y else None)
    return out


def match():
    from math import log
    for label,idx in [('late',2),('silent',3)]:
        counts = Counter()
        for rec,streams in panels:
            times = {r:[s for s,_ in seq] for r,seq in streams.items()}
            history = {}
            for role in (1,2):
                seq = streams[role]
                for i in range(2,len(seq)):
                    history[seq[i][1]] = (role,seq[i][0]-seq[i-1][0],seq[i-1][0]-seq[i-2][0])
            rows = list(tempo(rec,streams,times,False))
            edges = []
            for x in rows:
                if x[1]!=label:
                    continue
                for y in rows:
                    if y[1]!='ordinary':
                        continue
                    a,u,v = history[x[-1]]
                    b,s,t = history[y[-1]]
                    if a==b and all(5*max(p,q)<=6*min(p,q) for p,q in [(u,s),(v,t)]):
                        edges.append((abs(log(u/s))+abs(log(v/t)),x[-1],y[-1],x[idx],y[idx]))
            used = set()
            for _,i,j,x,y in sorted(edges):
                if i not in used and j not in used:
                    used.update([i,j])
                    counts[x,y]+=1
                    print('match',label,rec,i,j,x,y)
        print('matched',label,counts)


run('phase')
run('wide')
run('tempo')
for name,subset in [('quiet',[r for r in collect('tempo') if r[4]]),
                    ('trio',[r for r in collect('tempo') if r[4] and r[5]])]:
    print(name,Counter(r[1:4] for r in subset),contrasts(subset))


match()
