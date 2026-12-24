"""Exact feasibility of two disjoint five-window series."""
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
    with (here/f'id-audioguarddual-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from datetime import datetime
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
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(Path(sys.argv[1])/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
dc = read(Path(sys.argv[1])/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
days = {}
history = {}
batches = defaultdict(list)
for line,r in enumerate(dc,2):
    date = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
    days[line] = date
    n = int(r['nClicks'])
    gaps = tuple(D(r[f'ICI{k}']) for k in range(1,n))
    if n>=2:
        batches[date,n].append((line,gaps))
    if n==5 and r['CodaType']=='1+1+3' and min(gaps)>0 and D(r['Duration'])>0:
        history[line] = (D(r['Duration']),*gaps)
bad = set()
for batch in batches.values():
    for (i,g),(j,h) in combinations(batch,2):
        if all(abs(a-b)<D('.002') for a,b in zip(g,h)):
            bad.update((i,j))
assert len(bad)==861


def limits(pool):
    fields = list(zip(*(history[j] for j in pool)))
    lo = [int((min(col)*44100).to_integral_value(rounding=ROUND_CEILING)) for col in fields]
    hi = [int((max(col)*44100).to_integral_value(rounding=ROUND_FLOOR)) for col in fields]
    return lo,hi


from collections import Counter
queries = {r['clip'] for r in slots}
day = {i:r['day'] for i,r in meta.items()}
dates = {day[i] for i in queries}
wide = {i for i in day if day[i] in dates and int(meta[i]['line']) in history.keys()-bad}
assert queries<=wide
assert len(wide)==66
pairs = [r for r in study('audioguardduplicate','pairs',
        'ea275032f87113bfa21e97bcde9ff28895e2cf7d808f48e7c29e6e8f5f96010b')
        if r['batch']=='wide' and r['height']==r['guard']=='5']
assert len(pairs)==13
ticks = defaultdict(list)
offset,clock = {},{}
for r in read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    i = r['clip']
    offset[i],clock[i] = int(r['offset']),r['component']
    ticks[i].append(int(r['local'])+offset[i])


def geometry(marks,slack):
    # For equal tolerance bands an inverted adjacent pair can be exchanged.
    ordered = sorted(marks)
    earliest = {0:-10**9}
    for mask in range(1,1<<10):
        chosen = [n for n in range(10) if mask>>n&1]
        z = -10**9
        good = True
        for n in chosen:
            z = max(z+441,ordered[n]-slack)
            good &= z<=ordered[n]+slack
        # Independently try every possible last mark, keeping earliest finish.
        last = min((v for n in chosen if (prev:=mask^(1<<n)) in earliest
                    and (v:=max(earliest[prev]+441,ordered[n]-slack))<=ordered[n]+slack),
                   default=None)
        assert good==(last is not None)
        if good:
            earliest[mask] = last
    return max(mask.bit_count() for mask in earliest)


def choices(i,x):
    seq = sorted(detect(x.astype(float)))
    assert len(seq)==15
    candidates = [s for s in seq if 88<=s<=len(x)-353 and np.ptp(x[s-88:s+353].astype(float))>0]
    prior = [j for j in history if j not in bad and days[j]<day[i]]
    assert prior
    lo,hi = limits(prior)
    pool = {'free':[],'guard':[]}
    for t in combinations(candidates,5):
        row = tuple(s+offset[i] for s in t)
        pool['free'].append(row)
        if all(l<=v<=h for l,v,h in zip(lo,[t[-1]-t[0],*np.diff(t)],hi)):
            pool['guard'].append(row)
    return pool


def hits(t,i):
    return sum(any(abs(p-u)<=88 for u in ticks[i]) for p in t)


def evaluate(a,b,A,B):
    # Bit j denotes an admissible second tuple. A point vetoes any
    # tuple whose center lies less than 441 samples away.
    possible = (1<<len(B))-1
    masks = {p:sum(1<<j for j,t in enumerate(B) if min(abs(p-u) for u in t)>=441)
             for p in {u for s in A for u in s}}
    right = [hits(t,b) for t in B]
    byscore = [sum(1<<j for j,v in enumerate(right) if v==k) for k in range(6)]
    matrix = Counter()
    for s in A:
        allowed = possible
        for p in s:
            allowed &= masks[p]
        n = hits(s,a)
        for k,m in enumerate(byscore):
            matrix[n,k] += (allowed&m).bit_count()
    full = []
    for i,series in [(a,A),(b,B)]:
        pts = sorted({p for s in series for p in s})
        match = [p for u in ticks[i] for p in pts if abs(u-p)<=88]
        assert len(match)<=5
        full.append(tuple(match) if tuple(match) in series else ())
    exact = all(full) and min(abs(p-u) for p in full[0] for u in full[1])>=441
    assert matrix[5,5]==int(exact)
    return dict(first=len(A),second=len(B),complete_first=int(bool(full[0])),complete_second=int(bool(full[1])),
        disjoint=sum(matrix.values()),best_total=max((sum(k) for k,v in matrix.items() if v),default=''),
        best_min=max((min(k) for k,v in matrix.items() if v),default=''),exact=int(exact))


results = []
for r in pairs:
    a,b = r['a'],r['b']
    assert a in wide and b in wide and day[a]==day[b]==r['day'] and clock[a]==clock[b]
    x,y = [read_pcm(str(paths[i]))[0][:,0] for i in (a,b)]
    l,h = max(offset[a],offset[b]),min(offset[a]+len(x),offset[b]+len(y))
    assert h-l==int(r['frames'])>0
    assert np.array_equal(x[l-offset[a]:h-offset[a]],y[l-offset[b]:h-offset[b]])
    for i,t in [(a,x),(b,y)]:
        assert len(ticks[i])==5 and min(np.diff(ticks[i]))>=486
        assert all(176<=u-offset[i]<=len(t)-441 for u in ticks[i])
    marks = ticks[a]+ticks[b]
    record = dict(day=day[a],a=a,b=b,shared=h-l,fixed=geometry(marks,0),shifted=geometry(marks,88),
                  min_distance=min(abs(p-u) for p in ticks[a] for u in ticks[b]))
    A,B = choices(a,x),choices(b,y)
    for k in ('free','guard'):
        out = evaluate(a,b,A[k],B[k])
        assert not out['disjoint'] or out['best_total']<=record['shifted']
        if k=='guard':
            direct = [(hits(s,a),hits(t,b)) for s in A[k] for t in B[k]
                      if min(np.diff(sorted(s+t)))>=441]
            assert len(direct)==out['disjoint']
            assert max(map(sum,direct),default='')==out['best_total']
            assert max(map(min,direct),default='')==out['best_min']
        results.append(dict(record,pool=k,**out))
write('pairs',results)
summary = []
for k in ('free','guard'):
    for d in ['all',*sorted({r['day'] for r in results})]:
        rows = [r for r in results if r['pool']==k and (d=='all' or d==r['day'])]
        summary.append(dict(day=d,pool=k,pairs=len(rows),
            exact_marks=sum(r['fixed']==10 for r in rows),
            tolerant=sum(r['shifted']==10 for r in rows),
            all_marks=sum(r['shifted'] for r in rows),
            clips_complete=sum(r['complete_first']+r['complete_second'] for r in rows),
            any_disjoint=sum(bool(r['disjoint']) for r in rows),
            matched=sum(r['best_total'] or 0 for r in rows),
            both=sum(r['exact'] for r in rows)))
write('summary',summary)
