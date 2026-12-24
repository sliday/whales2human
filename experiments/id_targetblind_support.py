"""Test component and pair support for four independent reference models."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.sparse.csgraph import connected_components

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))
edges = read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
clip = np.array([int(r['clip']) for r in rows])
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in edges:
    adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
n,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
assert all(len(set(day[block==b]))==1 for b in set(block))
mixed = {b for b in set(block) if len(set(y[block==b]))>1}
unmixed = ~np.isin(block,list(mixed))


def folds(purge):
    for d in sorted(set(day)):
        eligible = {a for a in set(y) if len(set(day[y==a])-{d})>=2}
        q = np.flatnonzero((day==d)&np.isin(y,sorted(eligible)))
        if len(set(y[q]))<2:
            continue
        for omit in sorted(set(y[q])):
            train = (day!=d)&(y!=omit)
            held = q[unmixed[q]] if purge else q
            if purge:
                train &= unmixed
            names = sorted(set(y[train]))
            unsupported = []
            for target in names:
                rem = train & (y!=target)
                if len(set(y[rem]))<2 or not any(len(set(day[rem&(y==k)]))>=2 for k in set(y[rem])):
                    unsupported.append(target)
            yield d,omit,held,train,names,unsupported


if __name__=='__main__':
    print('mixed components',len(mixed),'mixed clips',sum(~unmixed))
    for purge in [False,True]:
        print('purge',purge)
        n = m = 0
        for d,omit,q,tr,names,bad in folds(purge):
            print(d,omit,len(q),int((y[q]==omit).sum()),tr.sum(),len(names),len(bad))
            if len(names)==4 and not bad:
                n += len(q)
                m += int((y[q]==omit).sum())
        print('supported missing/known',m,n-m)
