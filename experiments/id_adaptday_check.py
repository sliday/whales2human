"""Independent scalar replay and a post-score contamination audit."""
from collections import defaultdict
import csv
from functools import lru_cache
from math import ceil, log1p, sqrt
from pathlib import Path
from statistics import mean, median

def read(name):
    with Path(__file__).with_name('id-'+name+'.csv').open() as f:
        return list(csv.DictReader(f))

def key(r):
    return r['clip'],r.get('channel','0')

def unit(values):
    m = mean(values)
    norm = sqrt(sum((x-m)**2 for x in values)) or 1
    return [(x-m)/norm for x in values]

raw = read('pooledlag-features')+read('pooledlag-absent')
features = {key(r): (int(float(r['x39'])),
                     unit([float(r['x'+str(i)]) for i in range(9,39)]),
                     unit([float(r['c'+str(i)]) for i in range(30)])) for r in raw}
gaps = {r['clip']:int(r['gap']) for r in read('adaptday-quality')}
log = {key(r):r for r in read('adaptday-decisions') if r['panel']=='all' and r['rule']=='both'}
assert len(log)==179

@lru_cache(None)
def distance(i,j):
    a,b = features[i],features[j]
    return log1p(abs(a[0]-b[0]))+2-sum(sum(x*y for x,y in zip(u,v)) for u,v in zip(a[1:],b[1:]))

refs = defaultdict(list)
for r in raw:
    if r.get('day')=='2005-01-23':
        refs[r['label']].append(key(r))
radius = {}
for k,g in refs.items():
    values = sorted(median(distance(i,j) for j in g if j!=i) for i in g)
    radius[k] = values[ceil(.9*len(g))-1]


def replay(omit=None, repair=False):
    past = {k:[] for k in refs if k!=omit}
    def score(i,k):
        n = len(past[k])
        return .75**n*median(distance(i,j) for j in refs[k]) + sum(
            .25*.75**t*mean(distance(i,j) for j in group)
            for t,group in enumerate(reversed(past[k])))
    result = {}
    for d in sorted({r['date'] for r in log.values()}):
        batch = defaultdict(list)
        for i,r in log.items():
            if r['date']!=d:
                continue
            (a,k),(b,_) = sorted((score(i,n),n) for n in past)[:2]
            winner = k if a<b else ''
            call = winner if b-a>=.25 and a<=radius[k] else ''
            update = call if gaps.get(i[0],999)<=4.41 else ''
            if repair:
                update = r['update'] if r['update']==r['label'] else ''
            elif omit is None:
                assert (winner,call,update)==(r['forced'],r['issued'],r['update'])
            elif r['label']==omit:
                assert call==r['masked']
            if update:
                batch[update].append(i)
            result[i] = winner,call
        for k,group in batch.items():
            past[k].append(group)
    return result


base = replay()
for k in sorted(refs):
    replay(k)
print('checked',len(base),'decisions and',sum(r['label'] in refs for r in log.values()),'masked')
fixed = replay(repair=True)
for i,r in log.items():
    if base[i]!=fixed[i]:
        print('change',i,r['label'],base[i],fixed[i])
for kind,pred in [('original',base),('removed',fixed)]:
    for panel in ['known','before March','5130','1','2']:
        group = [i for i,r in log.items() if
                 (panel=='known' and r['label'] in refs) or
                 (panel=='before March' and r['date']<'2005-03' and r['label'] in refs) or
                 panel in (r['label'],r['channel'])]
        print(kind,panel,len(group),sum(pred[i][0]==log[i]['label'] for i in group),
              sum(pred[i][1]==log[i]['label'] for i in group),
              sum(bool(pred[i][1]) and pred[i][1]!=log[i]['label'] for i in group))
