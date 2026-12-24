"""Outer bounds on fractional lag cutoffs and consistent paired changes."""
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
    with (here/f'id-audioguardfinebound-{key}.csv').open('w',newline='') as f:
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
prior = {(r['panel'],r['clip'],r['pair'],r['method']):r for r in study('audioguardfine','slots',
         '6c465a7565ed9be9d932e011b7690d4cebec4b272c9c2f7aeb7a3ace46ba106b')}

from itertools import product,combinations
checks = {(r['panel'],r['scope'],int(r['set_row'])):r for r in study('audioguardfineties','single',
         'f4c43b1eb86c3b07e410b13271dbc5bb648960cd93ce5e7b0103924eb3f8399c') if r['method']=='fine'}
lagrows = study('audioguardfineties','lags','5c8ffad297801a02ab68f41be8ec8f4ac65679383f2db0ab717e1d681059e546')
for r in lagrows:
    r['chosen'] = int(r['chosen'])
    r['fine'] = float(r['fine'])
base = {r['clip']:r for r in lagrows if r['chosen']}
alternatives = [r for r in lagrows if not r['chosen']]
assert len(alternatives)==81 and len(base)==231
summary,errors,gains = [],[],[]
for panel,history in hist.items():
    sample = [r for r in slots if r['panel']==panel and int(r['available'])]
    assert len(sample)==(1753 if panel=='duration' else 34)
    dates = sorted({r['day'] for r in sample})
    idx = np.array([[int(r['clip']),*map(int,r['pair'].split())] for r in sample])
    roles = np.array([r['role']=='query' for r in sample])
    truth = np.array([int(r['label']) for r in sample])
    labels = np.zeros(363,int)

    for i in base:
        labels[int(i)] = int(name[i])
    cut0 = np.array([-float(r['peak_cut']) for r in sample])
    offer0 = np.array([int(r['peak_winner']) if int(r['peak_accept']) else 0 for r in sample])
    cache = {}
    groups = defaultdict(list)
    for j,r in enumerate(sample):
        a,b = r['pair'].split()
        d = r['day']
        assert day[a]==day[b]<d==day[r['clip']]
        key = (d,tuple(sorted([block[a],block[b]])))
        if key not in cache:
            cal = defaultdict(list)
            for k,ids in enumerate(history):
                if day[ids[0]]<d and not set(key[1]).intersection(block[i] for i in ids):
                    cal[day[ids[0]]].append(k)
            cache[key] = cal
        cal = cache[key]
        assert len(cal)>=2 and ' '.join(sorted(cal))==r['history'] and sum(map(len,cal.values()))==int(r['trials'])
        groups[key].append(j)
    involved = set(map(str,idx.ravel()))|{i for c in cache.values() for g in c.values() for j in g for i in history[j]}
    domain = {i:[r['fine'] for r in lagrows if r['clip']==i] for i in base}

    def choices(ids):
        q,a,b = ids
        for x,y,z in product(*(domain[i] for i in ids)):
            l,h = abs(x-y),abs(x-z)
            yield min(l,h),0 if l==h else int(name[a if l<h else b])

    def thresholds(dist):
        cuts = np.zeros((len(dist),len(sample)))
        for key,js in groups.items():
            daily = [np.median(dist[:,ks],axis=1) for ks in cache[key].values()]
            cuts[:,js] = np.median(np.stack(daily),axis=0)[:,None]
        return cuts

    distances = [[v for v,w in choices(ids)] for ids in history]
    extremes = np.array([[f(g) for g in distances] for f in (min,max)])
    low,high = thresholds(extremes)
    assert (low<=high).all()
    results = []
    outcomes = ('hit','wrong','outsider','error','issue','hold')
    possible = []
    for k,r in enumerate(sample):
        ids = tuple(map(str,idx[k]))
        options = {w if v<=cut else 0 for v,w in choices(ids) for cut in (low[k],high[k])}
        possible.append(options)
        hit = lambda w: w==truth[k]
        classes = [{('hold' if not w else 'hit' if hit(w) else 'wrong' if roles[k] else 'outsider'),
                    ('issue' if w else 'hold')} | ({'error'} if w and not hit(w) else set()) for w in options]
        rec = dict(panel=panel,day=r['day'],clip=r['clip'],pair=r['pair'],role=r['role'],low=low[k],high=high[k],
                   options=' '.join(map(str,sorted(options))))
        for tag in outcomes:
            rec[tag+'_must'] = int(all(tag in s for s in classes))
            rec[tag+'_may'] = int(any(tag in s for s in classes))
        results.append(rec)
    write(panel+'-slots',results)
    masks = [('all',np.ones(len(sample),bool))]+[(d,np.array([r['day']==d for r in sample])) for d in dates]
    if panel=='duration':
        masks.append(('283',idx[:,0]==283))
    for scope,mask in masks:
        subset = [r for r,ok in zip(results,mask) if ok]
        summary.append(dict(panel=panel,scope=scope,slots=len(subset),clips=len({r['clip'] for r in subset}),
                           **{key:sum(r[key] for r in subset) for key in list(subset[0])[8:]}))

    scenarios = [()]+[(v,) for v in alternatives]
    if panel=='duration' and any(r['error_may'] for r in results):
        scenarios += [(u,v) for u,v in combinations(alternatives,2) if u['clip']!=v['clip']]
    # Choices outside the union of all test and historical roles are exact no-ops.
    reduced = [tuple(int(r['set_row']) for r in s if r['clip'] in involved) for s in scenarios]
    keys = list(dict.fromkeys(reduced))
    lookup = {s:k for k,s in enumerate(keys)}
    z = np.zeros((len(keys),363))
    for i,r in base.items():
        z[:,int(i)] = r['fine']
    for j,key in enumerate(keys):
        for v in key:
            r = lagrows[v-1]
            z[j,int(r['clip'])] = r['fine']

    def dist(triples):
        q,a,b = (z[:,col] for col in triples.T)
        return abs(q-a),abs(q-b)

    historical = np.minimum(*dist(np.array(history,int)))
    assert (historical>=extremes[0]).all() and (historical<=extremes[1]).all()
    cut = thresholds(historical)
    assert (cut>=low).all() and (cut<=high).all()
    left,right = dist(idx)
    best = np.minimum(left,right)
    winner = np.where(left==right,0,np.where(left<right,labels[idx[:,1]],labels[idx[:,2]]))
    offers = np.where(best<=cut,winner,0)
    for k,r in enumerate(sample):
        assert set(offers[:,k])<=possible[k]
        prev = prior[panel,r['clip'],r['pair'],'fine']
        assert cut[0,k]==float(prev['limit']) and best[0,k]==float(prev['distance'])
        assert offers[0,k]==(int(prev['winner']) if int(prev['accept']) else 0)
    wrong = (offers!=0)&(offers!=truth)
    for j,key in enumerate(keys):
        for k in np.flatnonzero(wrong[j]):
            r = sample[k]
            errors.append(dict(panel=panel,rows=' '.join(map(str,key)),clips=' '.join(lagrows[v-1]['clip'] for v in key),
                               day=r['day'],query=r['clip'],pair=r['pair'],truth=truth[k],offer=offers[j,k],
                               limit=cut[j,k],distance=best[j,k]))
    for s,key in zip(scenarios,reduced):
        j = lookup[key]
        for scope,mask in masks:
            counts = dict(issues=int((mask&(offers[j]!=0)).sum()),hits=int((mask&(offers[j]==truth)).sum()),
                          errors=int((mask&wrong[j]).sum()),outsider=int((mask&wrong[j]&~roles).sum()),
                          held=int((mask&(offers[j]==0)).sum()),changed=int((mask&(offers[j]!=offers[0])).sum()))
            if len(s)==1 and scope!='283':
                prior_row = checks[panel,scope,int(s[0]['set_row'])]
                assert all(int(prior_row[k])==v for k,v in counts.items())
            if scope=='all' or len(s)<2:
                gains.append(dict(panel=panel,scope=scope,n=len(s),rows=' '.join(v['set_row'] for v in s),
                                  clips=' '.join(v['clip'] for v in s),**counts))
write('bounds',summary)
write('scenarios',gains)
write('errors',errors)
