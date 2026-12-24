"""Audit raw PCM independence after bilateral mark masking."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here=Path(__file__).resolve().parent
root,sets,atlas=map(Path,sys.argv[1:])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-markrescue-{key}.csv').open('w') as f:
        out=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


features=read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
rows={int(r['clip']):r for r in features}
single=Counter(int(r['clip']) for r in read(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'))
inventory=read(atlas,'dbe3011b5e224c104ddaaa1324dd84aca2517f3603f622fc2b557a4d13799c29')
anchors=read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
edges=read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
blocked={int(i) for r in edges for i in r.values()}
paths={i:root/f'S07/{i}.wav' for i in range(1,363)}
if sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError('S07')
pcm={}
for i,path in paths.items():
    with wave.open(str(path)) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        pcm[i]=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
clock={}
offset={}
members=defaultdict(set)
windows=defaultdict(list)
marks={}
for r in anchors:
    i,j,k,c,o,w=(int(r[key]) for key in ('clip','mark','local','component','offset','window'))
    assert clock.setdefault(i,c)==c and offset.setdefault(i,o)==o
    members[c].add(i)
    b=pcm[i][k-88:k+353]
    assert len(b)==441 and np.ptp(b.astype(int))>0
    windows[b.tobytes()].append((i,j,w))
    marks[i,j]=k
assert len(windows)==1256 and len(marks)==1275 and len(members)==173
assert all(len({w for _,_,w in g})==1 for g in windows.values())
duplicate={(i,j) for g in windows.values() if len(g)>1 for i,j,w in g}
assert len(duplicate)==38
mask={i:np.zeros(len(x),bool) for i,x in pcm.items()}
for i,j in duplicate:
    t=marks[i,j]+offset[i]
    for v in members[clock[i]]:
        lo,hi=max(0,t-offset[v]-88),min(len(pcm[v]),t-offset[v]+353)
        if hi>lo:
            mask[v][lo:hi]=True
overlap={i:np.zeros(len(pcm[i]),bool) for i in rows}
common=[]
for group in members.values():
    for i,v in combinations(sorted(group),2):
        t=max(offset[i],offset[v])
        stop=min(offset[i]+len(pcm[i]),offset[v]+len(pcm[v]))
        if stop<=t:
            continue
        a,b=[slice(t-offset[j],stop-offset[j]) for j in (i,v)]
        assert np.array_equal(pcm[i][a],pcm[v][b])
        live=~(mask[i][a]|mask[v][b])
        overlap[i][a]|=live
        overlap[v][b]|=live
        common.append(dict(clip=i,other=v,before=stop-t,after=int(live.sum())))
write('overlap',common)

# Index variable 16-sample keys within the contextual cuts. A four-
# sample prefix speeds lookup, but every reported match is byte-exact.
lookup=defaultdict(list)
events={}
for (i,j),k in marks.items():
    x=pcm[i]
    lo,hi=k-1411,k+353
    pulse=not mask[i][k-88:hi].any()
    intact=lo>=0 and hi<=len(x) and not mask[i][lo:hi].any()
    events[i,j]=dict(clip=i,mark=j,duplicate=int((i,j) in duplicate),pulse=int(pulse),
                     intact=int(intact),clock_shared=int(overlap[i][lo:hi].any()) if intact else '',
                     raw_shared='',other='',clean=0)
    if intact:
        for start in range(lo,hi-15,16):
            b=x[start:start+16]
            if np.any(b!=b[0]):
                lookup[b.tobytes()].append((i,j))
target=np.array(sorted({int.from_bytes(b[:8],'little') for b in lookup}),dtype='<u8')
hits=defaultdict(set)
for v,x in pcm.items():
    sig=np.ndarray((len(x)-15,),dtype='<u8',buffer=x,strides=(2,))
    idx=np.searchsorted(target,sig)
    for start in np.flatnonzero(target[np.minimum(idx,len(target)-1)]==sig):
        b=x[start:start+16].tobytes()
        if b in lookup and not mask[v][start:start+16].any():
            for i,j in lookup[b]:
                if i!=v:
                    hits[i,j].add(v)
for key,r in events.items():
    if r['intact']:
        r.update(raw_shared=int(bool(hits[key])),other=' '.join(map(str,sorted(hits[key]))),
                 clean=int(not r['clock_shared'] and not hits[key]))
write('marks',list(events.values()))
dups={i for i,j in duplicate}
solo={i for i in rows if i not in blocked and len(members[clock[i]])==1}
orig={i for i in solo if single[i]==1 and i not in dups}
assert len(orig)==93 and all(rows[i]['label'] not in ('','0') for i in rows)
assert Counter((rows[i]['label'],rows[i]['day'],rows[i]['type']) for i in orig)=={
    (r['label'],r['date'],r['kind']):int(r['n']) for r in inventory if r['stage']=='unique'}
summary=[]
for i in rows:
    sr=[r for r in events.values() if r['clip']==i]
    summary.append(dict(clip=i,date=rows[i]['day'],label=rows[i]['label'],kind=rows[i]['type'],
                        n=len(sr),sets=single[i],singleton=int(i in solo),unshared=int(i not in dups),
                        **{k:sum(r[k] for r in sr) for k in ('pulse','intact','clean')},
                        final=int(i in orig and sum(r['clean'] for r in sr)>=4)))
write('clips',summary)
print('clip detail')
for r in summary:
    if r['clip'] in (227,251):
        print(*r.values())
print('overlap 227/251',[d for d in common if d['clip']==227 and d['other']==251])
print('marks, unmasked, context intact, clean',len(events),*[sum(r[k] for r in events.values()) for k in ('pulse','intact','clean')])
print('stage clips same-day-type-pairs cross-type-pairs transitions')
detail=[]
for key in ('original','pulse','intact','clean','final'):
    sub=[r for r in summary if key=='original' or (r[key] if key=='final' else r[key]>=4)]
    by=Counter((r['label'],r['date'],r['kind']) for r in sub)
    for a,b in combinations(sorted({r['label'] for r in summary}),2):
        cells=sorted((d,t) for n,d,t in by if n==a and by[b,d,t])
        trials=[(d,t,e,u) for (d,t),(e,u) in combinations(cells,2) if e>d and u!=t]
        detail.append(dict(stage=key,a=a,b=b,shared=len(cells),transitions=len(trials),
                           cells='|'.join(d+' '+t for d,t in cells)))
    s=[r for r in detail if r['stage']==key]
    print(key,len(sub),sum(r['shared']>0 for r in s),sum(r['transitions']>0 for r in s),sum(r['transitions'] for r in s))
write('pairs',detail)
extra=[k for k,e in events.items() if e['clock_shared']==0 and e['raw_shared']==1]
print('extra raw matches, all matches outside 231',len(extra),sum(not hits[k].intersection(rows) for k in extra))
for i,v in ((227,251),(251,227)):
    checks=[]
    for key,r in events.items():
        if key[0]!=i or not r['intact']:
            continue
        lo=marks[key]-1411
        hi=marks[key]+353
        start=lo+offset[i]-offset[v]
        checks.append(start>=0 and not mask[v][start:start+hi-lo].any() and
                      np.array_equal(pcm[i][lo:hi],pcm[v][start:start+hi-lo]))
    print('context fully repeated',i,v,sum(checks),len(checks))
