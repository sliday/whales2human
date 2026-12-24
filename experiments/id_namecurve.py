"""Chronological component-weighted full-curve assignment and scalar replay."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namecurve-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def curve(y,t):
    cut = y[t-88:t+353].astype(float)
    assert len(cut)==441
    cut -= cut.mean()
    ac = np.correlate(cut,cut,'full')[440:]
    assert ac[0]>0
    return abs(ac[89:221])/ac[0]


def peak(x):
    return int(x.argmax())+89


def credit(delta):
    return .5 if abs(delta)<=1e-12 else float(delta>0)


def score(root,ap,qp,center):
    anchors = read(ap,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    cases = read(qp,'963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')
    local = {(r['component'],r['second'],r['clip'],int(r['anchor'])):int(r['center'])
             for r in read(center/'id-namecenter-marks.csv',
                           '2651d8d69fec1569b58419818dbae0c73a5c9108ed6f900db447903bada5c93e')}
    reference = {(r['component'],r['second']):r for r in read(center/'id-namecenter-decisions.csv',
        '0dc7f6eabbfb28e92b29602473d3d1a4578e4ff63155a471fed8b5afb45c78f7')}
    audio = {}
    digest = sha256()
    for j in range(1,363):
        path = root/'S07'/f'{j}.wav'
        digest.update(sha256(path.read_bytes()).digest())
        if str(j) in meta:
            with wave.open(str(path)) as f:
                assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
                audio[str(j)] = np.frombuffer(f.readframes(f.getnframes()),'<i2')
    if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 release mismatch')
    freq = Counter(r['window'] for r in anchors)
    skip = {r['clip'] for r in anchors if freq[r['window']]>1}
    comps,profiles = {},defaultdict(dict)
    for r in anchors:
        i,t = r['clip'],int(r['local'])
        assert comps.setdefault(i,r['component'])==r['component']
        profiles[i][t] = curve(audio[i],t)
    gallery = {i:np.mean(list(profiles[i].values()),axis=0) for i in meta if i not in skip}
    for r in cases:
        c,s = r['component'],r['second']
        g = []
        for j in '01':
            i = r['clip'+j]
            n = meta[i]['label']
            assert comps[i]==c and meta[i]['day']==r['day'] and (r['first']==n)==(j=='0')
            past = defaultdict(list)
            for u,profile in gallery.items():
                if meta[u]['label']==n and meta[u]['day']<r['day']:
                    assert comps[u]!=c
                    past[comps[u]].append(profile)
            assert len(past)==int(r['blocks'+j])
            lag = np.median([np.median([peak(x) for x in vs]) for vs in past.values()])
            assert lag==float(r['median'+j])
            g.append(np.mean([np.mean(vs,axis=0) for vs in past.values()],axis=0))
        for mode in ('original','refined'):
            q = []
            for j in '01':
                i = r['clip'+j]
                times = list(map(int,r['anchors'+j].split()))
                assert all(t in profiles[i] for t in times)
                if mode=='refined':
                    times = [local[c,s,i,t] for t in times]
                q.append(np.mean([curve(audio[i],t) for t in times],axis=0))
                expected = r['query'+j] if mode=='original' else reference[c,s]['lag'+j]
                assert peak(q[-1])==int(expected)
            costs = [sum(np.mean((q[j]-g[j^a])**2) for j in (0,1)) for a in (0,1)]
            delta = costs[1]-costs[0]
            direct = 2*np.dot(q[0]-q[1],g[0]-g[1])/132
            assert np.isclose(delta,direct,atol=1e-14,rtol=0) and credit(delta)==credit(direct)
            base = [sum(abs(peak(q[j])-float(r[f'median{j^a}'])) for j in (0,1)) for a in (0,1)]
            lag = credit(base[1]-base[0])
            assert lag==float(reference[c,s][mode+'_lag'])
            yield dict(mode=mode,component=c,second=s,day=r['day'],names=r['names'],
                       lag=lag,cost=costs[0],swap=costs[1],delta=delta,curve=credit(delta))


def summary(rows):
    for mode in ('original','refined'):
        data = [r for r in rows if r['mode']==mode]
        sub = {'all':data,'5560/5561':[r for r in data if r['names']=='5560 5561'],
               'others':[r for r in data if r['names']!='5560 5561']}
        for day in sorted({r['day'] for r in data}):
            sub[day] = [r for r in data if r['day']==day]
            sub['omit'+day] = [r for r in data if r['day']!=day]
        for label,group in sub.items():
            weights = Counter(r['component'] for r in group)
            out = dict(mode=mode,group=label,n=len(group),components=len(weights))
            for method in ('lag','curve'):
                out[method] = np.mean([r[method] for r in group])
                out[method+'_component'] = sum(r[method]/weights[r['component']] for r in group)/len(weights)
            for i,a in enumerate(('win','tie','loss')):
                for j,b in enumerate(('win','tie','loss')):
                    out[a+'_'+b] = sum(r['lag']==1-i*.5 and r['curve']==1-j*.5 for r in group)
            yield out


if __name__=='__main__':
    rows = list(score(*map(Path,sys.argv[1:])))
    assert len(rows)==40
    write('decisions',rows)
    write('summary',list(summary(rows)))
