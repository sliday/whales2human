"""Review budgets for five-peak search."""
from itertools import combinations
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
    with (here/f'id-audiorhythmlist-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


prior = Path(sys.argv[2])
old = read(prior/'id-audioblindpulse-trials.csv','5e3bca5a08689d61857700e24e0d3112a007dfe8a3dbaaab0be2f77f99a6e8fc')
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')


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


orig = Path(sys.argv[3])
frozen = {(r['clip'],r['method']):r for r in read(orig/'id-audiorhythmguard-clips.csv',
    'b9d20ec951739b53e89ca8151c95980d4e40aed8e8ab13a474cc4b5a73ac7694')}
bounds = read(orig/'id-audiorhythmguard-limits.csv','8ab7c34e3c5abab585537976d14d0eafc512133009c32de9a83cfa06db7ca684')
panels = {k:{r['query'] for r in old if r['arm']=='query' and r['panel']==k}
          for k in ('screen','unmixed')}
assert len(panels['screen'])==43 and len(panels['unmixed'])==12
assert panels['unmixed'] < panels['screen']
offers, clips = [], []
for i in sorted(panels['screen']):
    d = frozen[i,'height']['day']
    x,rate = read_pcm(str(paths[i]))
    assert rate==44100 and x.shape[1]==1
    x = x[:,0].astype(float)
    picks = detect(x)
    assert len(picks)==15
    limits = [r for r in bounds if r['day']==d]
    assert len(limits)==5 and all(r['latest']<d for r in limits)
    lo,hi = [np.array([int(r[key]) for r in limits]) for key in ('first_sample','last_sample')]
    ranks = {t:j+1 for j,t in enumerate(picks)}
    options = sorted(combinations(sorted(picks),5),key=lambda s:sum(ranks[t] for t in s))
    seq = np.array(options)
    times = np.column_stack((seq[:,4]-seq[:,0],np.diff(seq,axis=1)))
    feasible = ((lo<=times)&(times<=hi)).all(axis=1)
    marks = sorted(int(a['local']) for a in anchors if a['clip']==i)
    assert len(marks)==5 and min(np.diff(marks))>=486
    matches = (abs(seq[:,:,None]-marks)<=88).any(axis=1)
    for method,idx in [('height',np.arange(len(seq))),('intervals',np.flatnonzero(feasible))]:
        prior = frozen[i,method]
        hits = matches[idx].sum(axis=1)
        full = np.flatnonzero(hits==5)
        assert len(full)<=1 and len(idx)==int(prior['feasible'])
        assert (str(full[0]+1) if len(full) else '')==prior['true_height_rank']
        assert max(hits)==int(prior['ceiling']) and hits[0]==int(prior['matched'])
        assert options[idx[0]]==tuple(map(int,prior['samples'].split()))
        base = dict(clip=i,day=d,unmixed=int(i in panels['unmixed']),method=method)
        seen,positions = set(),set()
        review = []
        for j,index in enumerate(idx[:5],1):
            s = options[index]
            mask = ''.join(str(v+1) for v in np.flatnonzero(matches[index]))
            invalid = any(t<88 or t+353>len(x) or np.ptp(x[t-88:t+353])==0 for t in s)
            review.append(dict(**base,rank=j,samples=' '.join(map(str,s)),annotation_indices=mask,
                               complete=int(len(mask)==5),repeat=int(mask in seen),
                               empty_repeat=int(not mask and mask in seen),
                               repeated_positions=len(positions.intersection(s)),invalid=int(invalid)))
            seen.add(mask)
            positions.update(s)
        offers.extend(review)
        for k in (1,3,5):
            batch = review[:k]
            sums = {c:sum(r[c] for r in batch) for c in ('complete','repeat','empty_repeat','repeated_positions','invalid')}
            clips.append(dict(**base,budget=k,pool=len(idx),possible=len(full),offered=len(batch),
                              unused=k-len(batch),false=len(batch)-sums['complete'],**sums))
write('offers',offers)
write('clips',clips)
summary = []
for panel,ids in panels.items():
    for d in ['all',*sorted({r['day'] for r in clips if r['clip'] in ids})]:
        for k in (1,3,5):
            for m in ('height','intervals'):
                rows = [r for r in clips if r['clip'] in ids and (d=='all' or d==r['day'])
                        and r['budget']==k and r['method']==m]
                sums = {c:sum(r[c] for r in rows) for c in list(rows[0])[5:]}
                assert sums['offered']+sums['unused']==len(rows)*k
                assert sums['false']+sums['complete']==sums['offered']
                summary.append(dict(panel=panel,day=d,budget=k,method=m,queries=len(rows),**sums))
write('summary',summary)
