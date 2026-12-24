"""Select five separated peaks by prior rhythm only."""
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
    with (here/f'id-audiorhythmsearch-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations, permutations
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


history = defaultdict(list)
for r in dc:
    if r['CodaType']!='1+1+3' or int(r['nClicks'])!=5:
        continue
    gaps = np.array([float(r[f'ICI{j}']) for j in range(1,5)])
    if min(gaps)>0:
        date = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
        history[date].append(gaps/gaps.sum())

keys = ('query','same','rival')
witness = {tuple(r[k] for k in keys):r for r in old if r['arm']=='query' and r['panel']=='screen'}
panel = [r for r in source if tuple(r[k] for k in keys) in witness]
assert len(panel)==2656 and all(r['kind']=='1+1+3' for r in panel)
queries = {r['query']:r['day'] for r in panel}
assert len(queries)==43
templates,provenance = {},[]
for d in sorted(set(queries.values())):
    days = sorted(v for v in history if v<d)
    if not days:
        continue
    template = np.median([np.median(history[v],axis=0) for v in days],axis=0)
    templates[d] = template/template.sum()
    provenance.append(dict(day=d,prior_days=len(days),latest=days[-1],rows=sum(len(history[v]) for v in days),
                           **{f'share{j+1}':x for j,x in enumerate(templates[d])}))
write('templates',provenance)
perms = {''.join(str(j+1) for j in p):list(p) for p in permutations(range(4))}
methods = ['height',*perms]
chosen,inventory = {},{}
for i,d in sorted(queries.items()):
    x,rate = read_pcm(str(paths[i]))
    assert rate==44100 and x.shape[1]==1
    x = x[:,0].astype(float)
    picks = detect(x)
    options = np.array(list(combinations(sorted(picks),5)),dtype=int)
    selections = {'height':sorted(picks[:5])}
    if len(options) and d in templates:
        gaps = np.diff(options,axis=1)
        shape = gaps/gaps.sum(axis=1,keepdims=True)
        for k,perm in perms.items():
            error = ((shape-templates[d][perm])**2).sum(axis=1)
            selections[k] = list(options[error.argmin()])
    assert selections['height']==list(map(int,oldclips[i]['samples'].split()))
    marks = [int(a['local']) for a in anchors if a['clip']==i]
    assert len(marks)==5 and min(np.diff(sorted(marks)))>=486
    def recovered(ts):
        return sum(any(abs(t-m)<=88 for t in ts) for m in marks)
    for k in methods:
        ts = selections.get(k,[])
        value = measure(x,ts)
        chosen[i,k] = value
        inventory[i,k] = dict(clip=i,day=d,method=k,candidates=len(picks),ceiling=recovered(picks),
                              matched=recovered(ts),complete=int(recovered(ts)==5),refused=int(value is None),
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
summary,details = [],[]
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
        summary.extend(batch[:2])
        summary.append({k:('permuted' if k=='method' else value if k in ('day','panel') else
                           np.mean([r[k] for r in batch[2:]])) for k,value in batch[0].items()})
write('methods',details)
write('summary',summary)
