"""Full-grid quartet replay with unmasked earlier references."""
from collections import defaultdict, Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
root,anchor_path,folder = map(Path,sys.argv[1:])


def read(name,digest):
    path = folder/f'id-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namepipeline-{key}.csv').open('w') as f:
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


def predict():
    galleries = {d:gallery(d) for d in sorted({r['day'] for r in meta.values()})}
    for r in grid:
        c,j = key(r)
        days = {meta[i]['day'] for i in offsets[c]}
        assert len(days)==1
        day = days.pop()
        x,origin = union(c)
        assert origin==int(r['origin'])
        p = [int(v)+44100*int(j) for v in r['picks'].split()[:4]]
        valid = len(p)==4 and min(p)>=88 and max(p)+353<=len(x)
        refs = galleries[day]
        cuts = [feature(x[t-88:t+353]) for t in p] if valid else []
        for method in ['joint','level']:
            costs = solve(cuts,refs,method) if valid and len(refs)>=2 else {}
            best = [a for a,v in costs.items() if v==min(costs.values())]
            reason = ('cuts' if not valid else 'gallery' if len(refs)<2 else
                      'rms_tie' if not costs else 'cost_tie' if len(best)>1 else 'issued')
            yield dict(component=c,second=j,day=day,method=method,valid=int(valid),gallery=len(refs),
                       names_available=' '.join(sorted(refs)),options=len(costs),minima=len(best),
                       reason=reason,guess=' '.join(best[0]) if reason=='issued' else '')


def evaluate(frozen):
    labels = {key(r):r for r in read('namedaypool-decisions','424410ed8fee2ba640a0384250b086fc18d9515545bba0ab54bdebe67861942b')}
    for r in frozen:
        c,j = key(r)
        target = labels[c,j]
        assert target['day']==r['day']
        names = target['names'].split()
        origin = min(offsets[c].values())
        clips = {i for i,t in offsets[c].items() if any((v+t-origin)//44100==int(j) for v in clip_marks[i])}
        assert set(names)=={meta[i]['label'] for i in clips}
        truth = target['assignment'].split()[:4]
        eligible = bool(int(target['joint4']))
        history = eligible and set(names)<=set(r['names_available'].split())
        guess = r['guess'].split()
        if not names:
            stage = 'empty'
        elif len(names)==1:
            stage = 'one_name'
        elif len(names)>2:
            stage = 'many_names'
        elif not int(target['eligible']):
            stage = 'insufficient'
        elif int(target['hit4'])<4:
            stage = 'unmatched'
        elif not eligible:
            stage = 'unbalanced'
        elif not history:
            stage = 'no_history'
        else:
            stage = 'supported'
        assert (stage=='supported')==history
        if not guess:
            outcome = 'refused'
        elif not history:
            outcome = 'unsupported'
        elif guess==truth:
            outcome = 'exact'
        elif all((a==truth[0])==(b==guess[0]) for a,b in zip(truth,guess)):
            outcome = 'wrong_names'
        else:
            outcome = 'wrong_split'
        yield dict(**r,rows=len(clips),names=len(names),truth=' '.join(truth),stage=stage,
                   eligible=int(eligible),history=int(history),outcome=outcome)


def summary(rows):
    for method in ['joint','level']:
        data = [r for r in rows if r['method']==method]
        subsets = [('all','',data),('single_row','',[r for r in data if r['rows']==1])]
        for field in ['day','stage','rows']:
            for v in sorted({r[field] for r in data}):
                subsets.append((field,v,[r for r in data if r[field]==v]))
        for scope,v,sub in subsets:
            out = dict(method=method,scope=scope,key=v,n=len(sub),components=len({r['component'] for r in sub}),
                       eligible=sum(r['eligible'] for r in sub),prior=sum(r['history'] for r in sub),
                       valid_prior=sum(r['history']*r['valid'] for r in sub),
                       short_gallery=sum(r['gallery']<2 for r in sub))
            for field,values in [('reason',['cuts','gallery','rms_tie','cost_tie','issued']),
                                 ('outcome',['exact','wrong_names','wrong_split','unsupported','refused'])]:
                for val in values:
                    out[val]=sum(r[field]==val for r in sub)
            yield out


frozen = list(predict())
assert len(frozen)==514
write('predictions',frozen)
rows = list(evaluate(frozen))
write('decisions',rows)
write('summary',list(summary(rows)))
