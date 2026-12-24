"""Look for signed constant-gain PCM reuse at integer sample offsets."""
from collections import defaultdict, Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys
import wave
import numpy as np

here=Path(__file__).resolve().parent
root,runs=map(Path,sys.argv[1:])
N=4096
WIDTH=94
MASK=(1<<24)-1


def write(key,rows):
    with (here/f'id-pcmgain-{key}.csv').open('w') as f:
        out=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def codes(x):
    # Bit j records the strict sign at sample 3*j.
    u=(x>0).astype(np.uint32)
    n=len(x)-WIDTH+1
    k=u[:n].copy()
    for j in range(3,WIDTH,3):
        k<<=1
        k|=u[j:j+n]
    return k


def check(x,y):
    # x,y floating-point raw PCM counts. Gain is positive after orienting y.
    if max(abs(x).max(),abs(y).max())>=32735:
        return None
    rms=[]
    for z in (x,y):
        pieces=z.reshape(8,512)
        levels=np.std(pieces,axis=1)
        if levels.min()<8 or any(len(np.unique(p))<16 for p in pieces):
            return None
        rms.append(levels)
    v=x-x.mean()
    for h in range(1,17):
        a,b=v[h:],v[:-h]
        if abs(a@b)>=.98*np.linalg.norm(a)*np.linalg.norm(b):
            return None
    i=int(rms[0].argmin())
    return float(rms[0][i]),float(rms[1][i])


def verify(x,y,u,v):
    # Enumerate feasible windows around the matching key. Intersect
    # lower and upper gain limits on each prefix and suffix of the key.
    left=min(u,v,N-WIDTH)
    right=min(len(x)-u,len(y)-v,N)
    if left+right<N:
        return None
    a=x[u-left:u+right]
    b=y[v-left:v+right]
    m=abs(a)
    z=np.sign(a)*b
    lo=np.maximum(.25,(z-1)/np.maximum(m,1))
    hi=np.minimum(4.,(z+1)/np.maximum(m,1))
    zero=m==0
    hi[zero]=np.where(abs(b[zero])<=1,4.,-1.)
    hi[(m>=32735)|(abs(b)>=32735)]=-1.
    l=np.r_[np.maximum.accumulate(lo[:left][::-1])[::-1],.25]
    h=np.r_[np.minimum.accumulate(hi[:left][::-1])[::-1],4.]
    starts=np.arange(left+WIDTH-N if left+WIDTH>N else 0,left+right-N+1)
    end=starts+N-left-1
    lower=np.maximum(l[starts],np.maximum.accumulate(lo[left:])[end])
    upper=np.minimum(h[starts],np.minimum.accumulate(hi[left:])[end])
    possible=lower<=upper
    if possible.sum()>1:
        for z in (a,b):
            total=np.r_[0,np.cumsum(z)]
            energy=np.r_[0,np.cumsum(z*z)]
            rms=(energy[512:]-energy[:-512])/512-((total[512:]-total[:-512])/512)**2
            for shift in range(0,N,512):
                possible &= rms[starts+shift]>=64
    for j in np.flatnonzero(possible):
        i=starts[j]
        sx,sy=a[i:i+N],b[i:i+N]
        stats=check(sx,sy)
        if stats is not None:
            gain=float((lower[j]+upper[j])/2)
            residual=float(max(abs(gain*sx-sy)))
            assert residual<=1+1e-10
            return dict(start_x=int(u-left+i),start_y=int(v-left+i),gain=gain,
                        residual=residual,quiet_x=stats[0],quiet_y=stats[1])
    return None


def possible_keys(x):
    # A matched key needs to be fully contained in a window passing
    # every 512-frame AC power check. Integer sums are exact in float64.
    total=np.r_[0,np.cumsum(x)]
    energy=np.r_[0,np.cumsum(x*x)]
    var=(energy[512:]-energy[:-512])/512-((total[512:]-total[:-512])/512)**2
    n=len(x)-N+1
    ok=np.ones(n,dtype=bool)
    for shift in range(0,N,512):
        ok &= var[shift:shift+n]>=64
    prefix=np.r_[0,np.cumsum(ok)]
    k=np.arange(len(x)-WIDTH+1)
    return prefix[np.minimum(n,k+1)]!=prefix[np.maximum(0,k+WIDTH-N)]


def search(pcm):
    index=defaultdict(list)
    for i,x in pcm.items():
        keys=codes(x)
        for u in np.flatnonzero(possible_keys(x)[::128])*128:
            index[int(keys[u])].append((i,u))
    table=np.zeros(MASK+1,dtype=bool)
    table[np.array(list(index))&MASK]=True
    for rev in (0,1):
        pairs=set()
        found={}
        attempts=0
        for j,signal in pcm.items():
            for polarity in (1,-1):
                y=polarity*(signal[::-1] if rev else signal)
                k=codes(y)
                for v in np.flatnonzero(table[k&MASK]&possible_keys(y)):
                    for i,u in index.get(int(k[v]),()):
                        if i==j:
                            continue
                        pair=tuple(sorted((i,j)))
                        if pair in found:
                            continue
                        pairs.add(pair)
                        attempts+=1
                        x=pcm[i]
                        # Necessary condition on a sparse subset of the key.
                        a=x[u:u+WIDTH:3]
                        if np.any((abs(y[v:v+WIDTH:3])>4*abs(a)+1)|
                                  (abs(y[v:v+WIDTH:3])<.25*abs(a)-1)):
                            continue
                        match=verify(x,y,u,v)
                        if match:
                            found[pair]=dict(reverse=rev,x=i,y=j,polarity=polarity,**match)
        print('reverse, candidate pairs, attempted keys, verified',rev,len(pairs),attempts,len(found),flush=True)
        yield found


paths={i:root/f'S07/{i}.wav' for i in range(1,363)}
if sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
    raise ValueError(root)
pcm={}
for i,path in paths.items():
    with wave.open(str(path)) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
        pcm[i]=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)
forward,reverse=search(pcm)
write('matches',list(forward.values())+list(reverse.values()))
if sha256(runs.read_bytes()).hexdigest()!='a86041beb48b2aea5b5474625d0c95dfea2feb466c5e809904eb95afedb25178':
    raise ValueError(runs)
with runs.open() as f:
    exact={(int(r['a']),int(r['b'])):int(r['frames']) for r in csv.DictReader(f)}
block={i:i for i in pcm}
for i,j in exact:
    a,b=block[i],block[j]
    block={k:a if v==b else v for k,v in block.items()}
positive={key for key,v in exact.items() if v>=N}
print('known >=4096, verified, missed',len(positive),len(positive&forward.keys()),sorted(positive-forward.keys()))
print('outside all exact edges, outside components',len(forward.keys()-exact.keys()),sum(block[i]!=block[j] for i,j in forward))
with (here/'id-pooledlag-features.csv').open() as f:
    dates={int(r['clip']):r['day'] for r in csv.DictReader(f)}
print('verified by day',Counter('unknown' if i not in dates or j not in dates else 'same' if dates[i]==dates[j] else 'different' for i,j in forward))

# Evaluate planted offset recovery only. Every possible indexed anchor
# lying within the 4096-frame plant is checked in both orientations.
rng=np.random.default_rng(1284096)
plants=[]
for i,x in pcm.items():
    u=(i*67)%128+128
    v=(i*29+17)%128+128
    z=x[(len(x)-N)//2:(len(x)-N)//2+N]
    for g in (.5,-.5,1.5,-1.5):
        b=np.clip(np.rint(g*z),-32768,32767)
        def pad(a,n):
            return np.r_[rng.integers(-3000,3000,n),a,rng.integers(-3000,3000,128)]
        a1,b1=pad(z,u),pad(b,v)
        ok=check(z,b) is not None
        hit=False
        indexed=False
        for a,w,start,end in ((a1,b1,u,v),(b1,a1,v,u)):
            w=w*np.sign(g)
            left,right=codes(a),codes(w)
            keys=np.arange((-start)%128,N-WIDTH+1,128)
            for h in keys[left[start+keys]==right[end+keys]]:
                indexed=True
                found=verify(a,w,start+h,end+h)
                if found:
                    assert found['start_y']-found['start_x']==end-start
                    hit=True
                    break
            if hit:
                break
        plants.append(dict(clip=i,gain=g,eligible=int(ok),indexed=int(indexed),detected=int(hit)))
write('plants',plants)
for g in (.5,-.5,1.5,-1.5):
    rows=[r for r in plants if r['gain']==g]
    print('gain, n, eligible, indexed, recovered, eligible recovered',g,len(rows),
          *[sum(r[k] for r in rows) for k in ('eligible','indexed','detected')],
          sum(r['eligible']*r['detected'] for r in rows))
