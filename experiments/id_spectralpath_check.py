"""Independently recompute the primary contrast on the committed measurements."""
import csv
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist

def read(stem):
    with Path(__file__).with_name('id-'+stem+'.csv').open() as f:
        return list(csv.DictReader(f))

names = ['5560','5561']
dates = ['2005-01-23','2005-02-03','2005-02-17']
data = [r for r in read('pooledlag-features') if r['label'] in names and r['day'] in dates]
features = {r['clip']:[float(r[f'd{i}']) for i in range(6)] for r in read('spectralpath-features')}

def compare(subset):
    train = [r for r in subset if r['day']==dates[0]]
    test = [r for r in subset if r['day']!=dates[0]]
    def block(prefix,start):
        def values(rs):
            return [[float(r[prefix+str(j)]) for j in range(start,start+30)] for r in rs]
        return cdist(values(test),values(train),'correlation')
    base = block('x',9)+block('c',0)
    base += np.log1p([[abs(float(q['x39'])-float(t['x39'])) for t in train] for q in test])
    x,y = [np.array([features[r['clip']] for r in group]) for group in (test,train)]
    extra = cdist(x,y,'correlation')
    extra[np.isnan(extra)] = 1
    def score(cost):
        assert np.isfinite(cost).all()
        a,b = [np.median(cost[:,[r['label']==k for r in train]],axis=1) for k in names]
        hits = np.where(a==b,.5,np.where(a<b,'5560','5561')==[r['label'] for r in test])
        daily = [np.mean([hits[[r['day']==d and r['label']==k for r in test]].mean()
                          for k in names]) for d in dates[1:]]
        return [hits.sum(),*daily,np.mean(daily)]
    print(len(train),len(test),*np.round(score(base)+score(base+extra),6))

print('train test base(hits Feb3 Feb17 mean) augmented(hits Feb3 Feb17 mean)')
for clean,kind in [(False,False),(True,False),(False,True),(True,True)]:
    compare([r for r in data if (not clean or r['clean']=='1') and (not kind or r['type']=='1+1+3')])
