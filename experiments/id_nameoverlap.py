"""Enumerate attainable quartet patterns once per merged component."""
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
    with (here/f'id-nameoverlap-{key}.csv').open('w') as f:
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


sos = butter(4,(3000,20000),btype='bandpass',fs=44100,output='sos')


fs = 44100


def search(x,start,stop):
    left,right = max(start-882,0),min(stop+882,len(x))
    y = np.pad(x[left:right]/32768,(left-start+882,stop+882-right),mode='reflect')
    z = abs(sosfiltfilt(sos,y))
    pos = find_peaks(z)[0]
    pos = pos[(pos>=882)&(pos<882+stop-start)]
    indices = []
    for _ in range(13):
        t = pos[np.argmax(z[pos])]
        indices.append(t)
        pos = pos[abs(pos-t)>441]
    return np.array(indices)-882+start,z[indices]


from itertools import combinations,product

previous = {r['component']:r for r in read('namewindow-decisions',
            '4a58b25e5da44053bf69a1ccf7af1f09bc0b457f3fb77f64296a4b04f24fd455') if r['method']=='whole'}


def freeze():
    for c,r in previous.items():
        x,origin = union(c)
        p,h = search(x,0,len(x))
        assert list(p[:4])==list(map(int,r['positions'].split()))
        yield dict(component=c,origin=origin,samples=len(x),picks=' '.join(map(str,p)))


def patterns(groups):
    out = set()
    overlaps = False
    for a,b in product(*groups):
        if len(a)<2 or len(b)<2:
            continue
        overlaps |= max(min(a),min(b))<min(max(a),max(b))
        for x,y in product(combinations(a,2),combinations(b,2)):
            labels = ''.join(v for t,v in sorted([(t,'A') for t in x]+[(t,'B') for t in y]))
            out.add('alternating' if labels in ('ABAB','BABA') else
                    'nested' if labels in ('ABBA','BAAB') else 'sequential')
    assert overlaps==bool(out & {'alternating','nested'})
    return out


def evaluate(frozen):
    by_comp = defaultdict(list)
    for r in anchors:
        by_comp[r['component']].append((int(r['local'])+int(r['offset']),r['clip'],r['window']))
    for r in frozen:
        c = r['component']
        old = previous[c]
        day = old['day']
        raw = by_comp[c]
        names = sorted({meta[i]['label'] for t,i,w in raw})
        assert names==old['names'].split()
        gallery = {q['label'] for i,q in meta.items() if q['day']<day and i not in affected}
        past = len(names)==2 and set(names)<=gallery
        peaks = [int(p)+r['origin'] for p in r['picks'].split()]
        clean = [(t,i) for t,i,w in raw if freq[w]==1 and sum(abs(t-u)<=441 for u,_,_ in raw)==1]
        hits = [(t,i) for t,i in clean if min(abs(t-p) for p in peaks)<=88]
        for mode in ('row','label'):
            baseline = set()
            for source,marks in [('all',clean),('pool',hits)]:
                cells = defaultdict(lambda:defaultdict(list))
                for t,i in marks:
                    n = meta[i]['label']
                    cells[n][i if mode=='row' else n].append(t)
                out = patterns([list(cells[n].values()) for n in names]) if len(names)==2 else set()
                if source=='all':
                    baseline = out
                    if mode=='label':
                        assert int(bool(out))==int(old['ceiling']) and int(bool(out) and past)==int(old['prior_ceiling'])
                assert out<=baseline
                overlap = bool(out & {'alternating','nested'})
                yield dict(component=c,day=day,names=' '.join(names),mode=mode,source=source,
                           past=int(past),marks=len(marks),balanced=int(bool(out)),overlap=int(overlap),
                           sequential_only=int(bool(out) and not overlap),
                           alternating=int('alternating' in out),nested=int('nested' in out),
                           both=int({'alternating','nested'}<=out),sequential=int('sequential' in out),
                           options=' '.join(sorted(out)),lost_overlap=int(not overlap and bool(baseline & {'alternating','nested'})))


def summary(rows):
    for mode,source,past in product(('row','label'),('all','pool'),(0,1)):
        sub = [r for r in rows if r['source']==source and r['mode']==mode and r['past']>=past]
        scopes = [('total','',sub)]
        for field in ('day','names'):
            for v in sorted({r[field] for r in sub}):
                scopes.append((field,v,[r for r in sub if r[field]==v]))
                if field=='day':
                    scopes.append(('omit',v,[r for r in sub if r['day']!=v]))
        for scope,v,part in scopes:
            yield dict(mode=mode,source=source,past_required=past,scope=scope,value=v,n=len(part),
                       **{k:sum(r[k] for r in part) for k in ('balanced','overlap','sequential_only','alternating','nested','both','sequential','lost_overlap')})


frozen = list(freeze())
assert len(frozen)==173
write('peaks',frozen)
rows = list(evaluate(frozen))
write('decisions',rows)
write('summary',list(summary(rows)))

# Independent sorted-peak selection and row/label totals.
assert len(rows)==692
for r in frozen:
    x,_ = union(r['component'])
    z = abs(sosfiltfilt(sos,np.pad(x/32768,882,mode='reflect')))
    p = find_peaks(z)[0]
    p = p[(p>=882)&(p<len(x)+882)]
    keep = []
    for t in p[np.argsort(-z[p],kind='stable')]:
        if all(abs(t-u)>441 for u in keep):
            keep.append(t)
            if len(keep)==13:
                break
    assert list(np.array(keep)-882)==list(map(int,r['picks'].split()))
for r in rows:
    assert r['overlap']==r['alternating']+r['nested']-r['both']
    assert r['balanced']==r['overlap']+r['sequential_only']
