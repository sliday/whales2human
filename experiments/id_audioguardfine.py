"""Fractional native lag and reversed correction for historical rejection."""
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
    with (here/f'id-audioguardfine-{key}.csv').open('w',newline='') as f:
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
from math import prod
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):inputs/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
methods = ('native','fine','reverse')
lags = {}
for r in features:
    i = r['clip']
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    curves = []
    for mark in anchors:
        if mark['clip']==i:
            t = int(mark['local'])
            v = x[t-88:t+353]
            assert len(v)==441 and np.ptp(v)
            u = v-v.mean()
            ac = np.correlate(u,u,'full')[440:]
            curves.append(abs(ac[89:221])/ac[0])
    c = np.mean(curves,axis=0)
    k = int(c.argmax())
    native = 89+k
    assert native==float(r['x39'])
    shift = 0.
    if 0<k<len(c)-1:
        left,center,right = c[k-1:k+2]
        denom = left-2*center+right
        if denom<0:
            shift = float(np.clip(.5*(left-right)/denom,-.5,.5))
    lags[i] = dict(clip=i,native=native,fine=native+shift,reverse=native-shift,shift=shift)
assert len(lags)==231
write('lags',list(lags.values()))


def distances(q,a,b,m):
    return abs(lags[q][m]-lags[a][m]),abs(lags[q][m]-lags[b][m])


cache,rows,summary = {},[],[]
for panel,history in hist.items():
    samples = [r for r in slots if r['panel']==panel and int(r['available'])]
    assert len(samples)==(1753 if panel=='duration' else 34)
    groups = defaultdict(list)
    for r in samples:
        q,d = r['clip'],r['day']
        a,b = r['pair'].split()
        assert day[a]==day[b]<d==day[q]
        key = panel,d,tuple(sorted([block[a],block[b]]))
        if key not in cache:
            dates = defaultdict(list)
            for ids in history:
                if day[ids[0]]<d and not set(key[2]).intersection(block[i] for i in ids):
                    dates[day[ids[0]]].append(ids)
            assert len(dates)>=2
            limits = {m:median(median(min(distances(*t,m)) for t in group) for group in dates.values())
                      for m in methods}
            cache[key] = (limits,' '.join(sorted(dates)),sum(map(len,dates.values())))
        limits,cal,n = cache[key]
        assert cal==r['history'] and n==int(r['trials']) and limits['native']==-float(r['peak_cut'])
        choices = {}
        for m in methods:
            x,y = distances(q,a,b,m)
            w = '' if x==y else name[a if x<y else b]
            role = 'hit' if w==r['label'] else 'wrong' if r['role']=='query' else 'outsider'
            accept = int(bool(w) and min(x,y)<=limits[m])
            if m=='native':
                assert w==r['peak_winner'] and accept==int(r['peak_accept'])
            choices[m] = dict(panel=panel,day=d,clip=q,pair=r['pair'],method=m,distance=min(x,y),
                              limit=limits[m],winner=w,outcome=role if w else 'tie',accept=accept)
        groups[d,r['pair']].append(choices)
    panelrows = []
    for g in groups.values():
        assert len(g)==len({r['native']['clip'] for r in g})
        native_n = sum(r['native']['accept'] for r in g)
        quota = min(native_n,*(sum(bool(r[m]['winner']) for r in g) for m in methods))
        for m in methods:
            scores = sorted(r[m]['distance'] for r in g if r[m]['winner'])
            limit = scores[quota-1] if quota else -1
            weight = F(quota-scores.index(limit),scores.count(limit)) if quota else F(0)
            for r in g:
                rec = r[m]
                v = rec['distance']
                rec['offline'] = (weight if v==limit else F(int(v<limit))) if rec['winner'] else F(0)
                panelrows.append(rec)
            assert sum(r[m]['offline'] for r in g)==quota
    rows.extend(panelrows)
    for d in ['all',*sorted({r['day'] for r in panelrows})]:
        for m in methods:
            chosen = [r for r in panelrows if r['method']==m and d in ('all',r['day'])]
            for mode in ('accept','offline'):
                counts = Counter()
                miss = defaultdict(list)
                for r in chosen:
                    w = r[mode]
                    counts[r['outcome']]+=w
                    counts['issues']+=w
                    if w:
                        miss['issue',r['clip']].append(1-w)
                        miss['hit' if r['outcome']=='hit' else 'error',r['clip']].append(1-w)
                base = dict(panel=panel,day=d,method=m,mode=mode,n=len(chosen),
                            clips=len({r['clip'] for r in chosen}),ties=sum(not r['winner'] for r in chosen),
                            **{k:counts[k] for k in ('issues','hit','wrong','outsider')},
                            errors=counts['wrong']+counts['outsider'],hold=len(chosen)-counts['issues'])
                for k in ('issue','hit','error'):
                    items = [1-prod(v) for (category,q),v in miss.items() if category==k]
                    base[k+'_support'] = len(items)
                    base[k+'_expected'] = sum(items)
                summary.append(base)
write('slots',rows)
write('summary',summary)
