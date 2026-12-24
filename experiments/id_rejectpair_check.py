"""Recount via per-name worst cases, without rerunning whole galleries."""
from pathlib import Path
import csv
import numpy as np
from scipy.spatial.distance import cdist

here = Path(__file__).resolve().parent
rows = []
for k in ('features','absent'):
    with (here/f'id-pooledlag-{k}.csv').open() as f:
        rows.extend(csv.DictReader(f))

def matrix(prefix, start):
    arr = [[float(r[prefix+str(j)]) for j in range(start,start+30)] for r in rows]
    return np.nan_to_num(cdist(arr,arr,'correlation'),nan=1.)

lag = np.array([float(r['x39']) for r in rows])
D = matrix('x',9)+matrix('c',0)+np.log1p(abs(lag[:,None]-lag))
y = np.array([r['label'] for r in rows])
enroll = np.array([r.get('day')=='2005-01-23' for r in rows])
day = np.array([r.get('day','channel'+r.get('channel','')) for r in rows])
names = sorted(set(y[enroll]))


def summaries(k, keep):
    idx = np.flatnonzero(enroll & keep & (y==k))
    costs, deficits = [], []
    for drop in [-1,*idx]:
        group = idx[idx!=drop]
        inside = D[np.ix_(group,group)]
        np.fill_diagonal(inside,np.nan)
        radii = np.nanmedian(inside,axis=1)
        radius = sorted(radii)[int(np.ceil(len(group)*.9))-1]
        scores = np.median(D[:,group],axis=1)
        costs.append(scores)
        deficits.append(radius-scores)
    return np.array(costs),np.array(deficits)


def recount(keep):
    all_scores = {k:summaries(k,keep) for k in names}
    test = keep & ~enroll
    for omit in ['none',*names]:
        roster = [k for k in names if k!=omit]
        selected = np.zeros(len(rows),bool)
        slack = np.full(len(rows),-np.inf)
        correct = np.zeros(len(rows),bool)
        for k in roster:
            costs,radii = all_scores[k]
            competitors = [all_scores[j][0] for j in roster if j!=k]
            second = np.minimum.reduce([c[0] for c in competitors])
            worst = np.minimum.reduce([c.min(0) for c in competitors])
            room = np.minimum(radii[0],second-costs[0]-.25)
            # Either the winner loses one reference, or a rival does.
            robust = ((radii.min(0)>=0)&(second-costs.max(0)>=.25)
                      &(worst-costs[0]>=.25))
            selected |= robust
            correct |= (room>=0)&(y==k)
            slack = np.maximum(slack,room)
        original = slack>=0
        assert np.all(original[selected])
        matched = np.zeros(len(rows))
        for d in set(day[test]):
            group = test & (day==d)
            n = selected[group].sum()
            if n:
                cutoff = sorted(slack[group])[-n]
                top = group & (slack>cutoff)
                ties = group & (slack==cutoff)
                matched[top]=1
                matched[ties]=(n-top.sum())/ties.sum()
        assert np.isclose(matched.sum(),selected[test].sum())
        known = test & np.isin(y,roster)
        missing = test & (y==omit)
        print(omit,'intact, stable, matched each as known hits / wrong / omitted / 5130 / ch1 / ch2')
        for weights in [original,selected,matched]:
            masks = [known & correct,known & ~correct,missing,test & (y=='5130'),
                     test & (day=='channel1'),test & (day=='channel2')]
            print(*[round(float(weights[m].sum()),5) for m in masks])


for p in ['all','clean']:
    print(p)
    recount(np.array([p=='all' or r.get('clean','1')=='1' for r in rows]))
