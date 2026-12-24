"""Review budgets for five-peak search."""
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
    with (here/f'id-audiorhythmunique-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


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



def study(key,name,digest):
    return read(here/f'id-{key}-{name}.csv',digest)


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
offers, clips = [], []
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
    picks = detect(x)
    assert len(picks)==15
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
        assert max(hits)==int(prior['ceiling']) and hits[0]==int(prior['matched'])
        if panel=='original':
            assert options[idx[0]]==tuple(map(int,prior['samples'].split()))
        original_hit = int(any(hits[:5]==5))
        for rule in ('first','diverse'):
            base = dict(panel=panel,clip=i,day=d,method=method,rule=rule)
            seen,positions = set(),set()
            review,retained = [],[]
            for rank,index in enumerate(idx,1):
                s = options[index]
                if rule=='diverse' and any(len(p.intersection(s))>=4 for p in retained):
                    continue
                retained.append(set(s))
                j = len(retained)
                mask = ''.join(str(v+1) for v in np.flatnonzero(matches[index]))
                invalid = any(t<88 or t+353>len(x) or np.ptp(x[t-88:t+353])==0 for t in s)
                review.append(dict(**base,rank=j,samples=' '.join(map(str,s)),annotation_indices=mask,
                                   complete=int(len(mask)==5),repeat=int(mask in seen),
                                   empty_repeat=int(not mask and mask in seen),
                                   repeated_positions=len(positions.intersection(s)),invalid=int(invalid)))
                seen.add(mask)
                positions.update(s)
                review[-1]['pool_rank'] = rank
                if j==5:
                    break
            offers.extend(review)
            sums = {c:sum(r[c] for r in review) for c in ('complete','repeat','empty_repeat','repeated_positions','invalid')}
            delta = sums['complete']-original_hit
            row = dict(**base,pool=len(idx),possible=len(full),offered=len(review),unused=5-len(review),
                       false=len(review)-sums['complete'],**sums,gain=int(delta>0),loss=int(delta<0),
                       skipped=rank-len(review))
            if panel=='original' and rule=='first':
                for key in row.keys() & old[i,method].keys():
                    assert str(row[key])==old[i,method][key]
            clips.append(row)
write('offers',offers)
write('clips',clips)
summary = []
for panel in ('transfer','original'):
    subset = [r for r in clips if r['panel']==panel]
    for d in ['all',*sorted({r['day'] for r in subset})]:
        for m in ('intervals','height'):
            for rule in ('first','diverse'):
                rows = [r for r in subset if r['method']==m and r['rule']==rule and d in ('all',r['day'])]
                sums = {c:sum(r[c] for r in rows) for c in list(rows[0])[5:]}
                assert sums['offered']+sums['unused']==len(rows)*5
                assert sums['false']+sums['complete']==sums['offered']
                summary.append(dict(panel=panel,day=d,method=m,rule=rule,queries=len(rows),**sums))
write('summary',summary)
