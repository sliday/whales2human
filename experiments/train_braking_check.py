"""Recount the nominal issued cases from raw prefixes and original mtab rows."""
from bisect import bisect_left
from math import log
from pathlib import Path
from statistics import median, mean
import sys

import rdata

root = Path(sys.argv[1])
# After hash verification by train_braking.py. One-based S160W issue rows.
issued = [361,388,448,493,538,634,845,927,1008,1068,1181,1233,1279,
          1437,1465,1950,2041,2249]
tab = rdata.read_rda(root/'S160W/Supplementary_data.Rdata')['mtab']
tags = ['sw19_241a','sw19_241b']
a, b = [], []
with (root/'S429C/clall.txt').open() as f:
    next(f)
    for line in f:
        _, s, tag, _ = line.split()
        if tag.strip('"') in tags:
            j = tags.index(tag.strip('"'))
            (a,b)[j].append(float(s)+4230*j)
a.sort()
b.sort()


def candidates(x, y):
    pairs = set()
    for i in range(len(x)-4):
        for j in range(bisect_left(y,x[i]-3), min(len(y)-4,bisect_left(y,x[i]+3))):
            if all(x[p+1]-x[p] > .2 and
                   abs((x[p+1]-x[p])-(y[q+1]-y[q])) < .002
                   for p,q in zip(range(i,i+4),range(j,j+4))):
                pairs.update((x[i+h],y[j+h]) for h in range(5))
    groups = []
    for s,t in sorted(pairs):
        for g in reversed(groups):
            u,v = g[-1]
            if s-u <= 60 and abs((t-s)-(v-u)) < .02:
                g.append((s,t))
                break
        else:
            groups.append([(s,t)])
    for g in groups:
        if len(g) >= 12:
            yield g[:12]


def edge(x, t):
    i = bisect_left(x,t)
    return abs(log((t-x[i-1])/median(x[p+1]-x[p] for p in range(i,i+3))))


loss, cue = [], []
for n in issued:
    r = tab.iloc[n-1]
    j = tags.index(r.ind)
    cutoff = r.datetime - 1567036800 - 30765.4 - 10
    x,y = a[:bisect_left(a,cutoff)], b[:bisect_left(b,cutoff)]
    found = []
    for g in candidates(x,y):
        if max(g[-1]) <= cutoff-60:
            continue
        s,t = g[0]
        votes = [edge(x,s),edge(y,t)]
        if votes[j] > .2 and votes[1-j] < .1 and all(p[j]>p[1-j] for p in g):
            gaps = [v[j]-u[j] for u,v in zip(g,g[1:])]
            found.append(median(gaps[-3:]) < median(gaps[:3]))
    short, = found
    z = tab.depth_first
    v = abs(r.depth_first-z.iloc[n-2])
    actual = abs(z.iloc[n]-r.depth_first)
    loss.append(abs(actual-v))
    cue.append(abs(actual-v*(.75 if short else 1)))
    print(n, short, loss[-1]-cue[-1])
print(len(loss), mean(loss), mean(cue))
