"""Upper bound with valid quartets of earlier gallery queries."""
from collections import defaultdict, Counter
from hashlib import sha256
from itertools import permutations, combinations, product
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
    with (here/f'id-nameceiling-{key}.csv').open('w') as f:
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


def subsets(names,labels):
    if len(names)!=2:
        return []
    choices = [combinations([i for i,v in enumerate(labels) if v==n],2) for n in names]
    return sorted(tuple(sorted(a+b)) for a,b in product(*choices))


def evaluate():
    labels = {key(r):r for r in read('namedaypool-decisions','424410ed8fee2ba640a0384250b086fc18d9515545bba0ab54bdebe67861942b')}
    galleries = {d:gallery(d) for d in sorted({r['day'] for r in meta.values()})}
    for r in grid:
        c,j = key(r)
        target = labels[c,j]
        day = target['day']
        assert {meta[i]['day'] for i in offsets[c]}=={day}
        x,origin = union(c)
        assert origin==int(r['origin'])
        p = [int(v)+44100*int(j) for v in r['picks'].split()]
        assert len(p)==13 and min(np.diff(sorted(p)))>441
        names = target['names'].split()
        assignment = target['assignment'].split()
        choices = subsets(names,assignment)
        assert bool(choices)==bool(int(target['joint13']))
        refs = galleries[day]
        valid = [ids for ids in choices if all(88<=p[i]<=len(x)-353 for i in ids)]
        info = dict(component=c,second=j,day=day,names=target['names'],
                    prior=int(bool(choices) and set(names)<=set(refs)),
                    gallery=len(refs),available=len(choices),full=len(valid))
        panel.append(info)
        for ids in valid:
            cuts = [feature(x[p[i]-88:p[i]+353]) for i in ids]
            truth = tuple(assignment[i] for i in ids)
            for method in ['joint','level']:
                costs = solve(cuts,refs,method) if len(refs)>=2 else {}
                best = [a for a,v in costs.items() if v==min(costs.values())]
                guess = best[0] if len(best)==1 else ()
                if not guess:
                    outcome = 'refused'
                elif guess==truth:
                    outcome = 'exact'
                elif all((a==truth[0])==(b==guess[0]) for a,b in zip(truth,guess)):
                    outcome = 'wrong_names'
                else:
                    outcome = 'wrong_split'
                yield dict(**info,method=method,ranks=' '.join(str(i+1) for i in ids),
                           truth=' '.join(truth),guess=' '.join(guess),minima=len(best),outcome=outcome)


def per_second(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r),r['method']].append(r)
    for sub in groups.values():
        n = len(sub)
        assert n==sub[0]['full']
        counts = Counter(r['outcome'] for r in sub)
        out = {k:sub[0][k] for k in list(sub[0])[:9]}
        for k in ['exact','wrong_names','wrong_split','refused']:
            out[k] = counts[k]
        out['wrong'] = counts['wrong_names']+counts['wrong_split']
        for k in ['exact','wrong','refused']:
            out['any_'+k] = int(out[k]>0)
            out['uniform_'+k] = out[k]/n
        yield out


def summarize(seconds):
    for method in ['joint','level']:
        for prior in [1,0]:
            data = [r for r in seconds if r['method']==method and r['prior']==prior]
            subsets = [('all','',data)]
            for attr in ['day','names']:
                for k in sorted({r[attr] for r in data}):
                    subsets.append((attr,k,[r for r in data if r[attr]==k]))
            for scope,v,sub in subsets:
                sizes = Counter(r['component'] for r in sub)
                out = dict(method=method,prior=prior,scope=scope,key=v,seconds=len(sub),
                           components=len(sizes),quartets=sum(r['full'] for r in sub))
                for k in ['exact','wrong','refused']:
                    out['any_'+k] = sum(r['any_'+k] for r in sub)
                    out['uniform_'+k] = np.mean([r['uniform_'+k] for r in sub])
                    for stat in ['any_','uniform_']:
                        out[stat+k+'_component'] = sum(r[stat+k]/sizes[r['component']] for r in sub)/len(sizes)
                yield out


panel = []
rows = list(evaluate())
assert len(panel)==257
seconds = list(per_second(rows))
write('support',panel)
write('decisions',rows)
write('seconds',seconds)
write('summary',list(summarize(seconds)))
