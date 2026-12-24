"""Four names with each other label used as a calibration negative."""
from pathlib import Path
import csv
from collections import Counter
import sys
here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_tailgate import first,names,cache

with cache.open() as f:
    data = [r for r in csv.DictReader(f) if r['panel']=='all' and r['method']=='profile']
with (here/'id-tailgate-member.csv').open() as f:
    ranks = {(r['clip'],r['channel']):r for r in csv.DictReader(f)}
refs = [r for r in data if r['date']==first]
tests = [r for r in data if r['date']!=first]


def negatives(winner,gallery):
    return [float(r[winner]) for r in refs if r['label'] in gallery and r['label']!=winner]


def predict(r,gallery,adjust):
    (best,winner),(second,_) = sorted((float(r[k]),k) for k in gallery)[:2]
    neg = negatives(winner,gallery)
    rank = (1+sum(v<=best for v in neg))/(1+len(neg))
    inside = float(ranks[r['clip'],r['channel']][winner])>.10
    threshold = .10/(len(gallery) if adjust else 1)
    if inside and best<second and rank<=threshold:
        return winner


for omitted in ['none']+names:
    g = [k for k in names if k!=omitted]
    print('omit',omitted,'minima',[(k,round(1/(1+len(negatives(k,g))),5)) for k in g])
print('adjust group n right wrong withheld masked')
for adjust in [False,True]:
    groups = {}
    for r in tests:
        label = r['label']
        known = label in names
        decision = predict(r,names,adjust)
        masked = known and predict(r,[k for k in names if k!=label],adjust) is not None
        category = 'known' if known else ('5130-only' if label=='5130' else 'channel'+r['channel'])
        for key in ([category,label] if known else [category]):
            c = groups.setdefault(key,Counter())
            c['n']+=1
            c['held' if decision is None else 'right' if decision==label else 'wrong']+=1
            c['masked']+=int(masked)
    for k,c in sorted(groups.items()):
        print(adjust,k,*(c[v] for v in ['n','right','wrong','held','masked']))
