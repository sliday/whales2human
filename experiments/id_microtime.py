"""Chronological pulse distribution test using only the standard library."""
from collections import defaultdict
import csv
from hashlib import sha256
from math import lcm, log1p
from pathlib import Path
from statistics import median, mean

here = Path(__file__).resolve().parent
source = here/'id-pooledlag-features.csv'
assert sha256(source.read_bytes()).hexdigest()=='3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
peaks = defaultdict(list)
with (here/'id-microtime-peaks.csv').open() as f:
    for r in csv.DictReader(f):
        peaks[r['clip']].append(r)
days = ['2005-01-23','2005-02-03','2005-02-17']
names = ('5560','5561')
with source.open() as f:
    rows = [r for r in csv.DictReader(f) if r['label'] in names and r['day'] in days]
assert len(rows)==len(peaks)==102
methods = ('base','distribution','integer','mean_refined','median','early')


def unit(x):
    m = mean(x)
    norm = sum((v-m)**2 for v in x)**.5 or 1
    return [(v-m)/norm for v in x]


for r in rows:
    obs = peaks[r['clip']]
    assert len(obs)>=4
    r['vectors'] = [unit([float(r[k+str(i)]) for i in range(j,j+30)])
                    for k,j in [('x',9),('c',0)]]
    for k in ('integer','refined','early'):
        r[k] = sorted(float(o[k]) for o in obs)
    r['mean_refined'] = float(obs[0]['mean_refined'])
    r['base'] = float(r['x39'])
    r['median'] = median(r['refined'])


def w1(x,y):
    # Equal-sized quantile steps for both empirical distributions.
    n = lcm(len(x),len(y))
    return sum(abs(x[j*len(x)//n]-y[j*len(y)//n]) for j in range(n))/n


def costs(q,r):
    common = 2-sum(x*y for u,v in zip(q['vectors'],r['vectors']) for x,y in zip(u,v))
    values = (abs(q['base']-r['base']),w1(q['refined'],r['refined']),
              w1(q['integer'],r['integer']),abs(q['mean_refined']-r['mean_refined']),
              abs(q['median']-r['median']),w1(q['early'],r['early']))
    return [common+log1p(v) for v in values]


for panel in ('all','clean','type','clean+type'):
    keep = [r for r in rows if ('clean' not in panel or r['clean']=='1')
            and ('type' not in panel or r['type']=='1+1+3')]
    ref = [[r for r in keep if r['day']==days[0] and r['label']==n] for n in names]
    print(panel,'enrollment',*map(len,ref))
    scores = defaultdict(list)
    for d in days[1:]:
        hits = [[],[]]
        for q in keep:
            if q['day']!=d:
                continue
            j = names.index(q['label'])
            values = [list(map(median,zip(*(costs(q,r) for r in group)))) for group in ref]
            hits[j].append([(a<b)+.5*(a==b) for a,b in zip(values[j],values[1-j])])
        for method,a,b in zip(methods,zip(*hits[0]),zip(*hits[1])):
            value = (mean(a)+mean(b))/2
            scores[method].append(value)
            print(d,method,f'{sum(a):g}/{len(a)}',f'{sum(b):g}/{len(b)}',f'{value:.6f}')
    print('equal dates',*methods)
    print(panel,*[f'{mean(scores[m]):.6f}' for m in methods])
