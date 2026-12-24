"""Exact conditional lag placement within fixed paired partitions."""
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
    with (here/f'id-audioguardnull-{key}.csv').open('w',newline='') as f:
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
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','markambiguity','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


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
from fractions import Fraction
from statistics import median


def cost(i,s,pcm):
    lags = []
    for p in s:
        t = p-offset[i]
        v = pcm[t-88:t+353].astype(float)
        assert len(v)==441
        u = v-v.mean()
        ac = np.correlate(u,u,'full')[440:]
        assert ac[0]>0
        lag = int(np.argmax(abs(ac[89:221])/ac[0]))+89
        assert lag==max(range(89,221),key=lambda j:abs(u[j:]@u[:-j]))
        lags.append(lag)
    return sum(abs(v-median(lags)) for v in lags)


base = {(r['a'],r['b']):r for r in study('audioguardassign','pairs',
        'a486846351d56dedcac43632298ed7b97bc1495868ba173ff6c5b634a28fbad8')
        if r['method']=='joint' and r['pool']=='guard'}
fields = ['either','either_series','either_both','own','series','both']
policies = ['time','lag','uniform','lag_min','lag_max']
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
    n,best,opts = select(A['guard'],B['guard'],True)
    prior = base[a,b]
    assert n==int(oracle[a,b,'guard']['disjoint'])==int(prior['feasible'])
    assert len(opts)==int(prior['optima']) and best==int(prior['cost'])
    assert len({tuple(sorted(s+t)) for s,t in opts})==1
    groups = defaultdict(list)
    costs = {}
    for s,t in opts:
        groups[tuple(sorted((s,t)))].append((s,t))
        costs[s,t] = cost(a,s,x)+cost(b,t,y)
    assert len(groups)==int(prior['partitions'])
    assert all(len({costs[z] for z in g})==1 for g in groups.values())
    chosen = sorted(z for z in opts if costs[z]==min(costs.values()))
    residual = len({tuple(sorted(z)) for z in chosen})
    outcomes = {z:score(a,b,*z) for z in opts}
    assert all(int(prior[k])==v for k,v in outcomes[opts[0]].items())
    record = dict(day=day[a],a=a,b=b,ordered=len(opts),partitions=len(groups),
                  time_cost=costs[opts[0]],lag_cost=costs[chosen[0]],ordered_left=len(chosen),
                  partitions_left=residual,changed=int(opts[0]!=chosen[0]))
    for f in fields:
        record['time_'+f] = outcomes[opts[0]][f]
        record['lag_'+f] = outcomes[chosen[0]][f]
        record['uniform_'+f] = sum(Fraction(sum(outcomes[z][f] for z in g),len(g)) for g in groups.values())/len(groups)
        record['lag_min_'+f] = min(outcomes[z][f] for z in chosen)
        record['lag_max_'+f] = max(outcomes[z][f] for z in chosen)
    # Orientations of the same partition always have the same lag cost.
    # Retain the earliest ordered representative and sort in tie order.
    reps = sorted(min(g) for g in groups.values())
    centers = sorted(sum(reps[0],()))
    mapping = {}
    for s,t in reps:
        for i,seq,pcm in ((a,s,x),(b,t,y)):
            for p in seq:
                u = p-offset[i]
                cut = pcm[u-88:u+353].tobytes()
                assert mapping.setdefault(p,cut)==cut
    lags = []
    for p in centers:
        v = np.frombuffer(mapping[p],dtype=np.int16).astype(float)
        v -= v.mean()
        lags.append(89+int(np.argmax(np.abs(np.correlate(v,v,'full')[529:661])/(v@v))))
    table = np.zeros(1024,dtype=np.int16)
    for indices in combinations(range(10),5):
        seq = sorted(lags[j] for j in indices)
        table[sum(1<<j for j in indices)] = sum(seq[3:])-sum(seq[:2])
    table = table+table[::-1]
    subsets = [[centers.index(p) for p in s] for s,t in reps]
    assert all(table[sum(1<<j for j in ids)]==costs[z] for ids,z in zip(subsets,reps))
    results.append((record,subsets,table,[outcomes[z] for z in reps]))

from itertools import permutations,islice
from math import factorial,prod
from collections import Counter
observed = {(r['a'],r['b']):r for r in study('audioguardpartition','pairs',
            '8e21f6d560c05527f036debec6f4aa28cee23581177cf53543acaafcfcd3c427')}
N = factorial(10)
hist = [Counter() for _ in results]
ties = [0]*len(results)
for record,_,_,_ in results:
    assert all(str(v)==observed[record['a'],record['b']][k] for k,v in record.items())
perm = permutations(range(10))
while True:
    block = b''.join(map(bytes,islice(perm,65536)))
    if not block:
        break
    ix = np.frombuffer(block,dtype=np.uint8).reshape(-1,10)
    bits = np.left_shift(np.int16(1),ix.astype(np.int16)).T.copy()
    for i,(_,subsets,table,_) in enumerate(results):
        if len(subsets)==1:
            hist[i][0] += len(ix)
            continue
        scores = np.stack([table[bits[a]+bits[b]+bits[c]+bits[d]+bits[e]] for a,b,c,d,e in subsets])
        votes = np.bincount(scores.argmin(axis=0),minlength=len(subsets))
        ties[i] += int(((scores==scores.min(axis=0)).sum(axis=0)>1).sum())
        hist[i].update({j:int(n) for j,n in enumerate(votes)})

def combine(x,y):
    result = Counter()
    for a,n in x.items():
        for b,m in y.items():
            if n*m:
                result[a+b] += n*m
    return result


details,summary = [],[]
for i,(rec,subs,_,out) in enumerate(results):
    assert sum(hist[i].values())==N
    for j,item in enumerate(out):
        details.append(dict(a=rec['a'],b=rec['b'],day=rec['day'],tie_order=j+1,partitions=len(subs),
                            chosen=hist[i][j],total=N,any_minimum_tie=ties[i],**item))
write('weights',details)
dates = sorted({r['day'] for r,_,_,_ in results})
for part in ['all','multiple',*dates,*['omit '+d for d in dates],*[r['a']+'-'+r['b'] for r,_,_,_ in results]]:
    indices = [i for i,(r,s,_,_) in enumerate(results) if part in ('all',r['day'],r['a']+'-'+r['b'])
               or (part=='multiple' and len(s)>1) or (part.startswith('omit ') and part[5:]!=r['day'])]
    for f in fields:
        dist = Counter({0:1})
        actual = old = uniform = 0
        for i in indices:
            r,s,_,out = results[i]
            actual += r['lag_'+f]
            old += r['time_'+f]
            uniform += r['uniform_'+f]
            pool = Counter()
            for j,item in enumerate(out):
                pool[item[f]] += hist[i][j]
            dist = combine(dist,pool)
        assert sum(dist.values())==N**len(indices)
        expectation = Fraction(sum(k*v for k,v in dist.items()),sum(dist.values()))
        upper = Fraction(sum(v for k,v in dist.items() if k>=actual),sum(dist.values()))
        summary.append(dict(subset=part,metric=f,pairs=len(indices),actual=actual,time=old,uniform=uniform,
                       expectation=str(expectation),mean=float(expectation),minimum=min(dist),maximum=max(dist),
                       tail=upper,upper=float(upper),informative=len(dist)>1))
write('summary',summary)

# Post-score cross-check. The observed swap total equals the sum of
# pairwise maxima, so its upper tail must equal their joint mass.
primary = summary[0]
assert primary['actual']==primary['maximum']
assert primary['tail']==prod(
    Fraction(sum(hist[i][j] for j,v in enumerate(out) if v['either']==r['lag_either']),N)
    for i,(r,_,_,out) in enumerate(results))
