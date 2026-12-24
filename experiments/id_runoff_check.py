"""Recompute both binary fits via explicit ridge logistic Newton steps."""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.special import expit


def table(key):
    with (Path(__file__).parent/(key+'.csv')).open() as f:
        return list(csv.DictReader(f))


def x(r):
    return [float(r['x'+str(i)]) for i in range(40)]


def check(train,batch,key,names):
    train = list(train)
    n = len(train)
    if len(set(r['label'] for r in train))<2:
        assert all(float(r[key])==.5 for r in batch)
        return
    groups = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for i,r in enumerate(train):
        groups[r['label']][r['day']][r['component']].append(i)
    w = np.zeros(n)
    for by_day in groups.values():
        for by_block in by_day.values():
            for ix in by_block.values():
                w[ix] = .5*n/len(by_day)/len(by_block)/len(ix)
    z = np.array(list(map(x,train)))
    a = w@z/n
    b = np.sqrt(w@((z-a)**2)/n)
    b[np.ptp(z,axis=0)==0] = 1
    design = np.column_stack((np.ones(n),(z-a)/b))
    y = np.array([int(r['label']==names[-1]) for r in train])
    beta = np.zeros(41)
    penalty = np.diag([0.]+[1.]*40)
    for _ in range(100):
        p = expit(design@beta)
        grad = design.T@(w*(p-y))+penalty@beta
        if max(abs(grad))<1e-10:
            break
        hessian = (design.T*(w*p*(1-p)))@design+penalty
        beta -= np.linalg.solve(hessian,grad)
    assert max(abs(grad))<1e-8
    for r in batch:
        est = expit(beta[0]+((x(features[r['clip']])-a)/b)@beta[1:])
        assert abs(est-float(r[key]))<1e-5
        prediction = r['matched' if key=='p_match' else 'unrestricted']
        assert prediction==names[int(est>.5)]


features = {r['clip']:r for r in table('id-pooledlag-features')}
import sys
with (Path(sys.argv[1])/'id-pcmfolds-edges.csv').open() as f:
    blocks = {c:{c} for c in features}
    for r in csv.DictReader(f):
        joint = blocks[r['a']]|blocks[r['b']]
        for c in joint:
            blocks[c] = joint
for c,r in features.items():
    r['component'] = min(map(int,blocks[c]))
    r['pure'] = len(set(features[k]['label'] for k in blocks[c]))==1
groups = defaultdict(list)
for r in table('id-runoff-decisions'):
    groups[r['clean'],r['date'],r['pair']].append(r)
for (clean,date,pair),batch in groups.items():
    names = pair.split('-')
    train = [r for r in features.values() if r['day']<date and r['label'] in names
             and (clean=='0' or r['pure'])]
    common = set.intersection(*[{r['day'] for r in train if r['label']==k} for k in names])
    assert sorted(common)==batch[0]['shared'].split()
    check(train,batch,'p_prior',names)
    check((r for r in train if r['day'] in common),batch,'p_match',names)
print(len(groups),'date, pair and sensitivity groups verified')
