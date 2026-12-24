"""Offline contrast centering for presence of worksheet annotations."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit
from scipy.stats import spearmanr


here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
if sha256(path.read_bytes()).hexdigest()!='db031cb4380f7a472bfa0e005022460d07cc01749731e062b53857ecb8ba97d2':
    raise ValueError('Expected #2266 decision CSV')
with path.open() as f:
    data = list(csv.DictReader(f))


def column(name,kind=float):
    return np.array([r[name] for r in data],dtype=kind)


panel = column('panel',str)
day = column('day',str)
file = column('file',str)
contrast = column('contrast')
gap = column('gap')
assert len(np.unique(file))==60
median = {k:np.median(contrast[file==k]) for k in np.unique(file)}
center = np.array([median[k] for k in file])
target = column('present',int)
count = column('count',int)
clipped = column('clip',int)
assert np.array_equal(target,count>0)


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


models = ['prior','gap_only','raw','centered','replacement']
out = {m:np.zeros(len(data)) for m in models}
for name in ['Remote','S04']:
    test = panel==name
    train = ~test
    out['prior'][test] = target[train].mean()
    for model,x in [('gap_only',gap[:,None]),('raw',np.c_[gap,contrast]),
                    ('centered',np.c_[gap,contrast-center])]:
        predict = fit(x,train)
        out[model][test] = predict(x[test])
        if model=='centered':
            replacement = np.c_[gap[test],contrast[test]-contrast[train].mean()]
            out['replacement'][test] = predict(replacement)
for model,key in [('prior','prior'),('gap_only','gap_only'),('raw','both')]:
    assert max(abs(out[model]-column(key)))<1e-6


def save(kind,rows):
    with (here/f'id-filecontrast-{kind}.csv').open('w') as f:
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
                              ('majority',share>.5),('minority_or_half',share<=.5)]:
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
            for model,pred in out.items():
                p = pred[mask]
                calls = p>=.5
                yield dict(panel=name,scope=scope,key=key,model=model,n=n,marked=y.sum(),
                           hits=calls[y].sum(),missed=(~calls[y]).sum(),unmarked_alerts=calls[~y].sum(),
                           brier=np.average((p-y)**2,weights=weights),
                           sensitivity=np.average(calls[y],weights=weights[y]) if y.any() else '',
                           unmarked_rate=np.average(calls[~y],weights=weights[~y]) if (~y).any() else '')


share = np.zeros(len(data))
files = []
gain = (target-out['raw'])**2-(target-out['centered'])**2
for k in sorted(median):
    mask = file==k
    share[mask] = target[mask].mean()
    files.append(dict(panel=panel[mask][0],file=k,day=day[mask][0],seconds=mask.sum(),
                      marked_share=target[mask].mean(),median=median[k],gain=gain[mask].mean()))
for name in ['Remote','S04']:
    sub = [r for r in files if r['panel']==name]
    for metric in ['median','gain']:
        print(name,metric,spearmanr([r['marked_share'] for r in sub],[r[metric] for r in sub]).statistic)
save('files',files)
save('summary',list(scores()))
save('decisions',[dict(panel=panel[i],file=file[i],day=day[i],second=r['second'],count=count[i],
                       center=center[i],**{m:p[i] for m,p in out.items()}) for i,r in enumerate(data)])
