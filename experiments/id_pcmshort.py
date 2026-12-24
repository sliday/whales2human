"""Enumerate variable sub-1102 exact runs without catalogue metadata."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here=Path(__file__).resolve().parent
root,old=map(Path,sys.argv[1:])
paths={i:root/f'S07/{i}.wav' for i in range(1,363)}
if sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError(root)
if sha256(old.read_bytes()).hexdigest()!='a86041beb48b2aea5b5474625d0c95dfea2feb466c5e809904eb95afedb25178':
    raise ValueError(old)
pcm={}
for i,path in paths.items():
    with wave.open(str(path)) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        pcm[i]=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')


def seeds(x):
    ix=np.r_[0,np.flatnonzero(x[:-1]!=x[1:])+1,len(x)]
    positions=set(range(0,len(x)-31,32))
    for j in np.flatnonzero(np.diff(ix)>=32):
        lo,hi=ix[j:j+2]
        if lo:
            positions.add(lo-1)
        if hi<len(x):
            positions.add(hi-31)
    z=np.array(sorted(positions))
    return z[(np.r_[0,np.cumsum(x[1:]!=x[:-1])][z+31]-np.r_[0,np.cumsum(x[1:]!=x[:-1])][z])>0]


def codes(x):
    # A key collision is harmless. Verify all 32 samples directly.
    u=x.astype(np.uint32)
    k=u[:-31].copy()
    for offset in (3,7,11,15,19,23,27,31):
        k*=65599
        k+=u[offset:offset+len(k)]
    return k&0xffffff


def find(pcm):
    keys=defaultdict(list)
    index=np.zeros(1<<24,dtype=bool)
    shifts=set()
    for j,w in pcm.items():
        for rev in (0,1):
            x=w[::-1].copy() if rev else w
            k=codes(x)
            for p in np.flatnonzero(index[k]):
                token=x[p:p+32].tobytes()
                for i,h in keys.get(token,()):
                    shifts.add((rev,i,j,int(p-h)))
        z=seeds(w)
        index[codes(w)[z]]=True
        for p in z:
            keys[w[p:p+32].tobytes()].append((j,int(p)))
    return sorted(shifts)


def quality(x):
    v=x.astype(float)
    z=v-v.mean()
    def corr(h):
        a,b=z[:-h],z[h:]
        norm=np.linalg.norm(a)*np.linalg.norm(b)
        return abs(a@b)/norm if norm else 1.
    periodic=max(corr(h) for h in range(1,17))
    features=[len(set(x)),np.mean(np.diff(v)!=0),np.mean(v==0),max(abs(v)),periodic]
    ok=(len(v)>=128 and features[0]>=16 and features[1]>=.5 and features[2]<=.05
        and features[3]<32735 and features[4]<.98)
    return dict(variable_values=features[0],change_rate=features[1],zero_rate=features[2],
                peak=features[3],periodicity=periodic,quality=int(ok))


def third(x,i,j):
    k=(len(x)-64)//2
    token=x[k:k+64].tobytes()
    for v,z in pcm.items():
        if v in (i,j):
            continue
        for buf in (z.tobytes(),z[::-1].tobytes()):
            p=buf.find(token)
            while p>=0:
                if p%2==0:
                    return v
                p=buf.find(token,p+1)
    return 0


runs=[]
for rev,i,j,delta in find(pcm):
    a,b=max(0,-delta),max(0,delta)
    x,y=pcm[i],pcm[j][::-1] if rev else pcm[j]
    n=min(len(x)-a,len(y)-b)
    eq=x[a:a+n]==y[b:b+n]
    starts=np.flatnonzero(eq&np.r_[True,~eq[:-1]])
    stops=np.flatnonzero(eq&np.r_[~eq[1:],True])+1
    for s,t in zip(starts[stops-starts>=64],stops[stops-starts>=64]):
        z=x[a+s:a+t]
        if not np.any(z!=z[0]):
            continue
        runs.append(dict(reverse=rev,a=i,b=j,start_a=a+s,start_b=b+s,frames=t-s,
                         whole=int(t-s==n),common_prefix=int(s==a==b==0),offset=delta))
offsets=defaultdict(set)
for r in runs:
    offsets[r['reverse'],r['a'],r['b']].add(r['offset'])
short=[]
for r in runs:
    if r['frames']>=1102:
        continue
    i,j=r['a'],r['b']
    x=pcm[i][r['start_a']:r['start_a']+r['frames']]
    data=quality(x)
    repeated=third(x,i,j) if data['quality'] else ''
    unique=len(offsets[r['reverse'],i,j])==1
    short.append(dict(**r,**data,third=repeated,unique=int(unique),
                      plausible=int(data['quality'] and not repeated and unique and r['whole'])))
with old.open() as f:
    control={tuple(int(r[k]) for k in ('a','b','start_a','start_b','frames')) for r in csv.DictReader(f)}
assert control=={tuple(r[k] for k in ('a','b','start_a','start_b','frames')) for r in runs if not r['reverse'] and r['frames']>=1102}
print('positive controls',len(control))
for rev in (0,1):
    sub=[r for r in short if r['reverse']==rev]
    print('reverse, short, >=128, >=441, quality, whole, unique, plausible, >=1102',
          rev,len(sub),sum(r['frames']>=128 for r in sub),sum(r['frames']>=441 for r in sub),
          *[sum(r[k] for r in sub) for k in ('quality','whole','unique','plausible')],
          sum(r['frames']>=1102 and r['reverse']==rev for r in runs))
for key,rows,fields in [('all',runs,list(runs[0])),('short',short,list(runs[0])+list(quality(pcm[1][:128]))+['third','unique','plausible'])]:
    with (here/f'id-pcmshort-{key}.csv').open('w') as f:
        writer=csv.DictWriter(f, fieldnames=fields,lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

# Post hoc short-copy controls. Retain the same finder in all runs.
rng=np.random.default_rng(6604)
count=0
for n in (64,128,441,1101):
    for kind in ('dense','single_start','single_end','flat'):
        z=np.zeros(n,dtype='<i2')
        if kind=='dense':
            z=rng.integers(-30000,30000,n,dtype='<i2')
        elif kind!='flat':
            z[0 if kind=='single_start' else -1]=25000
        for pad in range(32):
            a=np.r_[np.full(pad,11,dtype='<i2'),z,np.full(31,19,dtype='<i2')]
            b=np.r_[np.full(17,12,dtype='<i2'),z,np.full(15,20,dtype='<i2')]
            detected=(0,1,2,17-pad) in find({1:a,2:b})
            assert detected==(kind!='flat')
            count+=1
print('short synthetic finder tests',count)
