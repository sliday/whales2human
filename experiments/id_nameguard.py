"""Single exclusion-radius control on all complete catalogue seconds."""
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
    with (here/f'id-nameguard-{key}.csv').open('w') as f:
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


def pool(c,j,radius):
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
            active[max(0,p-radius):p+radius+1] = False
    if radius==441:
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


def match(picks,marks):
    hits = {}
    for k,p in enumerate(picks,1):
        cand = sorted((abs(t-p),i,a) for t,i,a in marks if abs(t-p)<=88)
        if cand and (len(cand)==1 or cand[0][0]<cand[1][0]):
            _,i,a = cand[0]
            if a in clean[i]:
                assert (i,a) not in hits
                hits[i,a] = k
    return hits


def replay():
    for c,j in grid:
        _,_,wide,start = pool(c,j,441)
        _,_,narrow,_ = pool(c,j,176)
        marks = [(a+offsets[c][i]-start,i,a) for i,a,_ in by_comp[c]
                 if 0<=a+offsets[c][i]-start<44100]
        names = {meta[i]['label'] for _,i,_ in marks}
        day, = {meta[i]['day'] for i in offsets[c]}
        original = {(i,a) for _,i,a in marks if (i,a) in selected}
        assert len(original) in [0,4]
        panel = 'selected' if c in exclude else 'other'
        row = dict(component=c,second=j,day=day,panel=panel,
                   wide_picks=' '.join(map(str,wide[:13])),narrow_picks=' '.join(map(str,narrow[:13])),
                   n=1,clipped=int(grid[c,j]['clipped']),quartet=int(bool(original)))
        credited = {}
        for label,picks in [('wide',wide),('narrow',narrow)]:
            assert len(picks)>=13
            hit = match(picks[:13],marks)
            credited[label] = hit
            row[label+'_complete'] = int(bool(original) and original<=set(hit))
            for n in (4,13):
                secondary = {k+1 for k,p in enumerate(picks[:n]) if any(abs(q-p)<=441 for q in picks[:k])}
                counts = Counter(meta[i]['label'] for (i,a),rank in hit.items() if rank<=n)
                prefix = f'{label}_{n}_'
                row[prefix+'hits'] = sum(counts.values())
                row[prefix+'unmatched'] = n-sum(counts.values())
                row[prefix+'secondary'] = len(secondary)
                row[prefix+'secondary_unmatched'] = len(secondary-set(hit.values()))
                row[prefix+'supported'] = int(len(names)==2 and all(counts[v]>=2 for v in names))
        row['gained_sets'] = int(row['narrow_complete']>row['wide_complete'])
        row['lost_sets'] = int(row['narrow_complete']<row['wide_complete'])
        for group in ('all','original','remaining'):
            terms = {(i,a) for _,i,a in marks if a in clean[i] and
                     (group=='all' or (group=='original' and (i,a) in original)
                      or (group=='remaining' and panel=='selected' and (i,a) not in original))}
            row[group+'_n'] = len(terms)
            row[group+'_gain'] = len(terms & (set(credited['narrow'])-set(credited['wide'])))
            row[group+'_loss'] = len(terms & (set(credited['wide'])-set(credited['narrow'])))
            row[group+'_both'] = len(terms & set(credited['wide']) & set(credited['narrow']))
            if group=='all':
                for i,a in sorted(terms):
                    trace.append(dict(component=c,second=j,day=day,panel=panel,clip=i,anchor=a,
                                      supplied=int((i,a) in original),
                                      wide=credited['wide'].get((i,a),0),
                                      narrow=credited['narrow'].get((i,a),0)))
        yield row


def summary(rows):
    for panel in ['all','selected','other']:
        data = [r for r in rows if panel=='all' or r['panel']==panel]
        subsets = [('all','',data)]
        for day in sorted({r['day'] for r in data}):
            subsets.append(('day',day,[r for r in data if r['day']==day]))
            subsets.append(('drop_day',day,[r for r in data if r['day']!=day]))
        for scope,key,sub in subsets:
            yield dict(panel=panel,scope=scope,key=key,components=len({r['component'] for r in sub}),
                       **{k:sum(r[k] for r in sub) for k in list(rows[0])[6:]})


trace = []
rows = list(replay())
assert len(trace)==1116 and len(rows)==257
write('marks',trace)
write('seconds',rows)
write('summary',list(summary(rows)))
