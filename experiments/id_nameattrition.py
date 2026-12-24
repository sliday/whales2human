"""Decompose center and rank losses for four anonymous peaks."""
from collections import defaultdict, Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import csv
import sys
import wave
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt

here = Path(__file__).parent
root,anchor_path,folder,center_path,blind_path,free_path = map(Path,sys.argv[1:])


def read(name,digest):
    path = folder/f'id-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-nameattrition-{key}.csv').open('w') as f:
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


def solve(cuts,refs,group):
    if group=='level':
        order = sorted(range(4),key=lambda j:-cuts[j][1])
        if cuts[order[1]][1]==cuts[order[2]][1]:
            return {}
        pairs = [order[:2]]
    elif group=='given':
        pairs = [(0,1)]
    else:
        pairs = [(0,i) for i in range(1,4)]
    costs = {}
    for pair in pairs:
        comp = sorted(set(range(4))-set(pair))
        p,q = lag(*(cuts[i] for i in pair)),lag(*(cuts[i] for i in comp))
        for a,b in permutations(sorted(refs),2):
            assignment = tuple(a if i in pair else b for i in range(4))
            costs[assignment] = abs(p-refs[a])+abs(q-refs[b])
    return costs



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


def gallery(day):
    cells = defaultdict(lambda:defaultdict(list))
    for i,r in meta.items():
        if i not in affected and r['day']<day:
            curves = [feature(audio[i][t-88:t+353])[0] for t in clip_marks[i]]
            cells[r['label']][component[i]].append(int(np.mean(curves,axis=0).argmax())+89)
    return {n:np.median([np.median(v) for v in group.values()]) for n,group in cells.items()}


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
queries = {key(r):r for r in read('nameref-decisions','963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')}
marks = defaultdict(list)
for r in checked(center_path,'2651d8d69fec1569b58419818dbae0c73a5c9108ed6f900db447903bada5c93e'):
    marks[key(r)].append(r)
blind = {key(r):r for r in checked(blind_path,
         '1bb95bc8f5856691c3fe8ee0a6621b3d9c204f58bbff03611fcb24f083acd8d5') if r['mode']=='intact'}
free = {(key(r),r['position'],r['group']):r for r in checked(free_path,
         'e1e3ed70ca8929ff960e9f1c562bf0c1437da87c855db5f5775660df9448d660')
        if r['mode']=='intact' and r['labels']=='all' and r['group']!='given'}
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


def inspect(q):
    c,j = key(q)
    v,peaks,ordered,start = pool(c,j)
    for m in marks[c,j]:
        a,i = int(m['anchor']),m['clip']
        t = a+offsets[c][i]-start
        assert t==int(m['ref']) and m['valid']=='1'
        lo,hi = max(0,t-88),min(len(v),t+89)
        best = lo+int(np.argmax(v[lo:hi]))
        assert best-t==int(m['delta']) and a+best-t==int(m['center'])
        rank = next((k+1 for k,p in enumerate(ordered) if lo<=p<hi),0)
        nearby = int(((peaks>=lo)&(peaks<hi)).sum())
        state = ('absent' if not nearby else 'suppressed' if not rank else
                 'beyond' if rank>13 else 'matched')
        assert bool(m['previous'])==(state=='matched')
        if m['previous']:
            assert int(m['previous'])-a==ordered[rank-1]-t
            assert (ordered[rank-1]==best)==bool(int(m['same']))
        yield dict(component=c,second=j,clip=i,anchor=a,center=a+best-t,
                   candidates=nearby,rank=rank,state=state,peak=int(best in peaks),
                   survives=int(best in ordered),pool_size=len(ordered))


def replay():
    for k,q in queries.items():
        trace = list(inspect(q))
        audit.extend(trace)
        complete = all(t['state']=='matched' for t in trace)
        uncapped = all(t['rank'] for t in trace)
        if complete:
            assert all(m['previous']==m['center'] for m in marks[k])
        assert [x['group'] for x in marks[k]]==['0','0','1','1']
        truth = tuple(meta[t['clip']]['label'] for t in trace)
        refs = gallery(q['day'])
        assert refs=={n:float(v) for n,v in (s.split('/') for s in blind[k]['medians'].split())}
        for method in ['joint','level']:
            row = dict(component=k[0],second=k[1],day=q['day'],names=q['names'],
                       method=method,complete=int(complete),uncapped=int(uncapped))
            for stage in ['anchor','center']:
                cuts = [feature(audio[t['clip']][t[stage]-88:t[stage]+353]) for t in trace]
                costs = solve(cuts,refs,method)
                best = [a for a,v in costs.items() if v==min(costs.values())]
                guess = best[0] if len(best)==1 else ()
                if stage=='anchor' or complete:
                    ref = free[k,stage,method]
                    assert ' '.join(guess)==ref['assignment'] and int(ref['complete'])==complete
                row[stage+'_guess'] = ' '.join(guess)
                row[stage] = 'refused' if not guess else 'exact' if guess==truth else 'wrong'
            row['final'] = row['center'] if complete else 'missing'
            yield row


audit = []
rows = list(replay())
write('marks',audit)
write('decisions',rows)
for method in ['joint','level']:
    sub = [r for r in rows if r['method']==method]
    for day in ['all']+sorted({r['day'] for r in sub}):
        cases = [r for r in sub if day=='all' or r['day']==day]
        print(method,day,len(cases),Counter((r['anchor'],r['center'],r['final']) for r in cases))
print(Counter(t['state'] for t in audit))
print(Counter((t['peak'],t['survives']) for t in audit))
print(Counter((r['complete'],r['uncapped']) for r in rows if r['method']=='joint'))
