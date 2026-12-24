"""Within-set acoustic agreement for five-peak search."""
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
    with (here/f'id-audiorhythmcoherence-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
prior = Path(sys.argv[2])
old = read(prior/'id-audioblindpulse-trials.csv','5e3bca5a08689d61857700e24e0d3112a007dfe8a3dbaaab0be2f77f99a6e8fc')
oldclips = {r['clip']:r for r in read(prior/'id-audioblindpulse-clips.csv','e5af30e8fdb84941e73f77712502a23655f516d2632396ed901377cf9cad79d5')}
source = read(Path(sys.argv[3]),'0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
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


keys = ('query','same','rival')
witness = {tuple(r[k] for k in keys):r for r in old if r['arm']=='query' and r['panel']=='screen'}
panel = [r for r in source if tuple(r[k] for k in keys) in witness]
assert len(panel)==2656 and all(r['kind']=='1+1+3' for r in panel)
queries = {r['query']:r['day'] for r in panel}
assert len(queries)==43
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


orig = Path(sys.argv[4])
frozen = {r['clip']:r for r in read(orig/'id-audiorhythmguard-clips.csv',
    'b9d20ec951739b53e89ca8151c95980d4e40aed8e8ab13a474cc4b5a73ac7694') if r['method']=='intervals'}
bounds = read(orig/'id-audiorhythmguard-limits.csv','8ab7c34e3c5abab585537976d14d0eafc512133009c32de9a83cfa06db7ca684')
previous = read(orig/'id-audiorhythmguard-summary.csv','22de0ad0c14219aecfb6db9e5b1ef90726d672effb0c628a07f8e0d029948c75')
methods = ['original','uniform','amplitude','agreement']
chosen,inventory = {},{}
for i,d in sorted(queries.items()):
    x,rate = read_pcm(str(paths[i]))
    assert rate==44100 and x.shape[1]==1
    x = x[:,0].astype(float)
    picks = detect(x)
    assert len(picks)==15
    limits = [r for r in bounds if r['day']==d]
    assert all(r['latest']<d for r in limits)
    lo,hi = [np.array([int(r[key]) for r in limits]) for key in ('first_sample','last_sample')]
    single = {t:measure(x,[t]) for t in picks}
    ranks = {t:j+1 for j,t in enumerate(picks)}
    options = []
    for seq in combinations(sorted(picks),5):
        times = np.r_[seq[-1]-seq[0],np.diff(seq)]
        if ((lo<=times)&(times<=hi)).all():
            options.append(seq)
    options.sort(key=lambda seq:sum(ranks[t] for t in seq))
    assert len(options)==int(frozen[i]['feasible'])
    assert options[0]==tuple(map(int,frozen[i]['samples'].split()))
    valid = [s for s in options if all(single[t] is not None for t in s)]
    cosine = {s:np.median([single[t][1]@single[u][1] for t,u in combinations(s,2)]) for s in valid}
    selected = [options[:1],valid,valid[:1],[max(valid,key=cosine.get)] if valid else []]
    marks = [int(a['local']) for a in anchors if a['clip']==i]
    assert len(marks)==5 and min(np.diff(sorted(marks)))>=486
    matches = {s:sum(any(abs(t-m)<=88 for t in s) for m in marks) for s in options}
    values = {s:measure(x,s) for s in options}
    for k,seqs in zip(methods,selected):
        chosen[i,k] = [values[s] for s in seqs] or [None]
        best = max((matches[s] for s in (options if k=='original' else valid)),default=0)
        scores = [matches[s] for s in seqs] or [0]
        inventory[i,k] = dict(clip=i,day=d,method=k,feasible=len(options if k=='original' else valid),
                         ceiling=best,possible=int(best==5),matched=np.mean(scores),
                         complete=np.mean(np.array(scores)==5),
                         refused=np.mean([v is None for v in chosen[i,k]]),
                         samples=' '.join(map(str,seqs[0])) if len(seqs)==1 else '',
                         median=np.mean([cosine[s] for s in seqs]) if seqs and seqs[0] in cosine else '')
write('clips',list(inventory.values()))


def compare(z,u,v):
    if z is None:
        return [0,0,1]
    return [credit(abs(z[0]-v[0])-abs(z[0]-u[0])),credit(z[1]@(u[1]-v[1])),0]


for r in panel:
    q,a,b = (r[k] for k in keys)
    r['scores'] = np.array([np.mean([compare(z,ref[a],ref[b]) for z in chosen[q,k]],axis=0)
                            for k in methods])
details = []
for tag,subset in [('screen',panel),('unmixed',[r for r in panel if r['mixed']=='0'])]:
    assert len(subset)==(2656 if tag=='screen' else 109)
    dates = sorted({r[key] for r in subset for key in ('day','earlier')})
    names = sorted({r[key] for r in subset for key in ('name','other')})
    groups = [('all','all',subset)]
    groups += [('day',d,[r for r in subset if r['day']==d]) for d in sorted({r['day'] for r in subset})]
    groups += [('omit_date',d,[r for r in subset if d not in (r['day'],r['earlier'])]) for d in dates]
    groups += [('omit_name',n,[r for r in subset if n not in (r['name'],r['other'])]) for n in names]
    for what,d,group in groups:
        ids = sorted({r['query'] for r in group})
        results = avg(group) if group else None
        for j,k in enumerate(methods):
            bag = [inventory[i,k] for i in ids]
            row = dict(panel=tag,split=what,value=d,method=k,clips=len(ids),trials=len(group),
                       **{c:sum(r[c] for r in bag) for c in ('feasible','ceiling','possible','matched','complete','refused')},
                       retained=sum(1-r['scores'][j,2] for r in group),
                       lag=results[j,0] if group else '',profile=results[j,1] if group else '')
            details.append(row)
            if k=='original' and what in ('day','all'):
                oldrow = next(z for z in previous if z['panel']==tag and z['day']==d and z['method']=='intervals')
                for c in ('matched','complete','refused','lag','profile'):
                    assert abs(float(oldrow[c])-row[c])<1e-12
write('summary',details)
