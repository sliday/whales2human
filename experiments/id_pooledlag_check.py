"""Independent Newton check of full pooled verification on unrestricted cohorts."""
import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit


def centered(z):
    x = z - z.mean(axis=1, keepdims=True)
    lengths = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.where(lengths == 0, 1, lengths)


def read(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    day = np.array([r['day'] for r in rows])
    labels = np.array([r['label'] for r in rows])
    peak = np.array([float(r['x39']) for r in rows])
    ac = centered(np.array([[float(r[f'x{i}']) for i in range(9,39)] for r in rows]))
    ce = centered(np.array([[float(r[f'c{i}']) for i in range(30)] for r in rows]))
    assert len(rows) == 231
    return day, labels, np.dstack((np.log1p(abs(peak[:,None]-peak)),1-ac@ac.T,1-ce@ce.T))


def fit(day, labels, x, selected):
    i,j = np.where(np.triu(selected[:,None] & selected & (day[:,None]!=day), 1))
    same = labels[i]==labels[j]
    if not same.any() or same.all():
        return None
    ids, index, sizes = np.unique(np.sort(np.stack([labels[i],labels[j]],1),1),
                                  axis=0, return_inverse=True, return_counts=True)
    count = (ids[:,0]==ids[:,1]).sum()
    w = selected.sum()*.5 / (sizes[index]*np.where(same,count,len(ids)-count))
    assert np.isclose(w.sum(),selected.sum())
    z = x[i,j]
    mu = (w@z)/w.sum()
    sd = np.sqrt((w@((z-mu)**2))/w.sum())
    active = np.ptp(z,axis=0)>0
    scale = np.divide(1,sd,out=np.zeros_like(sd),where=active)
    design = np.column_stack((np.ones(len(z)),(z-mu)*scale))
    beta = np.zeros(4)
    penalty = np.diag([0.,1.,1.,1.])

    def loss(b):
        return w@np.logaddexp(0.,np.where(same,-1.,1.)*(design@b)) + .5*b@penalty@b

    for _ in range(80):
        q = expit(design@beta)
        gradient = design.T@(w*(q-same))+penalty@beta
        if abs(gradient).max()<1.e-9:
            break
        hessian = design.T@((w*q*(1-q))[:,None]*design)+penalty
        move = np.linalg.solve(hessian,gradient)
        factor = 1.
        while loss(beta-factor*move)>loss(beta)+1.e-11:
            factor *= .5
            assert factor>1.e-9
        beta -= factor*move
    else:
        raise ArithmeticError('Newton did not converge')
    return lambda v: expit(((v-mu)*scale)@beta[1:]+beta[0])


def evaluate(day, labels, x, chronological):
    result = defaultdict(list)
    cases = []
    skipped = 0
    for a,b in combinations(sorted(set(labels)),2):
        dates = sorted(set(day[labels==a]) & set(day[labels==b]))
        for g,t in combinations(dates,2):
            selected = (labels!=a)&(labels!=b)&(day!=g)&(day!=t)
            if chronological:
                selected &= day<t
            score = fit(day,labels,x,selected)
            if score is None:
                skipped += 1
                continue
            cells = []
            for own,rival in [(a,b),(b,a)]:
                queries = np.where((day==t)&(labels==own))[0]
                u,v = [score(x[queries[:,None],np.where((day==g)&(labels==k))[0]]).mean(1)
                       for k in (own,rival)]
                good,bad = u>=.80,v>=.80
                metrics = np.column_stack([good,bad,good&bad,~good&~bad,good&~bad,
                                           ~good&bad,(u>v)+.5*(u==v)])
                cells.append(metrics.mean(0))
                cases.extend(metrics)
                if (a,b)==('5703','5727') and g.endswith('01-23') and t.endswith('02-18'):
                    print('Jan23-Feb18',own,selected.sum(),len(queries),*metrics.sum(0))
            result[a,b].append(np.mean(cells,axis=0))
    print('pairs folds unsupported queries',len(result),sum(map(len,result.values())),skipped,len(cases))
    print('counts',*np.sum(cases,axis=0))
    print('balanced',*np.mean([np.mean(values,axis=0) for values in result.values()],axis=0).round(8))


if __name__=='__main__':
    data = read(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('id-pooledlag-features.csv'))
    print('true false both neither only_true only_wrong forced')
    for chrono in (False,True):
        print('chronological' if chrono else 'main')
        evaluate(*data,chrono)
