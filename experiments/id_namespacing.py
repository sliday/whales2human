"""Blocker spacing and lag on nonoverlapping panels."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import csv
import sys
import wave
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt

here = Path(__file__).parent
root,anchor_path,folder,selected_path = map(Path,sys.argv[1:])


def read(name,digest):
    path = folder/f'id-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namespacing-{key}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def key(r):
    return r['component'],r['second']


def feature(x):
    v = x-x.mean()
    c = np.correlate(v,v,'full')[440:]
    assert len(v)==441 and c[0]>0
    return abs(c[89:221])/c[0],np.sqrt(np.mean(v*v))


def lag(x,y):
    return int(np.argmax(x[0]+y[0]))+89


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


meta = {r['clip']:r for r in checked(here/'id-pooledlag-features.csv',
         '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
anchors = checked(anchor_path,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
grid = read('namedaypool-peaks','3e1b14af030838a13058e92a39cfff4b5d5f66213be26a1fa893cacc1b283180')
audio = {}
digest = sha256()
for i in range(1,363):
    path = root/'S07'/f'{i}.wav'
    digest.update(sha256(path.read_bytes()).digest())
    if str(i) in meta:
        with wave.open(str(path)) as f:
            audio[str(i)] = np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07 release mismatch')

freq = Counter(r['window'] for r in anchors)
affected = {r['clip'] for r in anchors if freq[r['window']]>1}
offsets,clip_marks = defaultdict(dict),defaultdict(list)
component = {}
for r in anchors:
    i,c = r['clip'],r['component']
    assert component.setdefault(i,c)==c
    assert offsets[c].setdefault(i,int(r['offset']))==int(r['offset'])
    clip_marks[i].append(int(r['local']))


def union(c):
    origin = min(offsets[c].values())
    stop = max(len(audio[i])+t for i,t in offsets[c].items())
    x = np.zeros(stop-origin)
    valid = np.zeros(len(x),bool)
    for i,t in offsets[c].items():
        a = t-origin
        sl = slice(a,a+len(audio[i]))
        assert np.array_equal(audio[i][valid[sl]],x[sl][valid[sl]])
        x[sl] = audio[i]
        valid[sl] = True
    assert valid.all()
    return x,origin


grid = {key(r):r for r in grid}
sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')


def pool(c,j):
    x,origin = union(c)
    start = int(j)*44100
    a,b = start-882,start+44100+882
    lo,hi = max(0,a),min(len(x),b)
    z = abs(sosfiltfilt(sos,np.pad(x[lo:hi]/32768,(lo-a,b-hi),mode='reflect')))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=882)&(peaks<44982)]-882
    v = z[882:-882]
    active = np.ones(44100,bool)
    ordered = []
    for p in peaks[np.argsort(-v[peaks],kind='stable')]:
        if active[p]:
            ordered.append(int(p))
            active[max(0,p-441):p+442] = False
    assert ordered[:13]==list(map(int,grid[c,j]['picks'].split()))
    return v,peaks,ordered,origin+start


selected = {(r['clip'],int(r['anchor'])):r for r in checked(selected_path,
            'a3c0d5c3d24b956bdd196f63a9204ec294692c9bea4c02e45b006d12e9e0ce02')}
exclude = {r['component'] for r in selected.values()}
assert len(exclude)==18
by_comp = defaultdict(list)
for r in anchors:
    by_comp[r['component']].append((r['clip'],int(r['local']),r['window']))
clean = defaultdict(dict)
for c,marks in by_comp.items():
    shifts = offsets[c]
    times = np.array([a+shifts[i] for i,a,w in marks])
    for (i,a,w),t in zip(marks,times):
        if freq[w]==1 and sum(abs(times-t)<=441)==1:
            clean[i][a] = feature(audio[i][a-88:a+353])[0]


def replay():
    for c,j in grid:
        v,peaks,ordered,start = pool(c,j)
        marks = [(a+offsets[c][i]-start,i,a) for i,a,_ in by_comp[c]]
        for t,i,a in marks:
            if not (0<=t<44100 and a in clean[i]):
                continue
            if (i,a) in selected:
                panel = 'selected'
            elif c not in exclude:
                panel = 'other'
            else:
                continue
            near = peaks[abs(peaks-t)<=88]
            rank = next((k+1 for k,p in enumerate(ordered) if abs(p-t)<=88),0)
            state = ('absent' if not len(near) else 'suppressed' if not rank else
                     'beyond' if rank>13 else 'matched')
            if panel=='selected':
                assert state==selected[i,a]['state']
            row = dict(panel=panel,component=c,second=j,day=meta[i]['day'],clip=i,anchor=a,
                       state=state,rank=rank,maximum='',block_rank='',delta='',links='',lag='',other_lag='')
            if state=='suppressed':
                m = int(near[v[near].argmax()])
                k,p = next((k+1,p) for k,p in enumerate(ordered) if abs(p-m)<=441)
                assert v[p]>=v[m] and abs(p-t)>88
                others = [curve for u,curve in clean[i].items() if u!=a]
                links = sum(abs(p-u)<=88 for u,b,d in marks if (b,d)!=(i,a))
                row.update(maximum=m-t,block_rank=k,delta=p-t,links=links,
                           lag=int(clean[i][a].argmax())+89,
                           other_lag=int(np.mean(others,axis=0).argmax())+89 if others else '')
            yield row


def test(rows,k):
    sub = [r for r in rows if r[k]!='']
    lags = np.array([r[k] for r in sub])
    dist = np.array([abs(r['delta']) for r in sub])
    sizes = Counter(r['component'] for r in sub)
    weights = np.array([1/sizes[r['component']]/len(sizes) for r in sub])
    strata = defaultdict(list)
    for i,r in enumerate(sub):
        strata[r['day']].append(i)
    rng = np.random.default_rng(2298)
    null = np.zeros(9999)
    observed = weights@abs(lags-dist)
    variable = 0
    for ids in strata.values():
        variable += len(ids)*int(len(set(lags[ids]))>1)
        draws = rng.permuted(np.broadcast_to(lags[ids],(9999,len(ids))),axis=1)
        null += abs(draws-dist[ids])@weights[ids]
    return {k+'_n':len(sub),k+'_variable':variable,k+'_obs':observed,
            k+'_null':null.mean(),k+'_tail':(1+sum(null<=observed+1e-10))/10000}


def summary(rows):
    for panel in ['selected','other']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for d in sorted({r['day'] for r in data}):
            subsets.append(('day',d,[r for r in data if r['day']==d]))
            subsets.append(('drop_day',d,[r for r in data if r['day']!=d]))
        for scope,d,sub in subsets:
            s = [r for r in sub if r['state']=='suppressed']
            counts = Counter(r['state'] for r in sub)
            out = dict(panel=panel,scope=scope,day=d,n=len(sub),components=len({r['component'] for r in sub}),
                       **{k:counts[k] for k in ['matched','beyond','absent','suppressed']},
                       blocks=len({r['component'] for r in s}),
                       unique_blockers=len({(r['component'],r['second'],r['block_rank']) for r in s}),
                       earlier=sum(r['delta']<0 for r in s),later=sum(r['delta']>0 for r in s),
                       zero=sum(r['links']==0 for r in s),one=sum(r['links']==1 for r in s),
                       many=sum(r['links']>1 for r in s),
                       median=np.median([abs(r['delta']) for r in s]) if s else '')
            for k in ['lag','other_lag']:
                if any(r[k]!='' for r in s):
                    out.update(test(s,k))
            yield out


rows = list(replay())
assert sum(r['panel']=='selected' for r in rows)==80
write('marks',rows)
write('summary',list(summary(rows)))
