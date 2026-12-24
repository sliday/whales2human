"""Transfer a single acoustic lag and evaluate its within-file permutation expectation."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit



here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
if sha256(path.read_bytes()).hexdigest()!='db031cb4380f7a472bfa0e005022460d07cc01749731e062b53857ecb8ba97d2':
    raise ValueError('Expected #2266 decision CSV')
with path.open() as f:
    data = list(csv.DictReader(f))


lookup = {(r['panel'],r['file'],int(r['second'])):r for r in data}
assert len(lookup)==len(data)==7414
data = [r for r in data if int(r['second'])>=2]


def earlier(r,k):
    return lookup[r['panel'],r['file'],int(r['second'])-k]


def column(name,kind=float):
    return np.array([r[name] for r in data],dtype=kind)


panel = column('panel',str)
day = column('day',str)
file = column('file',str)
gap = column('gap')
lag = np.array([float(earlier(r,2)['gap']) for r in data])
assert Counter(panel)=={'Remote':3636,'S04':3658}
assert len(np.unique(file))==60
target = column('present',int)
count = column('count',int)
clipped = column('clip',int)

def fit(features,train):
    x = features[train]
    mu,sd = x.mean(axis=0),x.std(axis=0)
    sd[sd==0] = 1
    z = np.column_stack([np.ones(len(x)),(x-mu)/sd])
    penalty = np.eye(z.shape[1])
    penalty[0,0] = 0.
    beta = np.zeros(z.shape[1])
    for _ in range(50):
        p = expit(z@beta)
        gradient = z.T@(p-target[train])+penalty@beta
        if abs(gradient).max()<1e-9:
            break
        hessian = z.T@((p*(1-p))[:,None]*z)+penalty
        beta -= np.linalg.solve(hessian,gradient)
    assert abs(gradient).max()<1e-9
    return lambda v:expit(beta[0]+((v-mu)/sd)@beta[1:])



models = ['prior','current','lagged','permuted']
prob = {m:np.zeros(len(data)) for m in models}
loss = {m:np.zeros(len(data)) for m in models}
alert = {m:np.zeros(len(data)) for m in models}
for name in ['Remote','S04']:
    test = panel==name
    train = ~test
    prob['prior'][test] = target[train].mean()
    prob['current'][test] = fit(gap[:,None],train)(gap[test,None])
    x = np.c_[gap,lag]
    model = fit(x,train)
    prob['lagged'][test] = model(x[test])
    for f in np.unique(file[test]):
        idx = file==f
        n = idx.sum()
        # A uniformly permuted column gives each row each file value equally often.
        a = np.repeat(gap[idx],n)
        b = np.tile(lag[idx],n)
        q = model(np.c_[a,b]).reshape(n,n)
        assert np.allclose(q.diagonal(),prob['lagged'][idx],atol=1e-12,rtol=0)
        prob['permuted'][idx] = q.mean(axis=1)
        loss['permuted'][idx] = ((q-target[idx,None])**2).mean(axis=1)
        alert['permuted'][idx] = (q>=.5).mean(axis=1)
for m in models[:-1]:
    loss[m] = (prob[m]-target)**2
    alert[m] = (prob[m]>=.5).astype(float)
previous = np.array([int(earlier(r,1)['present']) for r in data])

def save(kind,rows):
    with (here/f'id-activitymemory-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def scores():
    for name in ['Remote','S04']:
        sub = panel==name
        groups = [('all','',sub,None)]
        for attr,values in [('file',file),('day',day)]:
            groups.append(('equal_'+attr,'',sub,values))
            for val in sorted(set(values[sub])):
                groups.append((attr,val,sub&(values==val),None))
                if attr=='day':
                    groups.append(('drop_day',val,sub&(values!=val),None))
        for key,condition in [('dense',count>12),('clipped',clipped==1),('unclipped',clipped==0),
                              ('start',(target==1)&(previous==0)),('continue',(target==1)&(previous==1))]:
            groups.append((key,'',sub&condition,None))
        for scope,key,mask,values in groups:
            n = int(mask.sum())
            if not n:
                continue
            y = target[mask].astype(bool)
            weights = np.ones(n)
            if values is not None:
                freq = Counter(values[mask])
                weights = np.array([1/freq[k] for k in values[mask]])
            for m in models:
                calls = alert[m][mask]
                yield dict(panel=name,scope=scope,key=key,model=m,n=n,marked=y.sum(),
                           hits=calls[y].sum(),missed=y.sum()-calls[y].sum(),unmarked_alerts=calls[~y].sum(),
                           brier=np.average(loss[m][mask],weights=weights),
                           sensitivity=np.average(calls[y],weights=weights[y]) if y.any() else '',
                           unmarked_rate=np.average(calls[~y],weights=weights[~y]) if (~y).any() else '')


save('summary',list(scores()))
save('decisions',[dict(panel=panel[i],file=file[i],day=day[i],second=r['second'],count=count[i],
                       previous=previous[i],gap=gap[i],lag=lag[i],
                       **{m:p[i] for m,p in prob.items()},
                       permuted_loss=loss['permuted'][i],permuted_alert=alert['permuted'][i])
                  for i,r in enumerate(data)])
