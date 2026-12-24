"""Pulse deletion and lag jitter under frozen historical peak thresholds."""
from collections import defaultdict, Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys
import wave
import numpy as np

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audiopeakfragile-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


rows = read(Path(sys.argv[2]),'2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(root/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
features = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
            '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
marks = defaultdict(list)
for r in read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    marks[r['clip']].append(int(r['local']))
paths = {str(i):root/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
lags = np.arange(89,221)
starts = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
lag,profile = {},{}
clips = sorted({i for r in rows for i in [r['clip'],*r['pair'].split()]},key=int)
for i in clips:
    with wave.open(str(paths[i]),'rb') as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        x = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)
    curves = []
    for t in marks[i]:
        v = x[t-88:t+353]
        assert len(v)==441
        c = np.correlate(v-v.mean(),v-v.mean(),'full')[440:]
        assert c[0]>0
        curves.append(abs(c[lags])/c[0])
    curves = np.array(curves)
    means = np.array([curves.mean(axis=0)]+[np.delete(curves,j,axis=0).mean(axis=0) for j in range(len(curves))])
    lag[i] = lags[means.argmax(axis=1)]
    by_subtraction = curves.sum(axis=0)-curves
    np.testing.assert_array_equal(lag[i][1:],lags[by_subtraction.argmax(axis=1)])
    bins = np.maximum.reduceat(means,starts,axis=1)
    assert lag[i][0]==float(features[i]['x39'])
    np.testing.assert_allclose(bins[0],[float(features[i][f'x{j}']) for j in range(9,39)],rtol=0,atol=1e-12)
    indices = bins.argmax(axis=1)
    assert np.array_equal(indices,lag[i]*10000//44100-20)
    profile[i] = bins/np.linalg.norm(bins,axis=1,keepdims=True)
    assert len(curves)==5
from itertools import product
from statistics import mean

jitter = np.array(list(product((-1,0,1),repeat=3)))
single = jitter[np.sum(abs(jitter),axis=1)==1]
assert len(single)==6
deletions = np.array(list(product(range(1,6),repeat=3)))
status = ('hit','wrong','member_hold','false_accept','outsider_hold')
output = []
for line,r in enumerate(rows,2):
    q = r['clip']
    a,b = r['pair'].split()
    ids = q,a,b
    labels = [meta[i]['label'] for i in ids]
    assert r['label']==labels[0] and (labels[0] in labels[1:])==(r['role']=='query')
    matrix = np.array([lag[i] for i in ids])
    base = matrix[:,0]
    best = -min(abs(base[0]-base[1:]))
    winner = '' if abs(base[0]-base[1])==abs(base[0]-base[2]) else labels[np.argmin(abs(base[0]-base[1:]))+1]
    assert best==float(r['peak']) and winner==r['peak_winner']
    r['labels'] = labels
    if not int(r['available']):
        continue
    cut = float(r['peak_cut'])
    assert int(r['peak_accept'])==int(bool(winner) and best>=cut)
    initial = None
    r['variants'] = {}
    for mode,arr in [('original',base[None,:]),('delete',matrix[np.arange(3),deletions]),
                     ('single',base+single),('jitter',base+jitter)]:
        d = abs(arr[:,0,None]-arr[:,1:])
        valid = (-d.min(axis=1)>=cut)&(d[:,0]!=d[:,1])
        correct = np.array(labels[1:])[d.argmin(axis=1)]==labels[0]
        codes = np.where(valid,np.where(correct,0,1),2) if r['role']=='query' else np.where(valid,3,4)
        counts = np.bincount(codes,minlength=5)
        if mode=='original':
            initial = status[codes[0]]
            r['initial'] = initial
        if mode=='jitter':
            assert all(status[codes[j]]==initial for j in (0,13,26))
        # Recheck the deletion grid from marginal lag multiplicities.
        if mode=='delete':
            verify = Counter()
            freq = [Counter(v[1:]) for v in matrix]
            for x,y,z in product(*freq):
                left,right = abs(x-y),abs(x-z)
                issue = left!=right and min(left,right)<=-cut
                match = labels[1 if left<right else 2]==labels[0]
                if r['role']=='query':
                    key = ('hit' if match else 'wrong') if issue else 'member_hold'
                else:
                    key = 'false_accept' if issue else 'outsider_hold'
                verify[key] += freq[0][x]*freq[1][y]*freq[2][z]
            assert list(counts)==[verify[k] for k in status]
        result = dict(zip(status,counts.tolist()))
        r['variants'][mode] = result
        output.append(dict(line=line,mode=mode,initial=initial,n=len(arr),**result))
write('slots',output)

summary = []
for panel in ('duration','unmixed'):
    source = [r for r in rows if r['panel']==panel]
    cuts = [('all','')]
    for field in ('day','drop_day','drop_label'):
        cuts += [(field,k) for k in sorted({v for r in source for v in
                  (r['labels'] if field=='drop_label' else [r['day'],r['earlier']])})]
    for field,v in cuts:
        eligible = [r for r in source if not v or (field=='day' and r['day']==v)
                    or (field=='drop_day' and v not in (r['day'],r['earlier']))
                    or (field=='drop_label' and v not in r['labels'])]
        available = [r for r in eligible if 'initial' in r]
        for group in ('all','query','outsider','hit'):
            sub = [r for r in available if group in ('all',r['role'],r['initial'])]
            clips = defaultdict(list)
            for r in sub:
                clips[r['clip']].append(r)
            for mode in ('original','delete','single','jitter'):
                def count(r,k):
                    return r['variants'][mode][k]

                def rate(r,k):
                    return count(r,k)/sum(r['variants'][mode].values())

                item = dict(panel=panel,cut=field,value=v,group=group,mode=mode,
                            unavailable=len(eligible)-len(available) if group=='all' else '',
                            slots=len(sub),clips=len(clips))
                for k in status:
                    item[k] = sum(rate(r,k) for r in sub)
                    item[k+'_clip'] = mean(mean(rate(r,k) for r in g) for g in clips.values()) if clips else ''
                    item[k+'_any'] = sum(count(r,k)>0 for r in sub)
                    item[k+'_clips_any'] = len({r['clip'] for r in sub if count(r,k)>0})
                item['always_hit'] = sum(rate(r,'hit')==1 for r in sub)
                item['always_hit_clips'] = len({r['clip'] for r in sub if rate(r,'hit')==1})
                summary.append(item)
write('summary',summary)
