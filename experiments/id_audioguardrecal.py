"""Recompute historical lag cutoffs over alternative center sets."""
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
    with (here/f'id-audioguardrecal-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:round(float(v),9) if isinstance(v,F) else v for k,v in row.items()})



inputs = Path(sys.argv[1])


def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','markambiguity','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


sets = study('markambiguity','sets','b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
source = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {r['clip'] for r in screen if r['keep']=='1'}
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
assert len(set(zip(day.values(),block.values())))==len(set(block.values()))
from itertools import product
from math import prod
base = {r['clip']:int(r['lag']) for r in sets if int(r['chosen'])}
domain = {i:sorted({int(r['lag']) for r in sets if r['clip']==i}) for i in base}
hist = defaultdict(list)
for r in source:
    q,a,b = ids = (r['query'],r['same'],r['rival'])
    if set(ids)<=clean:
        assert day[a]==day[b]<day[q] and name[q]==name[a]!=name[b]
        hist['duration'].append(ids)
        if r['mixed']=='0':
            hist['unmixed'].append(ids)
assert len(hist['duration'])==2656 and len(hist['unmixed'])==109
for panel in hist:
    sample = [r for r in slots if r['panel']==panel and int(r['available'])]
    last = max(r['day'] for r in sample)
    ids = {i for q,a,b in hist[panel] if day[q]<last for i in (q,a,b)}
    ids.update(i for r in sample for i in (r['clip'],*r['pair'].split()))
    varying = sorted(i for i in ids if len(domain[i])>1)
    print(panel,len(ids),varying,prod(len(domain[i]) for i in varying))

single,full,changed_cuts,witnesses = [],[],[],[]
for panel,history in hist.items():
    sample = [r for r in slots if r['panel']==panel and int(r['available'])]
    assert len(sample)==(1753 if panel=='duration' else 34)
    dates = sorted({r['day'] for r in sample})
    idx = np.array([[int(r['clip']),*map(int,r['pair'].split())] for r in sample])
    roles = np.array([r['role']=='query' for r in sample])
    truth = np.array([int(r['label']) for r in sample])
    labels = np.zeros(363,int)
    lag = np.zeros(363,int)
    for i in base:
        labels[int(i)] = int(name[i])
        lag[int(i)] = base[i]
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
    varying = sorted(i for i in involved if len(domain[i])>1)
    assignments = list(product(*(domain[i] for i in varying)))
    locate = {v:k for k,v in enumerate(assignments)}
    original = locate[tuple(base[i] for i in varying)]
    lags = np.tile(lag,(len(assignments),1))
    lags[:,list(map(int,varying))] = assignments

    def distances(triples):
        q,a,b = (lags[:,col] for col in triples.T)
        return abs(q-a),abs(q-b)

    historical = np.minimum(*distances(np.array(history,int)))
    recal = np.empty((len(assignments),len(sample)))
    for key,js in groups.items():
        med = np.median(np.stack([np.median(historical[:,ks],axis=1) for ks in cache[key].values()]),axis=0)
        recal[:,js] = med[:,None]
    assert np.array_equal(recal[original],cut0)
    left,right = distances(idx)
    closest = np.minimum(left,right)
    winner = np.where(left==right,0,np.where(left<right,labels[idx[:,1]],labels[idx[:,2]]))
    assert np.array_equal(np.where(closest[original]<=cut0,winner[original],0),offer0)
    selections = [('all',np.ones(len(sample),bool))]
    selections += [(d,np.array([r['day']==d for r in sample])) for d in dates]
    if panel=='duration':
        selections.append(('align',np.array([r['clip'] in ('237','238','239','240','256','257') and
              r['earlier']=='2005-02-01' and {name[i] for i in r['pair'].split()}=={'5130','5560'} for r in sample])))
        assert selections[-1][1].sum()==348
    versions = [('evaluation',np.where(closest<=cut0,winner,0)),
                ('calibration',np.where(closest[original]<=recal,winner[original],0)),
                ('both',np.where(closest<=recal,winner,0))]
    alternatives = []
    for j,r in enumerate(sets):
        if int(r['chosen']):
            continue
        i = r['clip']
        v = tuple(int(r['lag']) if i==u else base[u] for u in varying)
        alternatives.append((j+1,i,int(r['lag']),locate[v]))
    for scope,mask in selections:
        for mode,offers in versions:
            moved = (recal!=cut0) if mode!='evaluation' else np.zeros_like(offers,bool)
            bits = dict(moved=moved,changed=offers!=offer0,issues=offers!=0,hits=offers==truth,
                        wrong=(offers!=0)&(offers!=truth)&roles,outsider=(offers!=0)&~roles,
                        errors=(offers!=0)&(offers!=truth),held=offers==0,
                        lost=(offers==0)&(offer0!=0),new=(offers!=0)&(offer0==0))
            counts = {k:v[:,mask].sum(axis=1) for k,v in bits.items()}
            rows = [dict(panel=panel,scope=scope,mode=mode,n=mask.sum(),baseline=int(j==original),
                         **{k:v[j] for k,v in counts.items()}) for j in range(len(assignments))]
            for k,i,v,j in alternatives:
                single.append(dict(set_row=k,clip=i,day=day[i],from_lag=base[i],to_lag=v,in_panel=int(i in involved),**rows[j]))
            for j,values in enumerate(assignments):
                full.append(dict(changes=' '.join(f'{i}={v}' for i,v in zip(varying,values) if v!=base[i]),**rows[j]))
    for k,i,v,j in alternatives:
        for (d,pair),js in groups.items():
            prior = cut0[js[0]]
            current = recal[j,js[0]]
            if current!=prior:
                assert day[i]<d
                changed_cuts.append(dict(panel=panel,set_row=k,clip=i,day=day[i],test_day=d,
                    excluded=' '.join(pair),slots=len(js),before=prior,after=current,
                    calibration_changes=sum(versions[1][1][j,js]!=offer0[js]),
                    extra_changes=sum(versions[0][1][j,js]!=versions[2][1][j,js])))

    # Rebuild worst-error examples independently with scalar medians.
    for scope,indices in [('single',sorted({j for k,i,v,j in alternatives})),('joint',range(len(assignments)))]:
        offers = versions[2][1]
        errors = ((offers!=0)&(offers!=truth)).sum(axis=1)
        j = min(indices,key=lambda j:(-errors[j],sum(v!=base[i] for i,v in zip(varying,assignments[j])),j))
        z = {**base,**dict(zip(varying,assignments[j]))}
        for key,js in groups.items():
            datescores = []
            for ks in cache[key].values():
                distances_one = []
                for k in ks:
                    q,a,b = history[k]
                    distances_one.append(min(abs(z[q]-z[a]),abs(z[q]-z[b])))
                datescores.append(median(distances_one))
            limit = median(datescores)
            for k in js:
                assert recal[j,k]==limit
                r = sample[k]
                q = r['clip']
                a,b = r['pair'].split()
                x,y = abs(z[q]-z[a]),abs(z[q]-z[b])
                w = 0 if x==y or min(x,y)>limit else int(name[a if x<y else b])
                assert w==offers[j,k]
                if w and w!=truth[k]:
                    witnesses.append(dict(panel=panel,scope=scope,changes=' '.join(f'{i}={z[i]}' for i in varying if z[i]!=base[i]),
                                          day=day[q],clip=q,role=r['role'],pair=r['pair'],truth=name[q],offer=w,
                                          before=cut0[k],after=limit,distance=min(x,y)))
write('errors',witnesses)
write('single',single)
write('joint',full)
if changed_cuts:
    write('cuts',changed_cuts)
