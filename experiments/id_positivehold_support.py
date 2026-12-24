"""Audit training cells and query opportunities before score comparisons."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
clip = np.array([int(r['clip']) for r in rows])
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))


def folds():
    for d in sorted(set(day)):
        eligible = {a for a in set(y) if len(set(day[y==a])-{d})>=2}
        q = np.flatnonzero((day==d)&np.isin(y,sorted(eligible)))
        if len(set(y[q]))<2:
            continue
        for omit in sorted(set(y[q])):
            train = (day!=d)&(y!=omit)
            labels = y[train]
            dates = day[train]
            i,j = np.triu_indices(len(labels),1)
            positive = (dates[i]!=dates[j])&(labels[i]==labels[j])
            counts = Counter(labels[i[positive]])
            assert len(counts)>1 and ((dates[i]!=dates[j])&(labels[i]!=labels[j])).any()
            yield d,omit,q,train,counts


if __name__=='__main__':
    print('target folds pairs_min pairs_max own_trials own_clips own_dates other_trials missing_trials')
    for target in sorted(set(y)):
        cases = [(d,omit,q,c[target]) for d,omit,q,_,c in folds() if c[target]]
        own = [i for d,omit,q,n in cases for i in q if y[i]==target]
        print(target,len(cases),min(c[3] for c in cases),max(c[3] for c in cases),
              len(own),len(set(own)),len(set(day[own])),
              sum(y[i] not in (omit,target) for d,omit,q,n in cases for i in q),
              sum(y[i]==omit for d,omit,q,n in cases for i in q))
