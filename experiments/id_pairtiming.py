"""Chronological tempo test on 5560 and 5561. Standard library only."""
import csv
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import mean, pvariance
import sys
import wave

here = Path(__file__).resolve().parent
cache = here / 'id-pairtiming-frames.csv'
features = here / 'id-pooledlag-features.csv'
assert sha256(features.read_bytes()).hexdigest() == '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
names = ('5560', '5561')
first = '2005-01-23'
with features.open() as f:
    rows = [r for r in csv.DictReader(f) if r['label'] in names]
if len(sys.argv)>1:
    source = Path(sys.argv[1])/'S07'
    digest = sha256(b''.join(sha256((source/f'{i}.wav').read_bytes()).digest() for i in range(1,363)))
    assert digest.hexdigest() == '3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
    with cache.open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['clip','frames'])
        for r in rows:
            with wave.open(str(source/(r['clip']+'.wav'))) as w:
                assert w.getframerate()==44100 and w.getnchannels()==1
                out.writerow([r['clip'],w.getnframes()])
with cache.open() as f:
    frames = {r['clip']:int(r['frames']) for r in csv.DictReader(f)}
for r in rows:
    gaps = [float(r['x'+str(i)]) for i in range(9)]
    tempo = log((frames[r['clip']]/44100-1)/sum(v>0 for v in gaps))
    r.update(gaps=gaps,tempo=[tempo],both=gaps+[tempo])


def fit(train,method):
    groups = {k:[r for r in train if r['label']==k] for k in names}
    if method=='type':
        return lambda q,k: -sum(r['type']==q['type'] for r in groups[k])
    variance = list(map(pvariance,zip(*(r[method] for r in train))))
    centers = {k:list(map(mean,zip(*(r[method] for r in g)))) for k,g in groups.items()}
    def cost(q,k):
        return sum((x-m)**2/v for x,m,v in zip(q[method],centers[k],variance) if v)
    return cost


def evaluate(panel,records):
    days = sorted(set.intersection(*[{r['day'] for r in records if r['label']==k} for k in names]))
    assert days==[first,'2005-02-03','2005-02-17']
    train = [r for r in records if r['day']==first]
    print(panel,'enrollment',*[sum(r['label']==k for r in train) for k in names])
    daily = {}
    for method in ('gaps','both','tempo','type'):
        cost = fit(train,method)
        if panel=='all' and method=='both':
            with (here/'id-pairtiming-votes.csv').open('w') as f:
                out = csv.writer(f,lineterminator='\n')
                out.writerow(['clip','vote'])
                for q in records:
                    if q['day'] in days[1:]:
                        a,b = [cost(q,k) for k in names]
                        out.writerow([q['clip'],names[0] if a<b else names[1] if b<a else ''])
        daily[method] = []
        for day in days[1:]:
            scores = []
            for k,other in (names,names[::-1]):
                test = [r for r in records if r['day']==day and r['label']==k]
                diff = [cost(q,other)-cost(q,k) for q in test]
                hits = sum((x>0)+.5*(x==0) for x in diff)
                scores.append((hits,len(test)))
            ba = mean(h/n for h,n in scores)
            daily[method].append(ba)
            print(method,day,*[f'{h:g}/{n}' for h,n in scores],round(ba,6))
    print('mean gaps both tempo type',*[round(mean(a),6) for a in daily.values()])
    gains = [b-a for a,b in zip(daily['gaps'],daily['both'])]
    print('gain, omit Feb 3, omit Feb 17',*[round(x,6) for x in [mean(gains),*reversed(gains)]])


for panel in ('all','clean','type','clean+type'):
    evaluate(panel,[r for r in rows if ('clean' not in panel or r['clean']=='1')
                    and ('type' not in panel or r['type']=='1+1+3')])
