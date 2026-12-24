"""Exhaustive candidate ranks for five-peak search."""
from collections import defaultdict
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from datetime import datetime
from itertools import combinations, product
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
    with (here/f'id-audiorhythmpool-{key}.csv').open('w',newline='') as f:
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

    ordered = candidates[np.argsort(-y[candidates],kind='stable')]
    blocked = np.zeros(len(x),bool)
    picks = []
    for t in ordered:
        if not blocked[t]:
            picks.append(int(t))
            blocked[max(t-441,0):t+442] = True
    assert min(np.diff(sorted(picks)))>441
    return ordered,picks


def prefix(windows,lo,hi):
    # For every possible first candidate keep the minimum bottleneck
    # rank of a path ending at each candidate of the current window.
    if any(not len(t) for t,r in windows):
        return ''
    start,ranks = windows[0]
    inf = 10**9
    cost = np.full((len(start),len(start)),inf,dtype=int)
    np.fill_diagonal(cost,ranks)
    prev = start
    for j,(t,r) in enumerate(windows[1:],1):
        gap = t[None,:]-prev[:,None]
        valid = (gap>=lo[j]) & (gap<=hi[j])
        cost = np.maximum(np.where(valid,cost[:,:,None],inf).min(axis=1),r)
        prev = t
    span = prev[None,:]-start[:,None]
    result = np.where((span>=lo[0]) & (span<=hi[0]),cost,inf).min()
    return int(result) if result<inf else ''


def check_prefix():
    rng = np.random.default_rng(2542)
    for _ in range(100):
        ranks = rng.permutation(15).reshape(5,3)+1
        windows = [(rng.choice(21,3,replace=False)+j*50,ranks[j]) for j in range(5)]
        lo = np.array([195,44,44,44,44])
        hi = np.array([205,56,56,56,56])
        costs = []
        for seq in product(*(zip(t,r) for t,r in windows)):
            ts,rs = zip(*seq)
            gaps = np.r_[ts[-1]-ts[0],np.diff(ts)]
            if ((lo<=gaps)&(gaps<=hi)).all():
                costs.append(max(rs))
        assert prefix(windows,lo,hi)==min(costs,default='')


check_prefix()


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
    ordered,survivors = detect(x)
    picks = survivors[:15]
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
        if method=='height':
            expected = int(len(full)>0)
        else:
            guarded = int(len(full)>0)

    def windows(order):
        times = np.asarray(order)
        return [(times[idx],idx+1) for mark in marks
                for idx in [np.flatnonzero(abs(times-mark)<=88)]]

    before,after = windows(ordered),windows(survivors)
    assert all(len(t)<=1 for t,r in after)
    def worst(group):
        return max(int(r[0]) for t,r in group) if all(len(r) for t,r in group) else ''

    raw_rank,rank = worst(before),worst(after)
    spacing = np.array([0,442,442,442,442])
    spaced = prefix(before,spacing,np.full(5,len(x)))
    raw_guard = prefix(before,lo,hi)
    spaced_guard = prefix(before,np.maximum(lo,spacing),hi)
    kept_guard = prefix(after,lo,hi)
    failures = []
    if rank:
        times = [t[0] for t,r in after]
        gaps = np.r_[times[-1]-times[0],np.diff(times)]
        failures = [k for k,g in enumerate(gaps) if not lo[k]<=g<=hi[k]]
        assert kept_guard==('' if failures else rank)
        assert spaced
    assert expected==int(bool(rank) and rank<=15)
    assert guarded==int(bool(kept_guard) and kept_guard<=15)
    clips.append(dict(panel=panel,clip=i,day=d,raw_count=len(ordered),survivors=len(survivors),
                      raw_rank=raw_rank,spacing_rank=spaced,raw_guard_rank=raw_guard,
                      spacing_guard_rank=spaced_guard,rank=rank,guard_rank=kept_guard,
                      mark_ranks=' '.join(str(r[0]) if len(r) else '-' for t,r in after),
                      failed_fields=' '.join(map(str,failures)),
                      raw_full=int(bool(raw_rank)),spacing_full=int(bool(spaced)),
                      raw_guard_full=int(bool(raw_guard)),spacing_guard_full=int(bool(spaced_guard)),
                      retained_full=int(bool(rank)),top15=expected,guard15=guarded,
                      guard_full=int(bool(kept_guard)),lost_raw=int(not raw_rank),
                      lost_suppression=int(bool(raw_rank) and not rank),
                      lost_cap=int(bool(rank))-expected,lost_guard=expected-guarded,
                      recoverable=int(bool(kept_guard))-guarded,
                      impossible=int(not kept_guard)))
write('clips',clips)
summary = []
for panel in ('original','transfer'):
    rows = [r for r in clips if r['panel']==panel]
    for d in ['all',*sorted({r['day'] for r in rows})]:
        group = [r for r in rows if d=='all' or d==r['day']]
        totals = {k:sum(r[k] for r in group) for k in list(group[0])[13:]}
        assert sum(totals[k] for k in ('lost_raw','lost_suppression','lost_cap','lost_guard','guard15'))==len(group)
        assert totals['guard15']+totals['recoverable']+totals['impossible']==len(group)
        summary.append(dict(panel=panel,day=d,clips=len(group),**totals))
write('summary',summary)
