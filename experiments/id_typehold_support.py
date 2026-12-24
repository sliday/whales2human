"""Audit support for removing whole PCM components touching a query type."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.sparse.csgraph import connected_components


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


here = Path(__file__).resolve().parent
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
edges = read(Path(sys.argv[1]),'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
clip = np.array([int(r['clip']) for r in rows])
day,y,t = (np.array([r[k] for r in rows]) for k in ('day','label','type'))
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in edges:
    adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
_,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
assert all(len(set(day[block==b]))==1 for b in set(block))


def folds():
    for d in sorted(set(day)):
        eligible = {a for a in set(y) if len(set(day[y==a])-{d})>=2}
        q = np.flatnonzero((day==d)&np.isin(y,sorted(eligible)))
        if len(set(y[q]))<2:
            continue
        for omit in sorted(set(y[q])):
            train = (day!=d)&(y!=omit)
            cells = defaultdict(list)
            for b in sorted(set(block[train])):
                idx = train & (block==b)
                cells[next(iter(day[idx])),tuple(sorted(y[idx]))].append(b)
            for k in sorted(set(t[q])):
                sub = q[t[q]==k]
                touch = set(block[train & (t==k)])
                keep = train & ~np.isin(block,list(touch))
                reason = 'ok'
                if 'NOISE' in k:
                    reason = 'noise'
                elif set(y[keep])!=set(y[train]):
                    reason = 'lost_name'
                elif not touch:
                    reason = 'unseen'
                elif not any(0<len(touch.intersection(pool))<len(pool) for pool in cells.values()):
                    reason = 'no_swap'
                yield d,omit,k,sub,train,cells,touch,keep,reason


if __name__=='__main__':
    counts = Counter()
    for d,omit,k,sub,train,cells,touch,keep,reason in folds():
        for i in sub:
            counts[reason,k,'missing' if y[i]==omit else 'known']+=1
    print('status type query trials')
    for key,n in sorted(counts.items()):
        print(*key,n)
    for reason in sorted(set(k[0] for k in counts)):
        print(reason,*(sum(v for k,v in counts.items() if k[0]==reason and k[2]==s)
                       for s in ['missing','known']))
