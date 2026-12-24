"""Integrated energy for five-peak search."""
from collections import defaultdict
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from datetime import datetime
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
    with (here/f'id-audiorhythmenergy-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')


lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def detect(x):
    y = abs(sosfiltfilt(sos,x))
    candidates = find_peaks(y)[0]

    energy = np.convolve(y*y,np.ones(177),mode='same')
    for t in (0,88,len(y)//2,len(y)-1):
        assert np.isclose(energy[t],sum(y[max(t-88,0):t+89]**2),rtol=1e-12,atol=0)
    for side,score in [('height',y),('energy',energy)]:
        blocked = np.zeros(len(y),bool)
        picks = []
        for t in candidates[np.argsort(-score[candidates],kind='stable')]:
            if not blocked[t]:
                picks.append(int(t))
                blocked[max(t-441,0):t+442] = True
        assert min(np.diff(sorted(picks)))>441
        yield side,picks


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


transfer = study('audiorhythmtransfer','clips','eb57d8b0c25d9deaaea2f3918b2ab354bd4490af9948804802e7f3695e985540')
guard = study('audiorhythmguard','clips','b9d20ec951739b53e89ca8151c95980d4e40aed8e8ab13a474cc4b5a73ac7694')
old = {(r['clip'],r['method']):r for r in study('audiorhythmlist','clips',
       '8fd7c63a3893bbf8377e74d1c8737d0c5adf96d08c5859b5d45a0b5c1558e9df') if r['budget']=='5'}
primary = [r for r in transfer if r['day'] in ('2005-01-26','2005-02-17')]
frozen = {(r['clip'],r['method']):r for r in primary+guard}
assert len({r['clip'] for r in primary})==15 and len(old)==86
assert len({i for i,m in frozen})==58
table = Path(sys.argv[1])/'S01/DominicaCodas.csv'
raw = dict(enumerate(read(table,'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
batches,history = defaultdict(list),{}
for line,r in raw.items():
    n = int(r['nClicks'])
    gaps = tuple(D(r[f'ICI{k}']) for k in range(1,n))
    date = r['iso'] = datetime.strptime(r['Date'].replace('-', '/'),'%d/%m/%Y').date().isoformat()
    if n>=2:
        batches[date,n].append((line,gaps))
    if n==5 and r['CodaType']=='1+1+3' and min(gaps)>0 and D(r['Duration'])>0:
        history[line] = (D(r['Duration']),*gaps)
bad = set()
pairs = 0
for batch in batches.values():
    for (i,g),(j,h) in combinations(batch,2):
        if all(abs(a-b)<D('.002') for a,b in zip(g,h)):
            bad.update((i,j))
            pairs += 1
assert (len(raw),pairs,len(bad))==(8719,498,861)
clips = []
for i in sorted({i for i,m in frozen}):
    d = frozen[i,'height']['day']
    panel = 'original' if (i,'height') in old else 'transfer'
    past = [history[j] for j in history if raw[j]['iso']<d and j not in bad]
    values = list(zip(*past))
    lo = np.array([int((min(col)*44100).to_integral_value(rounding=ROUND_CEILING)) for col in values])
    hi = np.array([int((max(col)*44100).to_integral_value(rounding=ROUND_FLOOR)) for col in values])
    x,rate = read_pcm(str(paths[i]))
    assert rate==44100 and x.shape[1]==1
    x = x[:,0].astype(float)

    marks = sorted(int(a['local']) for a in anchors if a['clip']==i)
    assert len(marks)==5 and min(np.diff(marks))>=486
    for side,survivors in detect(x):
        picks = survivors[:15]
        retained = int((abs(np.array(survivors)[:,None]-marks)<=88).any(axis=0).sum())
        capped = int((abs(np.array(picks)[:,None]-marks)<=88).any(axis=0).sum())
        assert len(picks)==15
        ranks = {t:j+1 for j,t in enumerate(picks)}
        seq = np.array(sorted(combinations(sorted(picks),5),key=lambda s:sum(ranks[t] for t in s)))
        times = np.column_stack((seq[:,4]-seq[:,0],np.diff(seq,axis=1)))
        spaced = (times[:,1:]>441).all(axis=1)
        guarded = ((lo<=times)&(times<=hi)).all(axis=1)
        matches = (abs(seq[:,:,None]-marks)<=88).any(axis=1).sum(axis=1)
        for method,valid in [('height',spaced),('intervals',spaced&guarded)]:
            idx = np.flatnonzero(valid)
            ts = seq[idx[0]] if len(idx) else []
            value = measure(x,ts)
            hit = int(matches[idx[0]]) if len(idx) else 0
            ceiling = int(max(matches[idx],default=0))
            if side=='height':
                prior = frozen[i,method]
                assert len(idx)==int(prior['feasible']) and ceiling==int(prior['ceiling'])
                assert hit==int(prior['matched']) and int(value is None)==int(prior['refused'])
                if panel=='original':
                    assert tuple(ts)==tuple(map(int,prior['samples'].split()))
            clips.append(dict(panel=panel,clip=i,day=d,method=method,side=side,
                        survivor_marks=retained,survivor_full=int(retained==5),
                        pool_marks=capped,pool_full=int(capped==5),missing=5-hit,
                        feasible=len(idx),empty=int(not len(idx)),ceiling=ceiling,possible=int(ceiling==5),
                        matched=hit,complete=int(hit==5),refused=int(value is None),
                        lag='' if value is None else value[0],samples=' '.join(map(str,ts)),
                        pool=' '.join(map(str,picks))))
write('clips',clips)
features = {r['clip']:int(float(r['x39'])) for r in read(here/'id-pooledlag-features.csv',
            '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
source = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
blind = study('audioblindpulse','trials','5e3bca5a08689d61857700e24e0d3112a007dfe8a3dbaaab0be2f77f99a6e8fc')
previous = study('audiorhythmguard','summary','22de0ad0c14219aecfb6db9e5b1ef90726d672effb0c628a07f8e0d029948c75')
def key(r):
    return r['query'],r['same'],r['rival']


keys = {key(r) for r in blind if r['arm']=='query' and r['panel']=='screen'}
triples = [r for r in source if key(r) in keys]
assert len(triples)==2656 and sum(r['mixed']=='0' for r in triples)==109


def avg(group,lags,cols=(('day',),('name',),('query',),('earlier','other'))):
    if not cols:
        scores = []
        for r in group:
            q,a,b = key(r)
            if lags[q]=='':
                scores.append(0)
            else:
                diff = abs(lags[q]-features[b])-abs(lags[q]-features[a])
                scores.append(.5 if diff==0 else int(diff>0))
        return np.mean(scores)
    cells = defaultdict(list)
    for r in group:
        cells[tuple(r[k] for k in cols[0])].append(r)
    return np.mean([avg(g,lags,cols[1:]) for g in cells.values()])


summary = []
for panel in ('original','transfer','unmixed'):
    trials = [r for r in triples if panel=='original' or (panel=='unmixed' and r['mixed']=='0')]
    ids = {r['query'] for r in trials}
    base = [r for r in clips if r['clip'] in ids or panel==r['panel']=='transfer']
    assert len(base)==4*dict(original=43,transfer=15,unmixed=12)[panel]
    for d in ['all',*sorted({r['day'] for r in base})]:
        group = [r for r in trials if d in ('all',r['day'])]
        for m in ('intervals','height'):

            block = [r for r in base if d in ('all',r['day']) and r['method']==m]
            common = {r['clip'] for r in block} - {r['clip'] for r in block if r['refused']}
            for support in ('all','common'):
                current = [r for r in group if support=='all' or r['query'] in common]
                for side in ('height','energy'):
                    rows = [r for r in block if r['side']==side and (support=='all' or r['clip'] in common)]
                    sums = {k:sum(r[k] for r in rows) for k in list(block[0])[5:-3]}
                    lags = {r['clip']:r['lag'] for r in rows}
                    score = avg(current,lags) if current else ''
                    if group and side=='height' and support=='all':
                        tag = 'screen' if panel=='original' else panel
                        prev = next(r for r in previous if r['panel']==tag and r['method']==m and r['day']==d)
                        assert abs(score-float(prev['lag']))<1e-12
                    summary.append(dict(panel=panel,day=d,method=m,support=support,side=side,n=len(rows),**sums,
                                     trials=len(current),retained=sum(lags[r['query']]!='' for r in current),x39=score))
write('summary',summary)
