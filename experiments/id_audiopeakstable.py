"""Matched deletion of pulse contributions in fixed lag and cosine comparisons."""
from collections import defaultdict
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
    with (here/f'id-audiopeakstable-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


rows = read(Path(sys.argv[2]),'37e05d4f5d85210d56cab9ba819a80c4b5ca2f7806eb9d4b9152aecfc24d63a4')
assert len(rows)==2656 and sum(int(r['unmixed']) for r in rows)==109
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
roles = ('query','same','rival')
clips = sorted({r[k] for r in rows for k in roles},key=int)
unmixed = {r[k] for r in rows if int(r['unmixed']) for k in roles}
audit = []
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
    shift = abs(lag[i][1:]-lag[i][0])
    audit.append(dict(clip=i,unmixed_panel=int(i in unmixed),pulses=len(curves),
                      changed=sum(shift>0),bin_changed=sum(indices[1:]!=indices[0]),
                      beyond_four=sum(shift>4),maximum=max(shift)))
write('clips',audit)


def credit(delta):
    return np.where(abs(delta)<=1e-12,.5,(delta>0).astype(float))


modes = ('full','independent','synchronized',*roles)
metrics = ('credit','changed','flip','any_change','any_flip','any_tie')
values = []
for r in rows:
    q,a,b = (r[k] for k in roles)
    n = len(marks[q])
    assert n==len(marks[a])==len(marks[b]) and n>=4
    ca,cb = (profile[q]@profile[i].T for i in (a,b))
    da,db = (abs(lag[q][:,None]-lag[i][None,:]) for i in (a,b))
    results = []
    for full,arr in [('native',credit(db[:,None,:]-da[:,:,None])),('full',credit(ca[:,:,None]-cb[:,None,:]))]:
        base = arr[0,0,0]
        assert base==float(r[full])
        variants = ([base],arr[1:,1:,1:],arr[tuple([np.arange(1,n+1)]*3)],
                    arr[1:,0,0],arr[0,1:,0],arr[0,0,1:])
        series = []
        for v in variants:
            v = np.asarray(v)
            changes = abs(v-base)
            series.append([v.mean(),(changes>0).mean(),(changes==1).mean(),
                           (changes>0).any(),(changes==1).any(),(v==.5).any()])
        results.append(series)
    values.append(results)
values = np.array(values)
# Independently count the decisions using squared distances and a loop over query deletions.
for i,r in enumerate(rows):
    q,a,b = (r[k] for k in roles)
    counts = np.zeros(2)
    for j in range(1,len(lag[q])):
        scores = []
        for ref in (a,b):
            scores.append(np.stack([abs(lag[q][j]-lag[ref][1:]),
                                    np.sum((profile[q][j]-profile[ref][1:])**2,axis=1)/2]))
        counts += credit(scores[1][:,None,:]-scores[0][:,:,None]).mean(axis=(1,2))
    np.testing.assert_allclose(values[i,:,1,0],counts/(len(lag[q])-1),atol=1e-12,rtol=0)


def avg(ix,keys=(('day',),('name',),('query',),('earlier','other'))):
    if not keys:
        return values[ix].mean(axis=0)
    groups = defaultdict(list)
    for i in ix:
        groups[tuple(rows[i][k] for k in keys[0])].append(i)
    return np.mean([avg(g,keys[1:]) for g in groups.values()],axis=0)


summary = []
for panel in ('all','unmixed'):
    ix = [i for i,r in enumerate(rows) if panel=='all' or int(r['unmixed'])]
    cuts = [('all','')]
    for field,cols in [('day',['day']),('drop_day',['day','earlier']),('drop_label',['name','other'])]:
        cuts.extend((field,v) for v in sorted({rows[i][k] for i in ix for k in cols}))
    for field,v in cuts:
        sub = [i for i in ix if not v or (field=='day' and rows[i]['day']==v)
               or (field=='drop_day' and v not in (rows[i]['earlier'],rows[i]['day']))
               or (field=='drop_label' and v not in (rows[i]['name'],rows[i]['other']))]
        means = avg(sub) if sub else None
        for j,mode in enumerate(modes):
            item = dict(panel=panel,cut=field,value=v,mode=mode,triples=len(sub),
                        queries=len({rows[i]['query'] for i in sub}),days=len({rows[i]['day'] for i in sub}))
            for h,metric in enumerate(('lag','profile')):
                for m,k in enumerate(metrics):
                    item[metric+'_'+k] = means[h,j,m] if sub else ''
                item[metric+'_changed_triples'] = int(values[sub,h,j,3].sum())
                item[metric+'_flipped_triples'] = int(values[sub,h,j,4].sum())
            summary.append(item)
write('summary',summary)
