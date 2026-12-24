"""Resolve fixed-center rank ties with single-window lag dispersion."""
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
    with (here/f'id-audioguardearly-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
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
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','markambiguity','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


pairs = [r for r in study('audioguardceiling','classes',
         '0bd87c3d25b70bb00c992ce0be05abbaef30ea708c1e1101fa6c0387805d2c2e')
         if r['method']=='height' and r['mode']=='ordered' and r['batch']=='all']
early = '2005-01-23'
assert len(pairs)==18 and sum(r['dates']==early for r in pairs)==5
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
    rows = [tuple(s+offset[i] for s in t) for t in combinations(candidates,5)]
    return sorted((sum(rank[p] for p in s),s) for s in rows)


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
from fractions import Fraction
from statistics import median


from functools import lru_cache


@lru_cache(None)
def peak(v):
    u = np.frombuffer(v,dtype=np.int16).astype(float)
    u -= u.mean()
    ac = np.correlate(u,u,'full')[440:]
    assert ac[0]>0
    lag = int(np.argmax(abs(ac[89:221])/ac[0]))+89
    assert lag==max(range(89,221),key=lambda j:abs(u[j:]@u[:-j]))
    return lag


def cost(i,s,pcm):
    lags = []
    for p in s:
        t = p-offset[i]
        v = pcm[t-88:t+353]
        assert len(v)==441 and v.dtype==np.int16
        lags.append(peak(v.tobytes()))
    return sum(abs(v-median(lags)) for v in lags)


base = {(r['a'],r['b']):r for r in study('audioguardassign','pairs',
        'a486846351d56dedcac43632298ed7b97bc1495868ba173ff6c5b634a28fbad8')
        if r['method']=='joint' and r['pool']=='free'}
fields = ['either','either_series','either_both','own','series','both']
policies = ['time','lag','uniform','lag_min','lag_max']
for r in pairs:
    a,b = r['clips'].split()
    d = r['dates']
    assert clock[a]==clock[b]
    x,y = [read_pcm(str(paths[i]))[0][:,0] for i in (a,b)]
    l,h = max(offset[a],offset[b]),min(offset[a]+len(x),offset[b]+len(y))
    assert h>l
    assert np.array_equal(x[l-offset[a]:h-offset[a]],y[l-offset[b]:h-offset[b]])
    for i,t in [(a,x),(b,y)]:
        assert len(ticks[i])==5 and min(np.diff(ticks[i]))>=486
        assert all(176<=u-offset[i]<=len(t)-441 for u in ticks[i])
    A,B = choices(a,x),choices(b,y)
    assert int(a)<int(b)
    assert A[0][1]==B[0][1]
    n,best,opts = select(A,B,True)
    prior = base.get((a,b))
    assert bool(prior)==(d!=early)
    if prior:
        assert n==int(oracle[a,b,'free']['disjoint'])==int(prior['feasible'])
        assert len(opts)==int(prior['optima']) and best==int(prior['cost'])
    unions = {tuple(sorted(s+t)) for s,t in opts}
    fixed = tuple(sorted(opts[0][0]+opts[0][1]))
    opts = [z for z in opts if tuple(sorted(z[0]+z[1]))==fixed]
    def feasible(i,j):
        sa = [s for _,s in A if hits(s,i)==5]
        sb = [t for _,t in B if hits(t,j)==5]
        return int(any(min(abs(p-q) for p in s for q in t)>=441 for s in sa for t in sb))
    own_full,reverse_full = feasible(a,b),feasible(b,a)
    if prior:
        assert own_full==int(oracle[a,b,'free']['exact'])
    groups = defaultdict(list)
    costs = {}
    for s,t in opts:
        groups[tuple(sorted((s,t)))].append((s,t))
        costs[s,t] = cost(a,s,x)+cost(b,t,y)
    assert not prior or len(groups)==int(prior['partitions'])
    assert all(len({costs[z] for z in g})==1 for g in groups.values())
    chosen = sorted(z for z in opts if costs[z]==min(costs.values()))
    residual = len({tuple(sorted(z)) for z in chosen})
    outcomes = {z:score(a,b,*z) for z in opts}
    assert not prior or all(int(prior[k])==v for k,v in outcomes[opts[0]].items())
    record = dict(day=d,unions=len(unions),pool_own=own_full,pool_swap=max(own_full,reverse_full),
                  fixed_ceiling=outcomes[opts[0]]['unpartitioned'],
                  partition_ceiling=max(v['either'] for v in outcomes.values()),
                  partition_full=max(v['either_both'] for v in outcomes.values()),a=a,b=b,ordered=len(opts),partitions=len(groups),
                  time_cost=costs[opts[0]],lag_cost=costs[chosen[0]],ordered_left=len(chosen),
                  partitions_left=residual,changed=int(opts[0]!=chosen[0]))
    for f in fields:
        record['time_'+f] = outcomes[opts[0]][f]
        record['lag_'+f] = outcomes[chosen[0]][f]
        record['uniform_'+f] = sum(Fraction(sum(outcomes[z][f] for z in g),len(g)) for g in groups.values())/len(groups)
        record['lag_min_'+f] = min(outcomes[z][f] for z in chosen)
        record['lag_max_'+f] = max(outcomes[z][f] for z in chosen)
    results.append(record)
write('pairs',results)
summary = []
dates = sorted({r['day'] for r in results})
for d in ['later',*dates,*['omit '+r['a'] for r in results if r['day']==early]]:
    pool = [r for r in results if (d=='later' and r['day']!=early) or d==r['day'] or
            (d.startswith('omit ') and r['day']==early and d[5:]!=r['a'])]
    for policy in policies:
        out = dict(subset=d,policy=policy,pairs=len(pool),ties=sum(r['ordered_left']>1 for r in pool),
                   ambiguous=sum(r['partitions_left']>1 for r in pool),changed=sum(r['changed'] for r in pool))
        for key in ('pool_own','pool_swap','fixed_ceiling','partition_ceiling','partition_full'):
            out[key] = sum(r[key] for r in pool)
        for f in fields:
            out[f] = sum(r[policy+'_'+f] for r in pool)
        summary.append(out)
write('summary',summary)
