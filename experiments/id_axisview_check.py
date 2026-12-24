"""Partial correlations via within-group demeaning and inverse covariance."""
from collections import defaultdict
from pathlib import Path
import csv
import numpy as np

with Path(__file__).with_name('id-axisview-pairs.csv').open() as f:
    data = sorted(csv.DictReader(f),key=lambda r:(float(r['onset']),int(r['line'])))


def recount(rows):
    x = np.array([[float(r[k]) for k in ('lag','angle','change','level','dt')] for r in rows])
    x[:,4] = np.log(x[:,4])
    indices = defaultdict(list)
    for i,r in enumerate(rows):
        indices[r['cluster'],r['role']].append(i)
    for g in indices.values():
        x[g] -= x[g].mean(axis=0)
    precision = np.linalg.inv(x.T@x)
    r = -precision[:2,2]/np.sqrt(precision.diagonal()[:2]*precision[2,2])
    print(len(rows),*np.round(r,6))
    shifts = [tuple(k*len(g)//100 for g in indices.values()) for k in range(1,100)]
    print('unique shifts',len(set(shifts)),'identity',sum(not any(s) for s in shifts))


for mode in ('main','reverse','wide'):
    sample = [r for r in data if r['mode']==mode]
    print(mode,'n lag angle')
    recount(sample)
    seen = set()
    subset = []
    for r in sample:
        pair = {r['prior'],r['line']}
        if seen.isdisjoint(pair):
            subset.append(r)
            seen.update(pair)
    print('disjoint')
    recount(subset)
