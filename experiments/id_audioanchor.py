"""Check all optimal S07 mark sets and direct PCM overlap for 5703."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-audioanchor-{key}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


from math import dist, prod
from statistics import median
from itertools import product, combinations
import numpy as np

audit = here/'s07-join-audit'
assert sha256((audit/'common.py').read_bytes()).hexdigest()=='016eb68df012dbc0cf32c306db93cefe301ee446019d4c6d47e1b59a10e4c7b6'
sys.path.insert(0,str(audit))
from common import load_dc,load_map,read_pcm,clip_detections,pattern,match_counts

votes = read(here/'id-audiosingle-votes.csv',
             '21c1309c08ae351d0e4b492fb418950214da57aec519e099124940628d07e42c')
queries = [int(r['clip']) for r in votes if r['roster']=='four' and r['status']=='known'
           and r['label']=='5703' and r['hit']=='1' and r['refs']=='all' and r['drop']=='0'
           and r['field']=='shape' and r['k']=='0' and float(r['keep'])==1]
rows = {int(r['clip']):r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
prior = defaultdict(list)
for r in read(root/'id-markambiguity-sets.csv',
              'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    prior[int(r['clip'])].append(tuple(map(int,r['samples'].split('|'))))
marks,offset,clock = defaultdict(list),{},{}
for r in read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    i = int(r['clip'])
    marks[i].append(int(r['local']))
    offset[i],clock[i] = int(r['offset']),int(r['component'])
blocks = {i:i for i in rows}
for edge in read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b = (blocks[int(edge[k])] for k in ('a','b'))
    blocks = {k:min(a,b) if v in (a,b) else v for k,v in blocks.items()}
paths = {i:root/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
assert sha256((root/'S01/DominicaCodas.csv').read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
catalogue,locator = load_dc(root/'S01/DominicaCodas.csv'),load_map()
ici = {i:catalogue[locator[i]]['ici'] for i in rows}
refs = [i for i in rows if rows[i]['day']=='2005-01-23' and len(ici[i])==4]
targets = [i for i in refs if rows[i]['label']=='5703']+queries
assert len(refs)==52 and len(targets)==11 and len(queries)==10


def optima(t,p):
    offsets = np.arange(.495,.505125,.00025)
    scores = [(int(h),s,o) for s in (.99,1.,1.01)
              for h,o in zip(match_counts(t,p*s,offsets,.002),offsets)]
    best = max(scores)
    for h,s,o in sorted(scores,reverse=True):
        if h<best[0]:
            break
        q = s*p+o
        nearest = np.array([t[np.argmin(abs(t-x))] for x in q])
        m = tuple(int(round(u*44100)) for u,v in zip(nearest,q) if abs(u-v)<=.002)
        assert len(set(m))==h
        yield m


audio,sets,windows = {},{},defaultdict(set)
info = []
for i in rows:
    path = str(paths[i])
    audio[i] = read_pcm(path)[0][:,0]
    maps = list(optima(np.sort(clip_detections(path)[2][0]),pattern(ici[i])))
    sets[i] = list(dict.fromkeys(maps))
    assert sets[i]==prior[i] and sets[i][0]==tuple(marks[i])
    for s in sets[i]:
        for m in s:
            cut = audio[i][m-88:m+353]
            assert len(cut)==441 and np.ptp(cut.astype(float))>0
            windows[cut.tobytes()].add(i)
    if i in refs+queries:
        assert all(len(s)==5 for s in sets[i])
        info.append(dict(clip=i,day=rows[i]['day'],label=rows[i]['label'],kind=rows[i]['type'],
                         target=int(i in targets),block=blocks[i],clock=clock[i],offset=offset[i],
                         grid=len(maps),sets=len(sets[i]),samples='|'.join(' '.join(map(str,s)) for s in sets[i])))
write('sets',info)


def overlap(a,b,c,d):
    return max(0,min(b,d)-max(a,c))


events = []
for i in targets:
    for s in sets[i]:
        for t in s:
            assert windows[audio[i][t-88:t+353].tobytes()]=={i}
related = [i for i in rows if any(clock[i]==clock[j] or blocks[i]==blocks[j] for j in targets)]
for i,j in combinations(related,2):
    if blocks[i]!=blocks[j] and clock[i]!=clock[j]:
        continue
    assert clock[i]==clock[j]
    a,b = offset[i],offset[j]
    end_i,end_j = a+len(audio[i]),b+len(audio[j])
    lo,hi = max(a,b),min(end_i,end_j)
    if hi>lo:
        assert np.array_equal(audio[i][lo-a:hi-a],audio[j][lo-b:hi-b])
    for (m,x),(n,y) in product(enumerate(sets[i]),enumerate(sets[j])):
        X,Y = [a+t for t in x],[b+t for t in y]
        gap = min(abs(u-v) for u,v in product(X,Y))
        events.append(dict(i=i,j=j,id_i=rows[i]['label'],id_j=rows[j]['label'],set_i=m,set_j=n,
                           pcm=max(0,hi-lo),i_cuts_in_j=sum(overlap(u-88,u+353,b,end_j) for u in X),
                           j_cuts_in_i=sum(overlap(v-88,v+353,a,end_i) for v in Y),
                           spans=overlap(X[0]-88,X[-1]+353,Y[0]-88,Y[-1]+353),
                           nearest=gap,max_shared_cut=max(0,441-gap)))
write('overlap',events)


def fractions(v):
    return tuple(x/sum(v) for x in v)


def lead(q,profiles,mode):
    groups = defaultdict(list)
    for i in refs:
        d = [dist(q,x) for x in profiles[i]]
        name = rows[i]['label']
        value = d[0] if mode=='chosen' else (max(d) if (name=='5703')==(mode=='low') else min(d))
        groups[name].append(value)
    own = median(groups.pop('5703'))
    rival,best = min((median(v),k) for k,v in groups.items())
    return rival-own,best,own


s01 = {i:[fractions(ici[i])] for i in refs+queries}
s07 = {i:[fractions(np.diff(s)) for s in sets[i]] for i in refs+queries}
results = []
for i in queries:
    old = lead(s01[i][0],s01,'chosen')[0]
    assert old>1e-12
    chosen,name,own = lead(s07[i][0],s07,'chosen')
    low = min(lead(q,s07,'low')[0] for q in s07[i])
    high = max(lead(q,s07,'high')[0] for q in s07[i])
    assert low<=chosen<=high
    results.append(dict(clip=i,day=rows[i]['day'],s01=old,s07=chosen,own=own,rival=name,
                        minimum=low,maximum=high,robust=int(low>1e-12),
                        joint_sets=prod(len(sets[j]) for j in refs+[i])))
write('leads',results)
print(Counter((rows[i]['label'],len(sets[i])) for i in refs))
