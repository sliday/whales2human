"""Chronological pulse-view comparison for the two unit F adults."""
import csv
from hashlib import sha256
from math import log1p, sqrt
from pathlib import Path
from statistics import mean, median

source = Path(__file__).with_name('id-pooledlag-features.csv')
assert sha256(source.read_bytes()).hexdigest() == '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
names = ('5560', '5561')
first = '2005-01-23'
methods = ('AC', 'cepstrum', 'mean', 'minimum', 'lag', 'sum+lag')


def unit(values):
    center = mean(values)
    norm = sqrt(sum((x-center)**2 for x in values)) or 1
    return [(x-center)/norm for x in values]


def feature(row):
    return (unit([float(row[f'x{i}']) for i in range(9,39)]),
            unit([float(row[f'c{i}']) for i in range(30)]),
            float(row['x39']))


def match(query, ref):
    a, c = [sum(x*y for x,y in zip(u,v)) for u,v in zip(query[:2],ref[:2])]
    lag = -log1p(abs(query[2]-ref[2]))
    return a, c, (a+c)/2, min(a,c), lag, a+c+lag


def aggregate(q, refs):
    return list(map(median,zip(*(match(q,r) for r in refs))))


votes = []
with source.open() as f:
    data = [r for r in csv.DictReader(f) if r['label'] in names]
for panel in ('all','clean','type','clean+type'):
    rows = [r for r in data if ('clean' not in panel or r['clean']=='1')
            and ('type' not in panel or r['type']=='1+1+3')]
    ref = [[feature(r) for r in rows if r['day']==first and r['label']==k] for k in names]
    print(panel,'enrollment',*map(len,ref))
    assert all(ref)
    daily = []
    for day in sorted({r['day'] for r in rows if r['day']>first}):
        test = [r for r in rows if r['day']==day]
        if {r['label'] for r in test} != set(names):
            continue
        scores = {k:[] for k in names}
        for r in test:
            i = names.index(r['label'])
            q = feature(r)
            by_id = [aggregate(q,g) for g in ref]
            if panel=='all':
                a, b = [v[methods.index('minimum')] for v in by_id]
                votes.append((r['clip'], '' if a==b else names[int(b>a)]))
            pairs = zip(by_id[i],by_id[1-i])
            scores[r['label']].append([int(s>t)+.5*int(s==t) for s,t in pairs])
        daily.append([])
        for j,method in enumerate(methods):
            hits = [sum(v[j] for v in group) for group in scores.values()]
            counts = list(map(len,scores.values()))
            acc = mean(h/n for h,n in zip(hits,counts))
            daily[-1].append(acc)
            print(day,method,*[f'{h:g}/{n}' for h,n in zip(hits,counts)],f'{acc:.6f}')
    print('equal dates',*methods)
    print(panel,*[f'{mean(col):.6f}' for col in zip(*daily)])

assert len(votes)==61
with source.with_name('id-pairacoustic-votes.csv').open('w',newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip','vote'])
    out.writerows(votes)
