"""Recompute the paired comparison using SciPy's empirical Wasserstein distance."""
import csv
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import wasserstein_distance

here = Path(__file__).resolve().parent
def read(name):
    with (here/name).open() as f:
        return list(csv.DictReader(f))

names = ['5560','5561']
dates = ['2005-01-23','2005-02-03','2005-02-17']
data = [r for r in read('id-pooledlag-features.csv') if r['label'] in names and r['day'] in dates]

def check(delays):
    for clean,kind in [(False,False),(True,False),(False,True),(True,True)]:
        rows = [r for r in data if (not clean or r['clean']=='1') and (not kind or r['type']=='1+1+3')]
        train = [r for r in rows if r['day']==dates[0]]
        test = [r for r in rows if r['day']!=dates[0]]
        def block(prefix,start):
            def values(rs):
                return [[float(r[prefix+str(j)]) for j in range(start,start+30)] for r in rs]
            return cdist(values(test),values(train),'correlation')
        shared = block('x',9)+block('c',0)
        assert np.isfinite(shared).all()
        def evaluate(distance):
            costs = shared+np.log1p(distance)
            a,b = [np.median(costs[:,[r['label']==k for r in train]],axis=1) for k in names]
            credits = np.where(a==b,.5,np.where(a<b,'5560','5561')==[r['label'] for r in test])
            return [np.mean([np.mean(credits[[r['day']==d and r['label']==k for r in test]])
                             for k in names]) for d in dates[1:]]
        base = evaluate([[abs(float(q['x39'])-float(t['x39'])) for t in train] for q in test])
        new = evaluate([[wasserstein_distance(delays[q['clip']],delays[t['clip']]) for t in train] for q in test])
        print(clean,kind,len(train),len(test),*np.round([*base,np.mean(base),*new,np.mean(new)],6))

refined = {}
for r in read('id-microtime-peaks.csv'):
    refined.setdefault(r['clip'],[]).append(float(r['refined']))
print('clean type train test baseFeb3 baseFeb17 baseMean newFeb3 newFeb17 newMean')
check(refined)
