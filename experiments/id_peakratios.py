"""Reproduce the two-name peak-ratio comparison from derived lags."""
from collections import defaultdict
import csv
from hashlib import sha256
from math import log, log1p
from pathlib import Path
from statistics import median, mean, pstdev

here = Path(__file__).resolve().parent
source = here/'id-pooledlag-features.csv'
assert sha256(source.read_bytes()).hexdigest()=='3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
dates = ['2005-01-23','2005-02-03','2005-02-17']
names = ('5560','5561')
with source.open() as f:
    rows = [r for r in csv.DictReader(f) if r['label'] in names and r['day'] in dates]

peaks = defaultdict(list)
with (here/'id-peakratios-lags.csv').open() as f:
    for r in csv.DictReader(f):
        peaks[r['clip']].append(r)
assert len(peaks)==len(rows)==102


def unit(x):
    m = mean(x)
    norm = sum((v-m)**2 for v in x)**.5 or 1
    return [(v-m)/norm for v in x]


def triple(r,prefix):
    a,b,c = [int(r[prefix+k]) for k in 'abc']
    assert 89<=a and c<=220 and b-a>=12 and c-b>=12
    return a,b,c


def ratios(a,b,c):
    return log(b/a),log(c/b)


def med(vectors):
    return list(map(median,zip(*vectors)))


for r in rows:
    obs = peaks[r['clip']]
    r['ratio'] = med(ratios(*triple(v,'')) for v in obs)
    r['early'] = med(ratios(*triple(v,'early_')) for v in obs)
    r['absolute'] = med([log(x) for x in triple(v,'')] for v in obs)
    r['profile'] = [unit([float(r[k+str(i)]) for i in range(j,j+30)])
                    for k,j in [('x',9),('c',0)]]


def base(q,r):
    return log1p(abs(float(q['x39'])-float(r['x39']))) + sum(
        1-sum(a*b for a,b in zip(u,v)) for u,v in zip(q['profile'],r['profile']))


def delta(q,r,method,scales):
    return mean(abs(a-b)/s if s else 0 for a,b,s in
                zip(q[method],r[method],scales[method]))


def costs(q,r,scales):
    b = base(q,r)
    ratio,early,absolute = [delta(q,r,m,scales) for m in ('ratio','early','absolute')]
    return b,b+ratio,b+early,b+absolute,ratio


methods = ('base','added','early','absolute','alone')
for panel in ('all','clean','type','clean+type'):
    group = [r for r in rows if ('clean' not in panel or r['clean']=='1')
             and ('type' not in panel or r['type']=='1+1+3')]
    ref = [r for r in group if r['day']==dates[0]]
    scales = {k:list(map(pstdev,zip(*(r[k] for r in ref))))
              for k in ('ratio','early','absolute')}
    print(panel,'enrollment',*[sum(r['label']==n for r in ref) for n in names])
    daily = []
    for day in dates[1:]:
        scores = {n:[] for n in names}
        for q in group:
            if q['day']!=day:
                continue
            match = [med(costs(q,r,scales) for r in ref if r['label']==n) for n in names]
            i = names.index(q['label'])
            scores[q['label']].append([int(a<b)+.5*int(a==b) for a,b in zip(match[i],match[1-i])])
        daily.append([])
        for j,m in enumerate(methods):
            values = [(sum(v[j] for v in scores[n]),len(scores[n])) for n in names]
            acc = mean(h/n for h,n in values)
            daily[-1].append(acc)
            print(day,m,*[f'{h:g}/{n}' for h,n in values],f'{acc:.6f}')
    print('equal dates',*methods)
    print(panel,*[f'{mean(v):.6f}' for v in zip(*daily)])
