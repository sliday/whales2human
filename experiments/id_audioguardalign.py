"""Local alignment of matched anchors and native lag decisions."""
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
    with (here/f'id-audioguardalign-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import combinations
from itertools import product
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):Path(sys.argv[1])/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))


def measure(x,times):
    if not times:
        return None
    curves = []
    for t in times:
        if t<88 or t+353>len(x):
            return None
        v = x[t-88:t+353]
        u = v-v.mean()
        ac = np.correlate(u,u,'full')[440:]
        if not ac[0]:
            return None
        curves.append(abs(ac[lags])/ac[0])
    curve = np.mean(curves,axis=0)
    profile = np.maximum.reduceat(curve,bins)
    if not np.linalg.norm(profile):
        return None
    return lags[curve.argmax()],profile/np.linalg.norm(profile),profile




def study(key,name,digest):
    return read((Path(sys.argv[1]) if key in ('audioscreen','audiolink','audiorhythmguard','audiorhythmtransfer','pcmshort','audioindependence') else here)/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(Path(sys.argv[1])/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
pairs = [r for r in study('audioguardduplicate','pairs',
         'ea275032f87113bfa21e97bcde9ff28895e2cf7d808f48e7c29e6e8f5f96010b') if r['batch']=='wide'
         and r['height']==r['guard']=='5']
assert len(pairs)==13
targets = ('237','238','239','240','256','257')
gallery = [r for r in slots if r['panel']=='duration' and r['clip'] in targets and int(r['available'])
           and r['earlier']=='2005-02-01' and {meta[i]['label'] for i in r['pair'].split()}=={'5130','5560'}]
assert len(gallery)==348
old = {(r['clip'],r['pair']):r for r in study('audioguardreject','trials',
       '117cbaaf18845fcb1ee314a1d07256716f9105911566f2fea5d9d6a8a50cba44')
       if r['panel']=='duration' and r['arm']=='both'}
ref = {r['clip']:int(float(r['x39'])) for r in read(here/'id-pooledlag-features.csv',
            '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
offset = {r['clip']:int(r['offset']) for r in anchors}
clock = {r['clip']:r['component'] for r in anchors}
bank = {r[k] for r in pairs for k in ('a','b')}
ids = bank | {i for r in gallery for i in r['pair'].split()}
audio,cuts,lags_by_clip = {},{},{}
clips = []
for i in sorted(ids):
    x = audio[i] = read_pcm(str(paths[i]))[0][:,0].astype(float)
    marks = [int(a['local']) for a in anchors if a['clip']==i]
    assert len(marks)==5
    y = abs(sosfiltfilt(sos,x))
    peaks = find_peaks(y)[0]
    for width in (0,88,44):
        times = []
        for t in marks:
            if width==0:
                times.append(t)
            else:
                local = peaks[abs(peaks-t)<=width]
                if len(local):
                    times.append(int(local[y[local].argmax()]))
        cuts[i,width] = times
        val = measure(x,times) if len(set(times))==5 else None
        lag = lags_by_clip[i,width] = int(val[0]) if val else None
        if not width:
            assert lag==ref[i]
        clips.append(dict(clip=i,day=meta[i]['day'],duplicate=int(i in bank),width=width,lag=lag,
                          changed=sum(t!=u for t,u in zip(times,marks)),within=sum(abs(t-u)<441 for t,u in combinations(times,2)),
                          centers=' '.join(map(str,times))))
write('clips',clips)
results = []
for pair in pairs:
    a,b = pair['a'],pair['b']
    assert clock[a]==clock[b]
    x,y = audio[a],audio[b]
    u,v = offset[a],offset[b]
    start,end = max(u,v),min(u+len(x),v+len(y))
    assert end-start==int(pair['frames'])
    assert np.array_equal(x[start-u:end-u],y[start-v:end-v])
    for width in (0,88,44):
        left,right = cuts[a,width],cuts[b,width]
        assert len(set(left))==len(set(right))==5
        deltas = []
        for t,s in product(left,right):
            delta = abs(u+t-v-s)
            if delta<441:
                l,h = max(u+t,v+s)-88,min(u+t,v+s)+353
                assert np.array_equal(x[l-u:h-u],y[l-v:h-v])
            deltas.append(delta)
        distinct = len({u+t for t in left}|{v+s for s in right})
        assert distinct==10-deltas.count(0)
        results.append(dict(a=a,b=b,day=pair['day'],width=width,distinct=distinct,exact=deltas.count(0),
                            partial=sum(0<d<441 for d in deltas),min_gap=min(deltas),
                            lag_a=lags_by_clip[a,width],lag_b=lags_by_clip[b,width]))
write('pairs',results)
decisions = []
for r in gallery:
    q = r['clip']
    a,b = r['pair'].split()
    prev = old[q,r['pair']]['marked_offer']
    for width in (0,88,44):
        lq,la,lb = [lags_by_clip[i,width] for i in (q,a,b)]
        winner = ''
        reason = 'unavailable'
        if None not in (lq,la,lb):
            left,right = abs(lq-la),abs(lq-lb)
            reason = 'tie' if left==right else 'below' if -min(left,right)<float(r['peak_cut']) else 'issue'
            if reason=='issue':
                winner = a if left<right else b
        offer = meta[winner]['label'] if winner else ''
        if not width:
            assert offer==prev
        decisions.append(dict(clip=q,pair=r['pair'],width=width,offer=offer,reason=reason,
                              component=meta[winner]['component'] if winner else '',
                              hit=int(offer==r['label']),wrong=int(bool(offer) and offer!=r['label'] and r['role']=='query'),
                              false=int(bool(offer) and r['role']=='outsider'),refused=int(not offer),
                              retained=int(bool(offer) and offer==prev),lost=int(bool(prev) and not offer),
                              new=int(bool(offer) and not prev),switched=int(bool(prev and offer) and prev!=offer)))
write('decisions',decisions)
summary = []
for width in (0,88,44):
    for q in (*targets,'all'):
        group = [r for r in decisions if r['width']==width and q in ('all',r['clip'])]
        names = {r['offer'] for r in group if r['offer']}
        components = {r['component'] for r in group if r['offer']}
        confirmed = next(iter(names)) if q!='all' and len(names)==1 and len(components)>=2 else ''
        summary.append(dict(width=width,clip=q,slots=len(group),confirmed=confirmed,
                            **{k:sum(r[k] for r in group) for k in list(group[0])[6:]}))
write('summary',summary)

prior = read(here/'id-sharedmarks-pairs.csv','0a68a7b31dab402235d0b0d24d20f67f9a173a99c669cc308476427b3e85eeb4')
for r in results:
    if r['width']==0:
        matched = [s for s in prior if {s['clip1'],s['clip2']}=={r['a'],r['b']}]
        for k in ('exact','partial'):
            assert r[k]==sum(int(s[k]) for s in matched)
for width in (0,88,44):
    aligned = {(clock[i],offset[i]+t) for i in bank for t in cuts[i,width]}
    assert len(aligned)==130-sum(r['exact'] for r in results if r['width']==width)
