"""Recompute both binary fits via explicit ridge logistic Newton steps."""
import csv
from collections import defaultdict
from itertools import combinations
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
for r in table('id-tournament-scores'):
    groups[r['date'],r['omit']].append(r)
    names = r['names'].split()
    wins = defaultdict(set)
    for (a,b),p in zip(combinations(names,2),map(float,r['prob'].split()),strict=True):
        assert p!=.5
        w,l = (a,b) if p<.5 else (b,a)
        wins[w].add(l)
    assert [a for a in names if len(wins[a])==len(names)-1]==r['tournament'].split()
    assert sum(all(len(wins[a]&set(t))==1 for a in t)
               for t in combinations(names,3))==int(r['cycles'])
    probs = list(map(float,r['softmax'].split()))
    assert names[np.argmax(probs)]==r['multi'] and np.isclose(sum(probs),1)
n = 0
for (date,omit),batch in groups.items():
    eligible = [r for c,r in features.items() if r['day']<date
                and all(features[j]['label']!=omit for j in blocks[c])]
    names = sorted(set(r['label'] for r in eligible))
    for j,pair in enumerate(combinations(names,2)):
        verify = []
        for r in batch:
            assert r['names'].split()==names
            p = float(r['prob'].split()[j])
            verify.append(dict(r,p=p,unrestricted=pair[int(p>.5)]))
        check((r for r in eligible if r['label'] in pair),verify,'p',pair)
        n += len(verify)
print(n,'binary scores verified in',len(groups),'folds')
work = defaultdict(list)
for r in table('id-tournament-decisions'):
    work[r['date'],r['omit'],r['subset'],r['budget']].append(r)
for batch in work.values():
    assert len(set(sum(bool(r[key]) for r in batch)
                   for key in ('tournament','multi','first','rerank')))==1
print(len(work),'matched budgets verified')
