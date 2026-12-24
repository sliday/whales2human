"""Remove the candidate-pair hint while keeping the nameref query groups."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
root,table,baseline = map(Path,sys.argv[1:])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-nameblind-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


meta = {int(r['clip']):r for r in read(here/'id-pooledlag-features.csv',
    '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
refs = read(table,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
queries = read(baseline,'963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')
freq = Counter(r['window'] for r in refs)
affected = {int(r['clip']) for r in refs if freq[r['window']]>1}
component,offset = {},{}
groups,by_clip = defaultdict(list),defaultdict(list)
for r in refs:
    i,c,a,d = map(int,(r['clip'],r['component'],r['local'],r['offset']))
    assert component.setdefault(i,c)==c and offset.setdefault(i,d)==d
    groups[c].append((a+d,i,r['window']))
    by_clip[i].append(a)

curves = {}
digest = sha256()
for i in range(1,363):
    path = root/'S07'/f'{i}.wav'
    digest.update(sha256(path.read_bytes()).digest())
    if i in meta:
        with wave.open(str(path)) as f:
            audio = np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
        for t in by_clip[i]:
            x = audio[t-88:t+353].copy()
            x -= x.mean()
            assert len(x)==441 and x@x>0
            curves[i,t] = np.array([abs(x[:-j]@x[j:])/(x@x) for j in range(89,221)])
if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07 release mismatch')


def peak(i,ts):
    return int(np.mean([curves[i,t] for t in ts],axis=0).argmax())+89


lags = {i:peak(i,ts) for i,ts in by_clip.items() if i not in affected}


lags = {i:peak(i,ts) for i,ts in by_clip.items() if i not in affected}


def gallery(day,removed):
    blocked = {component[i] for i,r in meta.items() if r['day']<day and r['label'] in removed}
    cells = defaultdict(lambda:defaultdict(list))
    dates = defaultdict(set)
    for i,lag in lags.items():
        r = meta[i]
        if r['day']<day and component[i] not in blocked:
            cells[r['label']][component[i]].append(lag)
            dates[r['label']].add(r['day'])
    medians = {n:np.median([np.median(v) for v in group.values()]) for n,group in cells.items()}
    assert set(medians).isdisjoint(removed)
    return medians,len(blocked),' '.join(f'{n}/{len(cells[n])}/{len(dates[n])}' for n in sorted(cells))


def rank(values,ref):
    offers = sorted((abs(values[0]-ref[a])+abs(values[1]-ref[b]),a,b)
                    for a,b in permutations(sorted(ref),2))
    if not offers:
        return [],''
    return [(a,b) for loss,a,b in offers if loss==offers[0][0]],offers[0][0]


def replay():
    for q in queries:
        clips = [int(q[f'clip{i}']) for i in range(2)]
        truth = tuple(meta[i]['label'] for i in clips)
        assert sorted(truth)==q['names'].split() and truth[0]==q['first']
        values = [peak(i,list(map(int,q[f'anchors{j}'].split()))) for j,i in enumerate(clips)]
        assert all(values[i]==int(q[f'query{i}']) for i in range(2))
        ref = gallery(q['day'],set())[0]
        for swap in [0,1]:
            cost = sum(abs(values[i]-ref[truth[i^swap]]) for i in range(2))
            assert cost==float(q[f'cost{swap}'])
        for mode,removed in [('intact',()),('first',truth[:1]),('second',truth[1:]),('both',truth)]:
            ref,blocked,support = gallery(q['day'],removed)
            best,cost = rank(values,ref)
            issued = len(best)==1
            guess = best[0] if issued else ()
            correct = sum(a==b for a,b in zip(guess,truth))
            row = {k:q[k] for k in ['component','second','day','names','first','query0','query1']}
            yield dict(**row,mode=mode,removed=' '.join(removed),blocked=blocked,
                       candidates=len(ref),support=support,
                       medians=' '.join(f'{n}/{ref[n]}' for n in sorted(ref)),
                       cost=cost,best=' '.join(f'{a}/{b}' for a,b in best),
                       guess=' '.join(guess),original=int(float(q['lag'])==1),
                       issued=int(issued),exact=int(correct==2),false=int(issued and correct!=2),
                       partial=int(correct==1),swapped=int(guess==truth[::-1]),
                       refused=int(not issued),tied=int(len(best)>1),short=int(not best))


def summarize(rows):
    for mode in ['intact','first','second','single','both']:
        data = [r for r in rows if r['mode']==mode or
                (mode=='single' and r['mode'] in ['first','second'])]
        subsets = [('all','',data)]
        for attr in ['day','names','original']:
            for key in sorted({r[attr] for r in data}):
                subsets.append((attr,key,[r for r in data if r[attr]==key]))
                if attr=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[attr]!=key]))
        for scope,key,sub in subsets:
            sizes = Counter(r['component'] for r in sub)
            out = dict(mode=mode,scope=scope,key=key,n=len(sub),components=len(sizes),
                       min_names=min(r['candidates'] for r in sub),max_names=max(r['candidates'] for r in sub))
            for k in ['issued','exact','false','partial','swapped','refused','tied','short']:
                out[k] = sum(r[k] for r in sub)
                out[k+'_rate'] = sum(r[k]/sizes[r['component']] for r in sub)/len(sizes)
            yield out


rows = list(replay())
assert len(rows)==80
write('decisions',rows)
write('summary',list(summarize(rows)))
