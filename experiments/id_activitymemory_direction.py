"""Post hoc common-support temporal diagnostics. Future audio is a control only."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
if sha256(path.read_bytes()).hexdigest()!='db031cb4380f7a472bfa0e005022460d07cc01749731e062b53857ecb8ba97d2':
    raise ValueError('Expected #2266 decision CSV')
with path.open() as f:
    data = list(csv.DictReader(f))

lookup = {(r['panel'],r['file'],int(r['second'])):r for r in data}
rows = []
for (panel,file,t),r in lookup.items():
    if t<4 or (panel,file,t+2) not in lookup:
        continue
    rows.append(dict(panel=panel,file=file,day=r['day'],second=t,count=int(r['count']),
                     y=int(r['present']),**{key:float(lookup[panel,file,t+dt]['gap'])
                     for key,dt in [('current',0),('past2',-2),('future2',2),('past4',-4)]}))

models = ['current','past2','future2','past4']


def design(rows,model):
    keys = ['current'] if model=='current' else ['current',model]
    return np.array([[r[k] for k in keys] for r in rows])


def predict(train,test,model):
    x = design(train,model)
    mu,sd = x.mean(axis=0),x.std(axis=0)
    sd[sd==0] = 1
    z = np.column_stack([np.ones(len(x)),(x-mu)/sd])
    y = np.array([r['y'] for r in train])

    def loss(b):
        h = z@b
        return np.logaddexp(0,h).sum()-y@h+.5*b[1:]@b[1:], z.T@(expit(h)-y)+np.r_[0,b[1:]]

    result = minimize(loss,np.zeros(z.shape[1]),method='BFGS',jac=True,tol=1e-8)
    assert abs(result.jac).max()<1e-5
    b = result.x
    print(train[0]['panel'],model,b)
    return expit(b[0]+((design(test,model)-mu)/sd)@b[1:])


def summarize(test):
    groups = [('all','',test,None),('dense','',[r for r in test if r['count']>12],None)]
    for attr in ('file','day'):
        groups.append(('equal_'+attr,'',test,attr))
        for key in sorted({r[attr] for r in test}):
            groups.append((attr,key,[r for r in test if r[attr]==key],None))
            if attr=='day':
                groups.append(('drop_day',key,[r for r in test if r[attr]!=key],None))
    for scope,key,subset,attr in groups:
        w = np.ones(len(subset))
        if attr:
            freq = Counter(r[attr] for r in subset)
            w = np.array([1/freq[r[attr]] for r in subset])
        y = np.array([r['y'] for r in subset],bool)
        for model in models:
            p = np.array([r['p_'+model] for r in subset])
            call = p>=.5
            yield dict(panel=subset[0]['panel'],scope=scope,key=key,model=model,n=len(subset),
                       positives=y.sum(),hits=call[y].sum(),unmarked=call[~y].sum(),
                       sensitivity=np.average(call[y],weights=w[y]) if y.any() else '',
                       unmarked_rate=np.average(call[~y],weights=w[~y]) if (~y).any() else '',
                       brier=np.average((p-y)**2,weights=w))


summary = []
for panel in ['Remote','S04']:
    train = [r for r in rows if r['panel']!=panel]
    test = [r for r in rows if r['panel']==panel]
    for model in models:
        for r,p in zip(test,predict(train,test,model),strict=True):
            r['p_'+model] = p
    summary.extend(summarize(test))

for name,items in [('decisions',rows),('summary',summary)]:
    with (here/f'id-activitymemory-direction-{name}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=items[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(items)
