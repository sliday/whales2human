"""Enumerate coherent historical lag alternatives at fixed query partitions."""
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
    with (here/f'id-audioguardpairties-{key}.csv').open('w',newline='') as f:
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
frozen = {(r['a'],r['b']):r for r in study('audioguardpartition','pairs',
            '8e21f6d560c05527f036debec6f4aa28cee23581177cf53543acaafcfcd3c427')}
features = {r['clip']:int(float(r['x39'])) for r in read(here/'id-pooledlag-features.csv',
            '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
events = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
cross = {e[k] for e in events if e['different']=='1' and (e['exact']=='1' or e['partial']=='1')
         for k in ('clip1','clip2')}


def peak(i,series,pcm):
    curves = []
    for p in series:
        t = p-offset[i]
        v = pcm[t-88:t+353].astype(float)
        assert len(v)==441
        v -= v.mean()
        ac = np.correlate(v,v,'full')[440:]
        assert ac[0]>0
        curves.append(abs(ac[89:221])/ac[0])
    return int(89+np.mean(curves,axis=0).argmax())


bank = {}
for i,m in meta.items():
    line = int(m['line'])
    if line in history and line not in bad and len(ticks[i])==5 and min(np.diff(ticks[i]))>=486:
        bank[i] = peak(i,ticks[i],read_pcm(str(paths[i]))[0][:,0])
        assert features[i]==bank[i] and day[i]==days[line]
assert len(bank)==115
assert len({(day[i],meta[i]['component']) for i in bank})==len({meta[i]['component'] for i in bank})


from itertools import permutations
def choose(candidates,refs,p,q):
    costs = {(i,j):abs(p-refs[i])+abs(q-refs[j]) for i,j in permutations(sorted(candidates),2)}
    if not costs:
        return (),0,0,'short'
    optimum = min(costs.values())
    top = [ij for ij,v in costs.items() if v==optimum]
    sets = len({tuple(sorted(x)) for x in top})
    if len(top)>1:
        return (),len(top),sets,'roster_tie' if sets>1 else 'orientation_tie'
    return top[0],1,1,'issue'


def credit(s,t,a,b):
    v = [hits(s,a),hits(t,b)]
    return dict(marks=sum(v),series=v.count(5),both=int(sum(v)==10))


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
    assert all(str(v)==frozen[a,b][k] for k,v in record.items())
    s,t = chosen[0]
    p,q = peak(a,s,x),peak(b,t,y)
    first,second = meta[a]['label'],meta[b]['label']
    assert first!=second
    time,swap = credit(s,t,a,b),credit(t,s,a,b)
    target = {first:a,second:b}
    truth = set(target)
    results.append((a,b,s,t,p,q,target))

from itertools import product
from math import prod
previous = {(r['panel'],r['a'],r['drop']):r for r in study('audioguardrejectpair','pairs',
        '4db36aa3d17c71e15cc0991e2983f77326c5c6fe00f7501f25fbc863c48a30ba')
        if r['gate']=='range' and r['omit']=='none' and r['mode']=='blind'}
dates = sorted({day[a] for a,b,*_ in results})
options = defaultdict(set)
count = Counter()
for r in read(Path(sys.argv[1])/'id-markambiguity-sets.csv',
        'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    i = r['clip']
    if i not in bank or day[i]>=dates[-1]:
        continue
    centers = [int(u)+offset[i] for u in r['samples'].split('|')]
    assert len(centers)==5
    v = peak(i,centers,read_pcm(str(paths[i]))[0][:,0])
    assert v==int(float(r['lag']))
    if r['chosen']=='1':
        assert centers==ticks[i] and v==bank[i]
    count[i] += 1
    options[i].add(v)
assert set(options)=={i for i in bank if day[i]<dates[-1]}
assert all(bank[i] in options[i] for i in options)
attainable = []
inventory,components,details,summary,states = [],[],[],[],[]
for panel in ('all','no_cross','unmixed'):
    pool = sorted(i for i in options if panel=='all' or (i not in cross and (panel!='unmixed' or meta[i]['mixed']=='0')))
    names = sorted({meta[i]['label'] for i in pool})
    trajectories = {}
    for label in names:
        parts = defaultdict(list)
        for i in pool:
            if meta[i]['label']==label:
                parts[day[i],meta[i]['component']].append(i)
        daily = defaultdict(list)
        for (d,c),clips in parts.items():
            meds = sorted({median(x) for x in product(*(options[i] for i in clips))})
            components.append(dict(panel=panel,day=d,label=label,component=c,clips=len(clips),
                choices=prod(len(options[i]) for i in clips),medians=' '.join(map(str,meds))))
            daily[d].append(meds)
        earlier = sorted(daily)
        triples = [sorted({(median(z),min(z),max(z)) for z in product(*daily[d])}) for d in earlier]
        byname = set()
        for seq in product(*triples):
            path = []
            for date in dates:
                prior = [row for d,row in zip(earlier,seq) if d<date]
                path.append((median(m for m,l,h in prior),min(l for m,l,h in prior),max(h for m,l,h in prior)) if prior else ())
            byname.add(tuple(path))
        trajectories[label] = sorted(byname)
        for j,date in enumerate(dates):
            for m,l,h in sorted({p[j] for p in byname if p[j]}):
                states.append(dict(panel=panel,day=date,label=label,template=m,low=l,high=h))
    n = prod(map(len,trajectories.values()))
    inventory.append(dict(panel=panel,clips=len(pool),ambiguous=sum(count[i]>1 for i in pool),
        lag_changes=sum(len(options[i])>1 for i in pool),combinations=prod(len(options[i]) for i in pool),
        trajectories=n))
    print(inventory[-1])
    assert n<=1000000
    # Independent check from the full Cartesian product over clip lags.
    def direct(lags):
        raw = defaultdict(list)
        for i,v in zip(pool,lags):
            raw[meta[i]['label'],day[i],meta[i]['component']].append(v)
        date_medians = defaultdict(list)
        for (label,d,c),values in raw.items():
            date_medians[label,d].append(median(values))
        def aggregate(label,d):
            earlier = [v for (k,t),v in date_medians.items() if k==label and t<d]
            if not earlier:
                return ()
            return median(map(median,earlier)),min(map(min,earlier)),max(map(max,earlier))
        return tuple(tuple(aggregate(label,d) for d in dates) for label in names)
    full = sorted(product(*(trajectories[label] for label in names)))
    assert set(full)=={direct(x) for x in product(*(options[i] for i in pool))}
    baseline = direct([bank[i] for i in pool])
    outcomes = defaultdict(list)
    totals = defaultdict(list)
    for path in full:
        sums = defaultdict(Counter)
        for a,b,s,t,p,q,target in results:
            j = dates.index(day[a])
            refs = {label:seq[j] for label,seq in zip(names,path) if seq[j]}
            for drop in ['none']+(sorted(target) if set(target)<=refs.keys() else []):
                arm = 'open' if drop=='none' else 'remove'
                offer,_,_,status = choose(set(refs)-{drop},{k:v[0] for k,v in refs.items()},p,q)
                if any(not refs[k][1]<=v<=refs[k][2] for k,v in zip(offer,(p,q))):
                    status='veto'
                issued = offer if status=='issue' else ()
                match = [hits(seq,target[k]) if k in target else 0 for k,seq in zip(issued,(s,t))]
                item = dict(issued=int(bool(issued)),correct=int(set(issued)==set(target)),
                            wrong=int(bool(issued) and set(issued)!=set(target)),marks=sum(match),
                            series=match.count(5),both=int(sum(match)==10))
                old = previous[panel,a,drop]
                if path==baseline:
                    assert status==old['status'] and ' '.join(offer)==old['offer']
                    assert all(str(v)==old[k] for k,v in item.items())
                if panel=='unmixed' and day[a]=='2005-02-07' and drop=='none':
                    assert (status=='roster_tie')==(refs['5560'][0]==150 and refs['5561'][0]==148)
                outcomes[a,b,drop].append((status,' '.join(issued) or 'hold',item))
                for d in ('all',day[a]):
                    sums[arm,d].update(item)
        for k,v in sums.items():
            totals[k].append(v)
    def ranges(rec,items):
        for k in ('issued','correct','wrong','marks','series','both'):
            rec[k+'_min'] = min(x[k] for x in items)
            rec[k+'_max'] = max(x[k] for x in items)
            rec[k+'_base'] = items[full.index(baseline)][k]
        return rec
    for (a,b,drop),vals in sorted(outcomes.items()):
        rec = dict(panel=panel,day=day[a],a=a,b=b,drop=drop,
                   original=vals[full.index(baseline)][1],
                   possible=' | '.join(sorted({v for _,v,_ in vals})),
                   reasons=' '.join(sorted({r for r,_,_ in vals})))
        details.append(ranges(rec,[v for _,_,v in vals]))
    for (arm,d),items in sorted(totals.items()):
        summary.append(ranges(dict(panel=panel,arm=arm,day=d),items))
        metrics = ('issued','correct','wrong','marks','series','both')
        for vals in sorted({tuple(v[k] for k in metrics) for v in items}):
            attainable.append(dict(panel=panel,arm=arm,day=d,**dict(zip(metrics,vals))))
write('attainable',attainable)
for key,rows in [('inventory',inventory),('components',components),('states',states),('pairs',details),('summary',summary)]:
    write(key,rows)
