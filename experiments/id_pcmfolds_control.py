"""Refit after name/date matched reference thinning for the 5560+5561 mask."""
from collections import Counter
from contextlib import redirect_stdout
import io
from math import comb,prod
from pathlib import Path
import runpy

import numpy as np

with redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(Path(__file__).with_name('id_pcmfolds.py')))
y,day,block,folds = (g[k] for k in ('y','day','block','folds'))
hidden = np.isin(y,['5560','5561'])
eligible = ~hidden
purge = eligible & ~np.isin(block,block[hidden])
cells = []
for a,t in sorted(set(zip(y[eligible],day[eligible]))):
    ids = np.flatnonzero((y==a)&(day==t))
    n = purge[ids].sum()
    print(a,t,'available kept',len(ids),n)
    cells.append((ids,n))
print('possible joint subsets',prod(comb(len(ids),n) for ids,n in cells))
q = np.concatenate(list(folds.values()))
m = hidden[q]
count = Counter(zip(block[q],m))
w = np.array([1/count[k] for k in zip(block[q],m)])


def metrics(keep):
    out = np.concatenate([g['predict'](keep&(day!=d),idx,True) for d,idx in folds.items()])
    hit = out==y[q]
    issued = out!=''
    return np.array([w[m&issued].sum()/w[m].sum(), w[hit].sum()/w[~m].sum(),
                     w[hit].sum()/w[(~m)&issued].sum(), (m&(out=='5130')).sum(),
                     (m&issued).sum(),hit.sum()])


def random_set(rng):
    keys = rng.random(len(y))
    take = np.zeros(len(y),dtype=bool)
    for ids,n in cells:
        take[ids[np.argsort(keys[ids],kind='stable')[:n]]] = True
    return take


print('block false coverage precision then raw masked_5130 masked_named hits')
print('all',metrics(eligible))
obs = metrics(purge)
print('purged',obs)
rng = np.random.default_rng(2141)
draws = np.array([metrics(random_set(rng)) for _ in range(199)])
for qtile in [0,.025,.5,.975,1]:
    print(qtile,np.quantile(draws,qtile,axis=0))
print('ties or beats on both',sum((draws[:,0]<=obs[0])&(draws[:,1]>=obs[1])))
