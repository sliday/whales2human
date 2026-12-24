"""Recount mixed budgets by peer ranks and check BFGS product scores."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

here = Path(__file__).parent.resolve()
baseline,training = map(Path,sys.argv[1:])


def table(file,digest=None):
    if digest and sha256(file.read_bytes()).hexdigest()!=digest:
        raise ValueError(file.name)
    with file.open() as f:
        return list(csv.DictReader(f))


def key(r):
    return r['panel'],r['file'],r['start'],r['side']


old = {key(r):r for r in table(baseline,'cdb1a6d33acb7b3018eb50b4b43c6d20f932267f76eb99550a033e56d5cd2da7')}
train = table(training,'0fb6bf0b547ca2dda458560f86b0dc8067c8177c58c3e0571d1f4bbf4c392096')
rows = table(here/'id-gapcontrols-decisions.csv')
assert len(rows)==len(old)==1068 and set(old)==set(map(key,rows))
for panel in ('Remote','S04'):
    src = [r for r in train if r['panel']!=panel]
    target = [r for r in rows if r['panel']==panel]
    y = np.array([int(r['complete']) for r in src])
    for method,features in [('simple',['gap']),('product',['ratio','gap'])]:
        x = np.array([[float(r[k]) for k in features] for r in src])
        test = np.array([[float(r[k]) for k in features] for r in target])
        z = np.column_stack((np.ones(len(x)),(x-x.mean(0))/x.std(0)))
        def obj(b):
            p = z@b
            return (np.logaddexp(0,p)-y*p).sum()+b[1:]@b[1:]/2,z.T@(expit(p)-y)+np.r_[0,b[1:]]
        fit = minimize(obj,np.zeros(z.shape[1]),method='BFGS',jac=True,tol=1e-10)
        assert np.linalg.norm(fit.jac)<1e-6
        b = fit.x
        pred = expit(b[0]+((test-x.mean(0))/x.std(0))@b[1:])
        for r,v in zip(target,pred):
            assert abs(float(r[method])-v*float(old[key(r)]['confidence']))<1e-7

for r in rows:
    a = old[key(r)]
    assert r['status']==a['status'] and r['day']==a['day']
    assert all(F(r[k])==F(a[k]) for k in ('raw','uniform','day_ratio','day_confidence','file_ratio','file_confidence'))
    for field in ('day','file'):
        batch = [s for s in rows if s['panel']==r['panel'] and s[field]==r[field] and s['issued']=='1']
        for k in ('product','simple'):
            weight = 0
            if r['issued']=='1':
                ranks = [float(s[k]) for s in batch]
                score = float(r[k])
                remaining = F(len(batch),2)-sum(p>score for p in ranks)
                weight = max(0,min(1,remaining/ranks.count(score)))
            assert F(r[field+'_'+k])==weight

for r in table(here/'id-gapcontrols-summary.csv'):
    s = r['subset']
    use = [v for v in rows if v['panel']==r['panel'] and
           (s=='all' or s=='day_'+v['day'] or s=='file_'+v['file'] or
            (s.startswith('drop_') and s!='drop_'+v['day']))]
    for k in ('exact','unmarked','incomplete','other'):
        assert F(r[k])==sum(F(v[r['method']]) for v in use if v['status']==k)
    assert F(r['inexact'])==F(r['incomplete'])+F(r['other'])
    assert F(r['retained'])==sum(F(v[r['method']]) for v in use)
print('Verified all products, ranking weights, original #2253 decisions and summary categories.')
