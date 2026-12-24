"""Chronological outer and nested pseudo-absence support, without acoustic scores."""
from collections import Counter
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
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in edges:
    adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
_,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
assert all(len(set(day[block==b]))==1 for b in set(block))


def usable(mask):
    return len(set(y[mask]))>=2 and any(len(set(day[mask & (y==k)]))>=2 for k in set(y[mask]))


def folds():
    for d in sorted(set(day)):
        past = day<d
        current = day==d
        for omit in ['none']+sorted(set(y[current])&set(y[past])):
            train = past & ~np.isin(block,block[past & (y==omit)])
            assert omit not in y[train]
            if not usable(train):
                continue
            pseudo = []
            for t in sorted(set(day[train])):
                prior = train & (day<t)
                for k in sorted(set(y[prior]) & set(y[train & (day==t)])):
                    fit = prior & ~np.isin(block,block[prior & (y==k)])
                    if usable(fit):
                        test = np.flatnonzero(train & (day==t) & (y==k))
                        pseudo.append((fit,test))
            yield d,omit,train,np.flatnonzero(current),pseudo


if __name__=='__main__':
    print('date omit past enrolled absent calibration_clips blocks dates names')
    for d,omit,tr,q,ps in folds():
        ix = np.array([i for _,a in ps for i in a],int)
        known = np.isin(y[q],y[tr])
        print(d,omit,tr.sum(),known.sum(),(~known).sum(),len(ix),
              len(set(block[ix])),len(set(day[ix])),len(set(y[ix])))
