"""Enumerate maximal nonconstant sample runs for the PCM bridge audit."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def write(key,rows):
    with (here/f'id-pcmleak-{key}.csv').open('w') as f:
        out=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def reference(pcm):
    # Every variable run >=639 contains a full 128-grid seed or a
    # constant 128-grid seed and a change to the left or right.
    keys=defaultdict(list)
    for i,x in pcm.items():
        cuts=np.r_[0,np.flatnonzero(x[:-1]!=x[1:])+1,len(x)]
        seeds=set(range(0,len(x)-127,512))
        for j in np.flatnonzero(np.diff(cuts)>=128):
            a,b=cuts[j:j+2]
            if a:
                seeds.add(a-1)
            if b<len(x):
                seeds.add(b-127)
        for k in sorted(seeds):
            s=x[k:k+128]
            if np.any(s!=s[0]):
                keys[s.tobytes()].append((i,k))
    sums=sorted({int(np.square(np.frombuffer(b,dtype='<i2').astype(np.int64)).sum()) for b in keys})
    if not sums:
        return []
    target=np.array(sums+[-1])
    offsets=set()
    for j,x in pcm.items():
        e=np.r_[0,np.cumsum(x.astype(np.int64)**2)]
        sig=e[128:]-e[:-128]
        for k in np.flatnonzero(target[np.searchsorted(target[:-1],sig)]==sig):
            for i,h in keys.get(x[k:k+128].tobytes(),()):
                if i<j:
                    offsets.add((i,j,int(k-h)))
    out=[]
    for i,j,dt in sorted(offsets):
        x,y=pcm[i],pcm[j]
        a,b=max(0,-dt),max(0,dt)
        n=min(len(x)-a,len(y)-b)
        eq=x[a:a+n]==y[b:b+n]
        starts=np.flatnonzero(eq&np.r_[True,~eq[:-1]])
        stops=np.flatnonzero(eq&np.r_[~eq[1:],True])+1
        for left,right in zip(starts[stops-starts>=1102],stops[stops-starts>=1102]):
            z=x[a+left:a+right]
            if not np.any(z!=z[0]):
                continue
            # A 64-sample anchor is variable if it contains a change.
            changes=np.r_[0,np.cumsum(z[:-1]!=z[1:])]
            usable=np.flatnonzero(changes[63:]!=changes[:-63])
            phases=np.unique(usable%2048)
            out.append(dict(a=i,b=j,start_a=int(a+left),start_b=int(b+left),
                            frames=len(z),missing_phases=2048-len(phases)))
    return out


paths={i:root/f'S07/{i}.wav' for i in range(1,363)}
if sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError(root)
pcm={}
for i,path in paths.items():
    with wave.open(str(path)) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        pcm[i]=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
runs=reference(pcm)
write('runs',runs)
