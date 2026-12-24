"""Hold the target fixed while varying enrollment type."""
from pathlib import Path
from statistics import median, mean
from math import log1p
import csv

with Path(__file__).with_name('id-pooledlag-features.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['label'] in ('5560','5561')]
names = ('5560','5561')
days = ('2005-02-03','2005-02-17')


def unit(x):
    m = mean(x)
    norm = sum((v-m)**2 for v in x)**.5 or 1
    return [(v-m)/norm for v in x]


for r in rows:
    r['vectors'] = [unit([float(r[p+str(i)]) for i in range(j,j+30)])
                    for p,j in [('x',9),('c',0)]]


def distance(a,b):
    return log1p(abs(float(a['x39'])-float(b['x39']))) + 2 - sum(
        x*y for u,v in zip(a['vectors'],b['vectors']) for x,y in zip(u,v))


def score(q,group):
    a,b = [median(distance(q,r) for r in group if r['label']==n) for n in names]
    assert a!=b
    return int(q['label']==names[int(b<a)])


for panel in ('all','clean'):
    pool = [r for r in rows if panel=='all' or r['clean']=='1']
    refs = [r for r in pool if r['day']=='2005-01-23']
    targets = [r for r in pool if r['day'] in days]
    types = set.intersection(*[{r['type'] for r in refs if r['label']==n} for n in names])
    assert types=={'1+1+3'}
    restricted = [r for r in refs if r['type'] in types]
    for mode in ('matched','fallback'):
        test = [r for r in targets if mode=='fallback' or r['type'] in types]
        def rates(training):
            scores = [score(q,training if q['type'] in types else refs) for q in test]
            return scores,[mean(mean(v for q,v in zip(test,scores)
                               if q['day']==d and q['label']==k) for k in names) for d in days]
        base,a = rates(refs)
        new,b = rates(restricted)
        print(panel,mode,len(test),'base matched',round(mean(a),6),round(mean(b),6))
        for d,u,v in zip(days,a,b):
            diffs = [j-i for q,i,j in zip(test,base,new) if q['day']==d]
            print(d,round(u,6),round(v,6),'fix break',diffs.count(1),diffs.count(-1))
        removed = [mean(rates([r for r in restricted if r is not item])[1]) for item in restricted]
        print('drop one',len(removed),round(min(removed),6),round(max(removed),6))
