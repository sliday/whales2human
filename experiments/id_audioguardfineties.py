"""Sensitivity of paired lag estimates to one alternate center set."""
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
    with (here/f'id-audioguardfineties-{key}.csv').open('w',newline='') as f:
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
sys.path.insert(0,str(here/'s07-join-audit'))
from common import read_pcm

anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):inputs/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
sets = study('markambiguity','sets','b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')

prior = {(r['panel'],r['clip'],r['pair'],r['method']):r for r in study('audioguardfine','slots',
         '6c465a7565ed9be9d932e011b7690d4cebec4b272c9c2f7aeb7a3ace46ba106b')}
checks = {(r['panel'],r['scope'],int(r['set_row'])):r for r in study('audioguardrecal','single',
         '008098a36ea68e207db897255fc3d1d14bf07bce5a6f67fa8bad13f94a2f7906') if r['mode']=='both'}
methods = ('native','fine')
lagrows = []
for j,r in enumerate(sets,1):
    i = r['clip']
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    curves = []
    times = list(map(int,r['samples'].split('|')))
    if int(r['chosen']):
        assert times==[int(m['local']) for m in anchors if m['clip']==i]
    for t in times:
        v = x[t-88:t+353]
        assert len(v)==441 and np.ptp(v)
        u = v-v.mean()
        ac = np.correlate(u,u,'full')[440:]
        curves.append(abs(ac[89:221])/ac[0])
    c = np.mean(curves,axis=0)
    k = int(c.argmax())
    native = 89+k
    assert native==float(r['lag'])
    shift = 0.
    if 0<k<len(c)-1:
        left,center,right = c[k-1:k+2]
        denom = left-2*center+right
        if denom<0:
            shift = float(np.clip(.5*(left-right)/denom,-.5,.5))

    lagrows.append(dict(set_row=j,clip=i,day=day[i],chosen=int(r['chosen']),native=native,fine=native+shift))
write('lags',lagrows)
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
    decisions = {}
    for m in methods:
        chosen = np.zeros(363)
        for i,r in base.items():
            chosen[int(i)] = r[m]
        z = np.tile(chosen,(1+len(alternatives),1))
        for j,r in enumerate(alternatives,1):
            z[j,int(r['clip'])] = r[m]
        def dist(triples):
            q,a,b = (z[:,col] for col in triples.T)
            return abs(q-a),abs(q-b)
        caldist = np.minimum(*dist(np.array(history,int)))
        limits = np.zeros((len(z),len(sample)))
        for key,js in groups.items():
            limits[:,js] = np.median(np.stack([np.median(caldist[:,ks],axis=1)
                                     for ks in cache[key].values()]),axis=0)[:,None]
        left,right = dist(idx)
        best = np.minimum(left,right)
        winner = np.where(left==right,0,np.where(left<right,labels[idx[:,1]],labels[idx[:,2]]))
        issued = np.where(best<=limits,winner,0)
        for k,r in enumerate(sample):
            prev = prior[panel,r['clip'],r['pair'],m]
            assert limits[0,k]==float(prev['limit']) and best[0,k]==float(prev['distance'])
            assert issued[0,k]==(int(prev['winner']) if int(prev['accept']) else 0)
        decisions[m] = issued
    native,fine = decisions.values()
    newhits = (fine[0]==truth)&(native[0]!=truth)
    if panel=='duration':
        assert newhits.sum()==20 and (newhits&(idx[:,0]==283)).sum()==12
    for k in np.flatnonzero(newhits):
        r = sample[k]
        retained = fine[1:,k]==truth[k]
        extra = retained&(native[1:,k]!=truth[k])
        gains.append(dict(panel=panel,day=r['day'],clip=r['clip'],pair=r['pair'],
                          retained=int(retained.sum()),additional=int(extra.sum()),
                          lost_under=' '.join(str(v['set_row']) for v,ok in zip(alternatives,retained) if not ok),
                          not_extra=' '.join(str(v['set_row']) for v,ok in zip(alternatives,extra) if not ok)))
    for j,alt in enumerate(alternatives,1):
        for m,bank in decisions.items():
            original = bank[0]
            current = bank[j]
            err = (current!=0)&(current!=truth)
            newerr = err&((original==0)|(original==truth))
            for k in np.flatnonzero(err):
                r = sample[k]
                errors.append(dict(panel=panel,method=m,set_row=alt['set_row'],changed=alt['clip'],
                                   day=r['day'],clip=r['clip'],pair=r['pair'],role=r['role'],
                                   offered=current[k],truth=truth[k],new=int(newerr[k])))
            for scope in ['all',*dates]:
                mask = np.array([scope in ('all',r['day']) for r in sample])
                counts = dict(issues=int((mask&(current!=0)).sum()),hits=int((mask&(current==truth)).sum()),
                              errors=int((mask&err).sum()),outsider=int((mask&err&~roles).sum()),
                              held=int((mask&(current==0)).sum()),changed=int((mask&(current!=original)).sum()))
                if m=='native':
                    check = checks[panel,scope,alt['set_row']]
                    assert all(v==int(check[k]) for k,v in counts.items())
                rec = dict(panel=panel,scope=scope,method=m,set_row=alt['set_row'],clip=alt['clip'],day=alt['day'],
                           involved=int(alt['clip'] in involved),lag_changed=int(alt[m]!=base[alt['clip']][m]),
                           new_errors=int((mask&newerr).sum()),**counts)
                for key,selected in [('gain',mask&newhits),('gain283',mask&newhits&(idx[:,0]==283))]:
                    rec[key+'_retained'] = int((selected&(fine[j]==truth)).sum())
                    rec[key+'_additional'] = int((selected&(fine[j]==truth)&(native[j]!=truth)).sum())
                summary.append(rec)
write('single',summary)
write('errors',errors)
write('gains',gains)
