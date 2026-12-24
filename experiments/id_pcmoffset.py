"""Audit synchronized detections across all tied timing solutions."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from hashlib import sha256
import csv
import wave
import sys
import numpy as np

here=Path(__file__).resolve().parent
inputs,clock,sets=map(Path,sys.argv[1:])


def read(path,digest=None):
    if digest and sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-pcmoffset-{key}.csv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


labels={int(r['clip']):(r['label'],r['day']) for r in read(here/'id-pooledlag-features.csv')}
blocks=defaultdict(set)
offset={}
marks=defaultdict(list)
variants=defaultdict(list)
for r in read(clock,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    i=int(r['clip'])
    blocks[int(r['component'])].add(i)
    assert offset.setdefault(i,int(r['offset']))==int(r['offset'])
    marks[i].append(int(r['local']))
for r in read(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    i=int(r['clip'])
    samples=list(map(int,r['samples'].split('|')))
    assert (samples==marks[i])==bool(int(r['chosen']))
    variants[i].append(samples)
assert marks.keys()==variants.keys()==labels.keys() and len(labels)==231
pcm={}
for i in labels:
    variants[i].sort(key=lambda s:s!=marks[i])
    assert variants[i][0]==marks[i]
    with wave.open(str(inputs/'S07'/f'{i}.wav')) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        pcm[i]=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(int)

def maximum(i,t):
    v=t-offset[i]
    cut=pcm[i][v-44:v+45]
    assert len(cut)==89
    return t-44+int(abs(cut).argmax())


options={}
near=[]
for block,group in blocks.items():
    for i,j in combinations(sorted(group),2):
        a,b=offset[i],offset[j]
        lo,hi=max(a,b),min(a+len(pcm[i]),b+len(pcm[j]))
        if lo<hi:
            assert np.array_equal(pcm[i][lo-a:hi-a],pcm[j][lo-b:hi-b])
        if labels[i][0]==labels[j][0]:
            continue
        assert labels[i][1]==labels[j][1]
        cases={}
        for u,v in product(range(len(variants[i])),range(len(variants[j]))):
            cases[u,v]=set()
            for l,r in product(variants[i][u],variants[j][v]):
                x,y=a+l,b+r
                d=abs(x-y)
                if d>=1764:
                    continue
                assert l>=1411 and r>=1411 and l+353<=len(pcm[i]) and r+353<=len(pcm[j])
                cases[u,v].add((x,y))
        options[i,j]=cases
        for x,y in sorted(set.union(*cases.values())):
            near.append(dict(block=block,day=labels[i][1],i=i,j=j,name_i=labels[i][0],name_j=labels[j][0],
                             t_i=x,t_j=y,d=abs(x-y),max_i=maximum(i,x),max_j=maximum(j,y),
                             pulse=max(0,441-abs(x-y)),context=1764-abs(x-y),
                             chosen=int((x,y) in cases[0,0]),
                             possible=sum((x,y) in z for z in cases.values()),total=len(cases)))
write('near',near)
print('components, different-label pairs, with alternatives',len(blocks),len(options),sum(len(c)>1 for c in options.values()))
print('chosen offsets',Counter(r['d'] for r in near if r['chosen']))
print('additional offsets',Counter(r['d'] for r in near if not r['chosen']))
for scope in ('chosen','union'):
    rows=[r for r in near if scope=='union' or r['chosen']]
    print(scope,'days within 441',Counter(r['day'] for r in rows if r['d']<=441))
    print(scope,'names within 441',Counter(tuple(sorted((r['name_i'],r['name_j']))) for r in rows if r['d']<=441))
summary=[]
pairs=[]
for cutoff in [0,1,5,22,44,88,176,440,441,1763,'same_max']:
    values={}
    counts=Counter()
    for (i,j),cases in options.items():
        scores={}
        for key,z in cases.items():
            scores[key]=sum((maximum(i,x)==maximum(j,y) if cutoff=='same_max' else abs(x-y)<=cutoff) for x,y in z)
        counts['possible']+=max(scores.values())>0
        counts['always']+=min(scores.values())>0
        counts['chosen']+=scores[0,0]>0
        values[i,j]=scores
        pairs.append(dict(limit=cutoff,i=i,j=j,chosen=scores[0,0],low=min(scores.values()),high=max(scores.values())))
    low=high=0
    for group in blocks.values():
        edges=[e for e in combinations(sorted(group),2) if e in values]
        if not edges:
            continue
        totals=[]
        for selection in product(*(range(len(variants[i])) for i in sorted(group))):
            choice=dict(zip(sorted(group),selection))
            totals.append(sum(values[i,j][choice[i],choice[j]] for i,j in edges))
        low+=min(totals)
        high+=max(totals)
    union=sum((r['max_i']==r['max_j'] if cutoff=='same_max' else r['d']<=cutoff) for r in near)
    summary.append(dict(limit=cutoff,always_pairs=counts['always'],chosen_pairs=counts['chosen'],possible_pairs=counts['possible'],
                        low=low,chosen=sum(v[0,0] for v in values.values()),high=high,union=union))
    print(*summary[-1].values())
assert summary[0]['chosen']==19 and summary[7]['chosen']==22
write('summary',summary)
write('pairs',pairs)
