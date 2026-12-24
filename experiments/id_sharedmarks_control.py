"""Measure reference attrition with fixed numbers kept per label and date."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import runpy

import numpy as np

with redirect_stdout(io.StringIO()):
    ref = runpy.run_path(str(Path(__file__).with_name('id_sharedmarks_refit.py')))
g,ok,y,day,folds = (ref[k] for k in ('g','ok','y','day','folds'))
cells = []
for a,t in sorted(set(zip(y,day))):
    ids = np.flatnonzero((y==a)&(day==t))
    cells.append((ids,ok[ids].sum()))


def measure(keep):
    out = []
    pos = 0
    for d,q in folds.items():
        masks = [(a,) for a in sorted(set(y[q]))]+[('5560','5561')]
        for omit in masks:
            train = (day!=d)&~np.isin(y,omit)&keep
            pred = g['predict'](train,q,True)
            for i,result in zip(q,pred):
                row = ref['data'][pos]
                assert row['clip']==g['clip'][i] and row['omit']=='+'.join(omit)
                out.append(dict(row,draw=result))
                pos += 1
    assert len(out)==len(ref['data'])
    result = []
    for pair in (False,True):
        for all_rows in (True,False):
            group = [r for r in out if ('+' in r['omit'])==pair
                     and (all_rows or not r['flagged'])]
            counts,a = ref['rates'](group,'draw')
            result.append([*(100*a),*counts[-3:]])
    return np.array(result)


def random_set(rng):
    keys = rng.random(len(y))
    take = np.zeros(len(y),dtype=bool)
    for ids,n in cells:
        take[ids[np.argsort(keys[ids],kind='stable')[:n]]] = True
    return take


obs = measure(ok)
rng = np.random.default_rng(2144)
draws = np.array([measure(random_set(rng)) for _ in range(199)])
print('percentages false correct_coverage precision and raw false hits wrong')
for j,label in enumerate(('one all','one unflagged','pair all','pair unflagged')):
    print(label,'false >= observed',sum(draws[:,j,0]>=obs[j,0]))
    print('observed',np.round(obs[j],3))
    for q in (.025,.5,.975):
        print(q,np.round(np.quantile(draws[:,j],q,axis=0),3))
