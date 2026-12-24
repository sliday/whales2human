"""Fixed January references with signed first-to-last spectral motion."""
import csv
from hashlib import sha256
from math import log1p, sqrt
from pathlib import Path
from statistics import median, mean

here = Path(__file__).resolve().parent
source = here/'id-pooledlag-features.csv'
assert sha256(source.read_bytes()).hexdigest()=='3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
with (here/'id-spectralpath-features.csv').open() as f:
    spectral = {r['clip']:r for r in csv.DictReader(f)}
names = ('5560','5561')
days = ('2005-01-23','2005-02-03','2005-02-17')
methods = ('base','added_motion','motion_alone','added_median','added_early')
with source.open() as f:
    data = [r for r in csv.DictReader(f) if r['label'] in names and r['day'] in days]
assert len(data)==len(spectral)==102


def unit(values):
    mu = mean(values)
    norm = sqrt(sum((x-mu)**2 for x in values)) or 1
    return [(x-mu)/norm for x in values]


for r in data:
    r.update(spectral[r['clip']])
    r['vectors'] = [unit([float(r[k+str(i)]) for i in indices])
                    for k,indices in [('x',range(9,39)), ('c',range(30)),
                                      *[(s,range(6)) for s in 'dme']]]


def distances(a,b):
    ac,ce,d,m,e = [1-sum(x*y for x,y in zip(u,v)) for u,v in zip(a['vectors'],b['vectors'])]
    base = ac+ce+log1p(abs(float(a['x39'])-float(b['x39'])))
    return base,base+d,d,base+m,base+e


for panel in ('all','clean','type','clean+type'):
    rows = [r for r in data if ('clean' not in panel or r['clean']=='1')
            and ('type' not in panel or r['type']=='1+1+3')]
    ref = [[r for r in rows if r['label']==k and r['day']==days[0]] for k in names]
    print(panel,'enrollment',*map(len,ref))
    daily = []
    for day in days[1:]:
        hits = {k:[] for k in names}
        for q in rows:
            if q['day']!=day:
                continue
            costs = [list(map(median,zip(*(distances(q,r) for r in group)))) for group in ref]
            own = names.index(q['label'])
            hits[q['label']].append([int(a<b)+0.5*int(a==b) for a,b in zip(costs[own],costs[1-own])])
        daily.append([])
        for j,method in enumerate(methods):
            values = [sum(v[j] for v in group) for group in hits.values()]
            counts = list(map(len,hits.values()))
            acc = mean(v/n for v,n in zip(values,counts))
            daily[-1].append(acc)
            print(day,method,*[f'{v:g}/{n}' for v,n in zip(values,counts)],f'{acc:.6f}')
    print('equal dates',*methods)
    print(panel,*[f'{mean(v):.6f}' for v in zip(*daily)])
