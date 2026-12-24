"""Select two disjoint series by total admission rank."""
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
    with (here/f'id-audioguardassign-{key}.csv').open('w',newline='') as f:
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


def choices(i,x):
    rank = {p+offset[i]:n for n,p in enumerate(detect(x.astype(float)),1)}
    seq = sorted(p-offset[i] for p in rank)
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
    return {k:sorted((sum(rank[p] for p in s),s) for s in rows) for k,rows in pool.items()}


def hits(t,i):
    return sum(any(abs(p-u)<=88 for u in ticks[i]) for p in t)


def select(A,B,joint):
    # Rank strata of second crop tuples, intersected with disjointness masks.
    costs = sorted({v for v,t in B})
    strata = {v:sum(1<<j for j,(u,t) in enumerate(B) if u==v) for v in costs}
    masks = {p:sum(1<<j for j,(_,t) in enumerate(B) if min(abs(p-u) for u in t)>=441)
             for p in {u for _,s in A for u in s}} if joint else {}
    best = 1000
    opts = []
    count = 0
    for v,s in A:
        allowed = (1<<len(B))-1
        if joint:
            for p in s:
                allowed &= masks[p]
        count += allowed.bit_count()
        if not allowed:
            continue
        w = next(w for w in costs if strata[w]&allowed)
        if v+w<best:
            opts.clear()
            best = v+w
        if v+w==best:
            good = strata[w]&allowed
            while good:
                bit = good & -good
                opts.append((s,B[bit.bit_length()-1][1]))
                good -= bit
    # Second pass uses sorted ten-center gaps and rank lower bounds.
    check = []
    limit = 1000
    for v,s in A:
        for w,t in B:
            if v+w>limit:
                break
            u = sorted(s+t)
            if joint and any(y-x<441 for x,y in zip(u,u[1:])):
                continue
            if v+w<limit:
                check.clear()
                limit = v+w
            check.append((s,t))
    assert limit==best and sorted(opts)==sorted(check)
    return count,best,sorted(opts)


def score(a,b,s,t):
    # Each series has spacing greater than twice tolerance.
    own = hits(s,a),hits(t,b)
    rev = hits(s,b),hits(t,a)
    pts = sorted(set(s+t))
    goals = sorted(ticks[a]+ticks[b])
    n = 0
    for p in pts:
        while goals and goals[0]<p-88:
            goals.pop(0)
        if goals and goals[0]<=p+88:
            goals.pop(0)
            n += 1
    return dict(own=sum(own),series=own.count(5),both=int(sum(own)==10),
                either=max(sum(own),sum(rev)),either_series=max(own.count(5),rev.count(5)),
                either_both=int(max(sum(own),sum(rev))==10),points=len(pts),unpartitioned=n)


oracle = {(r['a'],r['b'],r['pool']):r for r in study('audioguarddual','pairs',
          '5223115cd8f95b6029051e4dabbeb01af9038477650d6917c8d06afaf554db2f')}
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
    A,B = choices(a,x),choices(b,y)
    assert int(a)<int(b)
    for k in ('free','guard'):
        for method in ('independent','joint'):
            joint = method=='joint'
            n,best,opts = select(A[k],B[k],joint)
            if joint:
                assert len(A[k])==int(oracle[a,b,k]["first"]) and len(B[k])==int(oracle[a,b,k]["second"])
                assert n==int(oracle[a,b,k]['disjoint'])
            else:
                assert opts[0][0]==opts[0][1]
            scores = [score(a,b,s,t) for s,t in opts] or [score(a,b,(),())]
            rec = dict(day=day[a],a=a,b=b,pool=k,method=method,refused=int(not opts),
                       feasible=n,cost=best if opts else '',optima=len(opts),
                       partitions=len({tuple(sorted((s,t))) for s,t in opts}),
                       unions=len({tuple(sorted(s+t)) for s,t in opts}))
            for field,value in scores[0].items():
                rec[field] = value
                rec[field+'_min'] = min(r[field] for r in scores)
                rec[field+'_max'] = max(r[field] for r in scores)
            if joint:
                assert rec['own_max']<=int(oracle[a,b,k]['best_total'])
            results.append(rec)
write('pairs',results)
summary = []
for k in ('free','guard'):
    for method in ('independent','joint'):
        for d in ['all',*sorted({r['day'] for r in results})]:
            rows = [r for r in results if r['pool']==k and r['method']==method and (d=='all' or d==r['day'])]
            item = dict(day=d,pool=k,method=method,pairs=len(rows),ties=sum(r['optima']>1 for r in rows),
                        other_partitions=sum(r['partitions']>1 for r in rows),other_unions=sum(r['unions']>1 for r in rows))
            for field in ('refused',*scores[0].keys()):
                item[field] = sum(r[field] for r in rows)
                if field!='refused':
                    for suffix in ('_min','_max'):
                        item[field+suffix] = sum(r[field+suffix] for r in rows)
            summary.append(item)
write('summary',summary)
