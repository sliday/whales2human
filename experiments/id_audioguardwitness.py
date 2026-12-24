"""Bounded search for consistent fractional errors."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
from fractions import Fraction as F
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioguardwitness-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:round(float(v),9) if isinstance(v,F) else v for k,v in row.items()})



inputs = Path(sys.argv[1])


def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','markambiguity','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
source = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {r['clip'] for r in screen if r['keep']=='1'}
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
assert len(set(zip(day.values(),block.values())))==len(set(block.values()))
hist = defaultdict(list)
for r in source:
    q,a,b = ids = (r['query'],r['same'],r['rival'])
    if set(ids)<=clean:
        assert day[a]==day[b]<day[q] and name[q]==name[a]!=name[b]
        hist['duration'].append(ids)
        if r['mixed']=='0':
            hist['unmixed'].append(ids)
assert len(hist['duration'])==2656 and len(hist['unmixed'])==109
lagrows = study('audioguardfineties','lags','5c8ffad297801a02ab68f41be8ec8f4ac65679383f2db0ab717e1d681059e546')
for r in lagrows:
    r['chosen'] = int(r['chosen'])
    r['fine'] = float(r['fine'])
base = {r['clip']:r for r in lagrows if r['chosen']}
alternatives = [r for r in lagrows if not r['chosen']]
assert len(alternatives)==81 and len(base)==231
prior = {(r['panel'],r['clip'],r['pair'],r['method']):r for r in study('audioguardfine','slots',
         '6c465a7565ed9be9d932e011b7690d4cebec4b272c9c2f7aeb7a3ace46ba106b')}

from itertools import product
domain = {i:sorted([r for r in lagrows if r['clip']==i],key=lambda r:-r['chosen']) for i in base}
source_bounds = study('audioguardfinebound','duration-slots','b9f783db6c5e7b9e499def4825d89e025aaf29feb11261acf543fb275e22955e')
history = hist['duration']
candidates = []
for r in source_bounds:
    if r['error_may']!='1':
        continue
    q = r['clip']
    a,b = r['pair'].split()
    ids = q,a,b
    bad = []
    for assignment in product(*(domain[i] for i in ids)):
        x,y,z = [v['fine'] for v in assignment]
        l,h = abs(x-y),abs(x-z)
        if l!=h and name[a if l<h else b]!=name[q]:
            bad.append((min(l,h),assignment))
    target,choice = min(bad,key=lambda t:t[0])
    candidates.append((float(r['high'])-target,r,target,choice))
assert len(candidates)==17

# Four choices per axis encode the original, up to two alternatives and
# the unassigned state (3). Each lookup returns an exact conditional maximum.
assert max(map(len,domain.values()))<=3
table = np.full((len(history),4,4,4),-np.inf)
for j,ids in enumerate(history):
    for ix in product(*(range(len(domain[i])) for i in ids)):
        x,y,z = [domain[i][k]['fine'] for i,k in zip(ids,ix)]
        table[(j,*ix)] = min(abs(x-y),abs(x-z))
for axis in (1,2,3):
    key = [slice(None)]*4
    key[axis] = 3
    table[tuple(key)] = table.max(axis=axis)
table = table.reshape(len(history),64)
triples = np.array(history,int)
budget = 2048
witness = []
report = []
for slack,r,target,choice in sorted(candidates,key=lambda t:-t[0]):
    q = r['clip']
    a,b = r['pair'].split()
    rec = dict(query=q,pair=r['pair'],target=target,upper=r['high'],nodes=0,status='unvisited')
    report.append(rec)
    if witness or not budget:
        continue
    dates = defaultdict(list)
    for j,t in enumerate(history):
        if day[t[0]]<day[q] and not {block[i] for i in t}&{block[q],block[a],block[b]}:
            dates[day[t[0]]].append(j)
    assert len(dates)>=2
    active = np.array([j for js in dates.values() for j in js])
    frequency = Counter(i for j in active for i in history[j] if len(domain[i])>1)
    order = sorted(frequency,key=lambda i:(-frequency[i],i))
    codes = np.full(363,3,int)
    def limit(fill):
        values = np.where(codes==3,0,codes) if fill else codes
        col = values[triples] @ np.array([16,4,1])
        return median(np.median(table[js,col[js]]) for js in dates.values())

    def visit(depth):
        global budget
        if not budget:
            return 'incomplete'
        budget-=1
        rec['nodes']+=1
        if limit(True)>=target:
            return 'witness'
        if depth==len(order):
            return 'excluded'
        i = order[depth]
        branches = []
        for k in range(len(domain[i])):
            codes[int(i)] = k
            upper = limit(False)
            if upper>=target:
                branches.append((upper,k))
        for _,k in sorted(branches,reverse=True):
            codes[int(i)] = k
            status = visit(depth+1)
            if status!='excluded':
                return status
        codes[int(i)] = 3
        return 'excluded'

    assert limit(False)==float(r['high'])
    rec['status'] = visit(0)
    if rec['status']=='witness':
        picked = dict(base)
        for i in order:
            if codes[int(i)]!=3:
                picked[i] = domain[i][codes[int(i)]]
        picked.update(zip((q,a,b),choice))
        def evaluate(mapping):
            def distances(ids):
                x,y,z = [mapping[i]['fine'] for i in ids]
                return abs(x-y),abs(x-z)
            daily = {d:median(min(distances(history[j])) for j in js) for d,js in dates.items()}
            threshold = median(daily.values())
            l,h = distances((q,a,b))
            offer = name[a if l<h else b] if l!=h and min(l,h)<=threshold else '-'
            return daily,threshold,l,h,offer
        baseline = evaluate(base)
        daily,threshold,l,h,offer = evaluate(picked)
        assert threshold==limit(True) and min(l,h)==target and offer not in ('-',name[q])
        for i,t in sorted(picked.items()):
            if t!=base[i] or i in (q,a,b):
                witness.append(dict(clip=i,day=day[i],role='query' if i==q else 'reference' if i in (a,b) else 'history',
                                  original=base[i]['set_row'],chosen=t['set_row'],native_lag=t['native'],fine=t['fine']))
        write('medians',[dict(day=d,trials=len(js),original=baseline[0][d],selected=daily[d]) for d,js in dates.items()])
        write('decision',[dict(query=q,pair=r['pair'],truth=name[q],offer=offer,left=l,right=h,
                               limit=threshold,old_limit=baseline[1],old_offer=baseline[4])])
write('search',report)
if witness:
    write('witness',witness)

# Post-search verification only: replay the same fixed assignment on all 17.
if witness:
    replay = []
    for _,r,_,_ in candidates:
        q = r['clip']
        a,b = r['pair'].split()
        dates = defaultdict(list)
        for j,t in enumerate(history):
            if day[t[0]]<day[q] and not {block[i] for i in t}&{block[q],block[a],block[b]}:
                dates[day[t[0]]].append(j)
        check = next(t for t in slots if t['panel']=='duration' and t['clip']==q and t['pair']==r['pair'])
        assert sum(map(len,dates.values()))==int(check['trials']) and ' '.join(sorted(dates))==check['history']
        assert evaluate(base)[1]==float(prior['duration',q,r['pair'],'fine']['limit'])
        daily,limit,left,right,offer = evaluate(picked)
        assert q!='283' or offer in ('-',name[q])
        replay.append(dict(query=q,pair=r['pair'],truth=name[q],offer=offer,left=left,right=right,limit=limit))
    write('replay',replay)
