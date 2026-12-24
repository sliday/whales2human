"""Quartet support under component-level and one-second search."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import csv
import sys
import wave
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt

here = Path(__file__).parent
root,anchor_path,folder = map(Path,sys.argv[1:])


def read(name,digest):
    path = folder/f'id-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namewindow-{key}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def key(r):
    return r['component'],r['second']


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


fs = 44100


def search(x,start,stop):
    left,right = max(start-882,0),min(stop+882,len(x))
    y = np.pad(x[left:right]/32768,(left-start+882,stop+882-right),mode='reflect')
    z = abs(sosfiltfilt(sos,y))
    pos = find_peaks(z)[0]
    pos = pos[(pos>=882)&(pos<882+stop-start)]
    indices = []
    for _ in range(4):
        t = pos[np.argmax(z[pos])]
        indices.append(t)
        pos = pos[abs(pos-t)>441]
    return np.array(indices)-882+start,z[indices]


def freeze():
    for c in offsets:
        x,origin = union(c)
        n = len(x)//fs
        full = [search(x,j*fs,(j+1)*fs) for j in range(n)]
        for j,(p,h) in enumerate(full):
            old = grid[c,str(j)]
            assert origin==int(old['origin'])
            assert list(p-j*fs)==list(map(int,old['picks'].split()[:4]))
            assert np.allclose(h,list(map(float,old['heights'].split()[:4])),rtol=1e-12,atol=1e-14)
        choice = max(range(n),key=lambda j:full[j][1][-1])
        for method,a,b,(p,h) in [('second',choice*fs,(choice+1)*fs,full[choice]),
                                 ('prefix',0,n*fs,search(x,0,n*fs)),
                                 ('whole',0,len(x),search(x,0,len(x)))]:
            yield dict(component=c,method=method,start=a,stop=b,n=n,samples=len(x),
                       positions=' '.join(map(str,p)),height4=h[-1],
                       cuts=int(min(p)>=88 and max(p)+353<=len(x)))


def evaluate(frozen):
    by_comp = defaultdict(list)
    for r in anchors:
        c = r['component']
        t = int(r['local'])+int(r['offset'])-min(offsets[c].values())
        by_comp[c].append((t,meta[r['clip']]['label'],freq[r['window']]==1))
    refs = read('namedaypool-decisions','424410ed8fee2ba640a0384250b086fc18d9515545bba0ab54bdebe67861942b')
    checks = {key(r):r for r in refs}
    for r in frozen:
        c = r['component']
        day, = {meta[i]['day'] for i in offsets[c]}
        gallery = {q['label'] for i,q in meta.items() if q['day']<day and i not in affected}
        marks = [(t,n,u and sum(abs(t-v)<=441 for v,_,_ in by_comp[c])==1)
                 for t,n,u in by_comp[c]]
        scope = [(t,n,u) for t,n,u in marks if r['start']<=t<r['stop']]
        names = {n for t,n,u in scope}
        counts = Counter(n for t,n,u in scope if u)
        ceiling = len(names)==2 and all(counts[n]>=2 for n in names)
        matched = []
        for p in map(int,r['positions'].split()):
            hits = [n for t,n,u in scope if u and abs(p-t)<=88]
            assert len(hits)<=1
            matched.append(hits[0] if hits else '-')
        balanced = len(names)==2 and all(matched.count(n)==2 for n in names)
        supported = balanced and r['cuts']
        assert not balanced or ceiling
        if r['method']=='second':
            q = checks[c,str(r['start']//fs)]
            assert int(q['eligible'])==ceiling and int(q['joint4'])==balanced
        any_full = any(int(checks[c,str(j)]['eligible']) for j in range(r['n']))
        any_past = any(int(checks[c,str(j)]['eligible']) and set(checks[c,str(j)]['names'].split())<=gallery
                       for j in range(r['n']))
        yield dict(**r,day=day,names=' '.join(sorted(names)),fixed=int(len({n for t,n,u in marks})==2),
                   matched=' '.join(matched),hits=4-matched.count('-'),ceiling=int(ceiling),
                   prior_ceiling=int(ceiling and names<=gallery),supported=int(supported),
                   prior=int(supported and names<=gallery),any_full=int(any_full),any_past=int(any_past))


def summary(rows):
    for method in ('second','prefix','whole'):
        part = [r for r in rows if r['method']==method]
        subsets = [('total','',part),('fixed','',[r for r in part if r['fixed']])]
        for field in ('day','names'):
            for s in sorted({r[field] for r in part}):
                subsets.append((field,s,[r for r in part if r[field]==s]))
                if field=='day':
                    subsets.append(('omit',s,[r for r in part if r[field]!=s]))
        first = {r['component']:r for r in rows if r['method']=='second'}
        for scope,v,sub in subsets:
            yield dict(method=method,scope=scope,value=v,n=len(sub),
                       **{k:sum(r[k] for r in sub) for k in ('cuts','hits','any_full','any_past','ceiling','prior_ceiling','supported','prior')},
                       **{k+'_'+tag:sum(r[k]-first[r['component']][k]==diff for r in sub)
                          for k in ('ceiling','supported','prior') for tag,diff in [('gain',1),('loss',-1)]})


frozen = list(freeze())
assert len(grid)==257 and len(frozen)==519
write('proposals',frozen)
rows = list(evaluate(frozen))
write('decisions',rows)
write('summary',list(summary(rows)))


def boundary(rows):
    for c in offsets:
        a,b,d = [r for r in rows if r['component']==c]
        if a['ceiling']:
            state = 'selected_second'
        elif a['any_full']:
            state = 'other_second' if d['fixed'] else 'other_second_extra_labels'
        elif b['ceiling']:
            state = 'cross_full_boundary'
        elif d['ceiling']:
            state = 'needs_tail'
        else:
            state = 'no_support'
        yield dict(component=c,day=d['day'],names=d['names'],source=state,
                   any_past=d['any_past'],whole_prior_ceiling=d['prior_ceiling'],
                   second=a['supported'],prefix=b['supported'],whole=d['supported'])


for r in frozen:
    x,_ = union(r['component'])
    a,b = r['start'],r['stop']
    y = np.pad(x/32768,882,mode='reflect')[a:b+1764]
    z = abs(sosfiltfilt(sos,y))
    pos = find_peaks(z)[0]
    pos = pos[(pos>=882)&(pos<882+b-a)]
    picks = []
    for p in pos[np.argsort(-z[pos],kind='stable')]:
        if all(abs(p-q)>441 for q in picks):
            picks.append(p)
            if len(picks)==4:
                break
    assert list(np.array(picks)-882+a)==list(map(int,r['positions'].split()))
write('boundary',list(boundary(rows)))
