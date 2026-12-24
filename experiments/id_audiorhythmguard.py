"""Historical tempo ranges and fixed acoustic ranks for five-peak search."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt,find_peaks

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiorhythmguard-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from datetime import datetime
prior = Path(sys.argv[2])
old = read(prior/'id-audioblindpulse-trials.csv','5e3bca5a08689d61857700e24e0d3112a007dfe8a3dbaaab0be2f77f99a6e8fc')
oldclips = {r['clip']:r for r in read(prior/'id-audioblindpulse-clips.csv','e5af30e8fdb84941e73f77712502a23655f516d2632396ed901377cf9cad79d5')}
source = read(Path(sys.argv[3]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
dc = read(Path(sys.argv[1])/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
features = {r['clip']:r for r in read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def detect(x):
    y = abs(sosfiltfilt(sos,x))
    candidates = find_peaks(y)[0]
    picks = []
    for t in candidates[np.argsort(-y[candidates],kind='stable')]:
        if all(abs(t-u)>441 for u in picks):
            picks.append(int(t))
            if len(picks)==15:
                break
    return picks


def measure(x,times):
    if len(times)!=5:
        return None
    curves = []
    for t in times:
        if t<88 or t+353>len(x):
            return None
        v = x[t-88:t+353]
        u = v-v.mean()
        ac = np.correlate(u,u,'full')[440:]
        if not ac[0]:
            return None
        curves.append(abs(ac[lags])/ac[0])
    curve = np.mean(curves,axis=0)
    profile = np.maximum.reduceat(curve,bins)
    if not np.linalg.norm(profile):
        return None
    return lags[curve.argmax()],profile/np.linalg.norm(profile),profile


orig = Path(sys.argv[4])
frozen = {(r['clip'],r['method']):r for r in read(orig/'id-audiorhythmsearch-clips.csv',
    '4121a212bd6045a7344f24f206b22e13e1c598100a5611c20c9029ce554d02e4')}
old_report = read(orig/'id-audiorhythmsearch-summary.csv','3677c0b527f699eb96d6061ce2d8603d71d3068dea2ef65458943d60ca08949a')
history = defaultdict(list)
for r in dc:
    if r['CodaType']!='1+1+3' or int(r['nClicks'])!=5:
        continue
    gaps = [D(r['Duration'])]+[D(r[f'ICI{j}']) for j in range(1,5)]
    if min(gaps)>0:
        date = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
        history[date].append(gaps)

keys = ('query','same','rival')
witness = {tuple(r[k] for k in keys):r for r in old if r['arm']=='query' and r['panel']=='screen'}
panel = [r for r in source if tuple(r[k] for k in keys) in witness]
assert len(panel)==2656 and all(r['kind']=='1+1+3' for r in panel)
queries = {r['query']:r['day'] for r in panel}
assert len(queries)==43
limits,provenance = {},[]
for d in sorted(set(queries.values())):
    days = sorted(v for v in history if v<d)
    prior_rows = [v for dt in days for v in history[dt]]
    lo,hi = [],[]
    for k,col in enumerate(zip(*prior_rows)):
        lo.append(int((min(col)*44100).to_integral_value(rounding=ROUND_CEILING)))
        hi.append(int((max(col)*44100).to_integral_value(rounding=ROUND_FLOOR)))
        provenance.append(dict(day=d,days=len(days),rows=len(prior_rows),latest=max(days),
                               field='Duration' if k==0 else f'ICI{k}',minimum=min(col),maximum=max(col),
                               first_sample=lo[-1],last_sample=hi[-1]))
    limits[d] = np.array(lo),np.array(hi)
write('limits',provenance)
methods = ['height','1234','duration','intervals']
chosen,inventory = {},{}
for i,d in sorted(queries.items()):
    x,rate = read_pcm(str(paths[i]))
    assert rate==44100 and x.shape[1]==1
    x = x[:,0].astype(float)
    picks = detect(x)
    assert len(picks)==15
    options = np.array(list(combinations(sorted(picks),5)),dtype=int)
    rank = {t:j+1 for j,t in enumerate(picks)}
    sums = np.array([sum(rank[t] for t in seq) for seq in options])
    order = np.argsort(sums,kind='stable')
    lo,hi = limits[d]
    timing = np.column_stack((options[:,4]-options[:,0],np.diff(options,axis=1)))
    within = (lo<=timing)&(timing<=hi)
    shape = list(map(int,frozen[i,'1234']['samples'].split()))
    index = np.flatnonzero((options==shape).all(axis=1)).item()
    assert list(options[order[0]])==sorted(picks[:5])==list(map(int,frozen[i,'height']['samples'].split()))
    marks = [int(a['local']) for a in anchors if a['clip']==i]
    assert len(marks)==5 and min(np.diff(sorted(marks)))>=486
    matched = sum((abs(options-m)<=88).any(axis=1).astype(int) for m in marks)
    assert matched.max()==int(frozen[i,'height']['ceiling'])
    for k in methods:
        passes = within.all(axis=1) if k=='intervals' else within[:,0] if k=='duration' else np.ones(len(options),bool)
        admitted = order[passes[order]]
        best = index if k=='1234' else admitted[0] if len(admitted) else None
        ts = [] if best is None else list(options[best])
        value = measure(x,ts)
        chosen[i,k] = value
        exact = np.flatnonzero(matched[admitted]==5)
        assert len(exact)<=1
        score = 0 if best is None else int(matched[best])
        inventory[i,k] = dict(clip=i,day=d,method=k,candidates=len(picks),
                              ceiling=max(matched[admitted],default=0),matched=score,
                              complete=int(score==5),refused=int(value is None),feasible=len(admitted),
                              shape_fails=int(not passes[index]),height_fails=int(not passes[order[0]]),
                              true_height_rank=int(exact[0]+1) if len(exact) else '',
                              samples=' '.join(map(str,ts)))
write('clips',list(inventory.values()))
ref = {}
for i,r in features.items():
    v = np.array([float(r[f'x{j}']) for j in range(9,39)])
    ref[i] = int(float(r['x39'])),v/np.linalg.norm(v)


def credit(d):
    return .5 if abs(d)<=1e-12 else int(d>0)


def avg(group,cols=('day','name','query',('earlier','other'))):
    if not cols:
        return np.mean([r['scores'] for r in group],axis=0)
    cells = defaultdict(list)
    for r in group:
        k = cols[0]
        cells[r[k] if isinstance(k,str) else tuple(r[j] for j in k)].append(r)
    return np.mean([avg(g,cols[1:]) for g in cells.values()],axis=0)


for r in panel:
    q,a,b = idx = tuple(r[k] for k in keys)
    u,v = ref[a],ref[b]
    scores = []
    for k in methods:
        z = chosen[q,k]
        if z is None:
            scores.append([0,0,1])
            continue
        scores.append([credit(abs(z[0]-v[0])-abs(z[0]-u[0])),credit(z[1]@(u[1]-v[1])),0])
    assert scores[0][:2]==[float(witness[idx]['blind_'+m]) for m in ('lag','profile')]
    r['scores'] = np.array(scores)
details = []
for tag,subset in [('screen',panel),('unmixed',[r for r in panel if r['mixed']=='0'])]:
    for d in ['all',*sorted(set(queries.values()))]:
        group = [r for r in subset if d=='all' or d==r['day']]
        ids = sorted({r['query'] for r in group})
        results = avg(group)
        batch = []
        for j,k in enumerate(methods):
            bag = [inventory[i,k] for i in ids]
            row = dict(panel=tag,day=d,method=k,clips=len(ids),trials=len(group),
                       ceiling=sum(r['ceiling'] for r in bag),possible=sum(r['ceiling']==5 for r in bag),
                       matched=sum(r['matched'] for r in bag),complete=sum(r['complete'] for r in bag),
                       refused=sum(r['refused'] for r in bag),lag=results[j,0],profile=results[j,1])
            batch.append(row)
        details.extend(batch)
        for row in batch:
            k = row['method']
            bag = [inventory[i,k] for i in ids]
            row.update(shape_fails=sum(r['shape_fails'] for r in bag),
                       height_fails=sum(r['height_fails'] for r in bag),
                       subsets=sum(r['feasible'] for r in bag),
                       empty=sum(r['feasible']==0 for r in bag))
            if k in ('height','1234'):
                previous = next(z for z in old_report if z['panel']==tag and z['day']==d and z['method']==k)
                for col in ('matched','complete','refused','lag','profile'):
                    assert abs(float(previous[col])-row[col])<1e-12
write('summary',details)
