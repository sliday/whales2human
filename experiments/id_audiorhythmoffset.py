"""Oracle offsets for five-peak search."""
from collections import defaultdict
from itertools import permutations
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np


here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiorhythmoffset-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def measure(x,times):
    if not len(times):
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


def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audiolink','audioblindpulse') else here)/f'id-{key}-{name}.csv',digest)


features = {r['clip']:int(float(r['x39'])) for r in read(here/'id-pooledlag-features.csv',
            '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
source = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
blind = study('audioblindpulse','trials','5e3bca5a08689d61857700e24e0d3112a007dfe8a3dbaaab0be2f77f99a6e8fc')
def key(r):
    return r['query'],r['same'],r['rival']


keys = {key(r) for r in blind if r['arm']=='query' and r['panel']=='screen'}
triples = [r for r in source if key(r) in keys]
assert len(triples)==2656 and sum(r['mixed']=='0' for r in triples)==109


frozen = study('audiorhythmenergy','clips','c67eb845f92f92f7e792296d37489c66e5a0c41a0e40b5ef8a96929fc02b4770')
baseline = study('audiorhythmenergy','summary','a198d5c82525aa28bcc9004b53bf97444b40d34c0ea59e359f9b90242419fef3')
clips = []
values = {}
for r in frozen:
    if r['panel']!='original':
        continue
    i,m,side = r['clip'],r['method'],r['side']
    x,rate = read_pcm(str(paths[i]))
    assert rate==44100 and x.shape[1]==1
    x = x[:,0].astype(float)
    marks = sorted(int(a['local']) for a in anchors if a['clip']==i)
    picks = list(map(int,r['samples'].split()))
    assert len(picks)==len(marks)==5 and min(np.diff(picks))>441 and min(np.diff(marks))>=486
    offsets = {j:t-u for j,u in enumerate(picks) for t in marks if abs(t-u)<=88}
    assert len(offsets)==int(r['matched'])
    shifts = sorted(set(permutations(offsets.values())))
    def move(v):
        ts = picks.copy()
        for j,k in zip(offsets,v):
            ts[j]+=k
        assert min(np.diff(ts))>0
        return ts

    def lag(ts):
        val = measure(x,ts)
        return None if val is None else int(val[0])

    corrected = move(offsets.values())
    controls = [move(v) for v in shifts]
    perm = [lag(ts) for ts in controls]
    raw,oracle,marked = lag(picks),lag(corrected),lag(marks)
    assert raw==(int(r['lag']) if r['lag'] else None)
    assert marked==features[i] and oracle in perm
    if len(offsets)==5:
        assert corrected==marks and oracle==marked
    valid = None not in [raw,oracle,marked,*perm]
    if valid:
        values[i,m,side] = (raw,oracle,np.array(perm),marked)
    clips.append(dict(clip=i,day=r['day'],method=m,side=side,matches=len(offsets),
                      offsets=' '.join(str(offsets.get(j,'-')) for j in range(5)),
                      selected=raw,corrected=oracle,marked=marked,permutations=len(perm),
                      distinct_lags=len(set(perm)),valid=int(valid),
                      overlap_corrected=int(min(np.diff(corrected))<441),
                      overlap_permuted=sum(min(np.diff(ts))<441 for ts in controls),
                      permuted_lags=' '.join(map(str,perm))))
write('clips',clips)


def avg(group,cols=(('day',),('name',),('query',),('earlier','other'))):
    if not cols:
        return np.mean([r['scores'] for r in group],axis=0)
    cells = defaultdict(list)
    for r in group:
        cells[tuple(r[k] for k in cols[0])].append(r)
    return np.mean([avg(g,cols[1:]) for g in cells.values()],axis=0)


def score(lag,a,b):
    diff = abs(lag-features[b])-abs(lag-features[a])
    return np.mean(np.sign(diff)*.5+.5)


summary = []
for m in ('intervals','height'):
    eligible = {i for i in {r['query'] for r in triples} if all((i,m,s) in values for s in ('height','energy'))}
    both = {i for i in eligible if all(r['matches']==5 for r in clips if r['clip']==i and r['method']==m)}
    for side in ('height','energy'):
        meta = {r['clip']:r for r in clips if r['method']==m and r['side']==side}
        complete = {i for i in eligible if meta[i]['matches']==5}
        bank = []
        for r in triples:
            q,a,b = key(r)
            if q in eligible:
                bank.append(dict(r,scores=[score(z,a,b) for z in values[q,m,side]]))
        for omit in ('none','5560'):
            base = [r for r in bank if omit not in (r['name'],r['other'])]
            groups = [('all',eligible),('complete',complete),('incomplete',eligible-complete),('both_complete',both)]
            groups += [(d,{i for i in eligible if meta[i]['day']==d}) for d in sorted({r['day'] for r in triples})]
            for label,ids in groups:
                group = [r for r in base if r['query'] in ids]
                active = {r['query'] for r in group}
                row = dict(method=m,side=side,omit=omit,subset=label,n=len(active),trials=len(group),
                           movable=sum(meta[i]['permutations']>1 for i in active),
                           lag_changes=sum(meta[i]['distinct_lags']>1 for i in active))
                if group:
                    raw,corrected,perm,marked = avg(group)
                    row.update(selected=raw,corrected=corrected,permuted=perm,marked=marked,
                               timing=corrected-raw,residual=marked-corrected,placement=corrected-perm)
                    if omit=='none' and label=='all':
                        old = next(r for r in baseline if r['method']==m and r['panel']=='original'
                                   and r['support']=='common' and r['day']=='all' and r['side']==side)
                        assert len(group)==int(old['trials']) and abs(raw-float(old['x39']))<1e-12
                summary.append(row)
write('summary',summary)
