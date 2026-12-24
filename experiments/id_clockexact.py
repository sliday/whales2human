"""Count admissible integer onset pairs on constant-order regions."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name,rows):
    with (here/f'id-clockexact-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def allowed(lo,hi,forbidden,radius):
    for center in sorted(forbidden):
        a,b = center-radius,center+radius
        if a>hi:
            break
        if a>lo:
            yield lo,a-1
        lo = max(lo,b+1)
    if lo<=hi:
        yield lo,hi


def cdf(x,y,d):
    # Reflect y so the inequality becomes u+v <= z with u,v >= 0.
    z = d-x[0]+y[1]
    a,b = x[1]-x[0]+1,y[1]-y[0]+1
    def tri(t):
        return (t+1)*(t+2)//2 if t>=0 else 0
    return tri(z)-tri(z-a)-tri(z-b)+tri(z-a-b)


def state(times,blockers,x,y):
    seq = ''.join(v for _,v in sorted([(t+x,'A') for t in times[0]]+
                  [(t+y,'B') for t in times[1]]+[(t,'X') for t in blockers]))
    return int('ABAB' in seq or 'BABA' in seq),int('ABBA' in seq or 'BAAB' in seq)


def count(bounds,times,blockers,radius=441):
    x,y = bounds
    axes = [list(allowed(*axis,[p-t for p in blockers for t in seq],radius))
            for axis,seq in zip(bounds,times)]
    bands = list(allowed(x[0]-y[1],x[1]-y[0],[b-a for a in times[0] for b in times[1]],radius))
    mass = Counter()
    support = np.zeros(x[1]-x[0]+y[1]-y[0]+1,bool)
    for i,j in product(*axes):
        for lo,hi in bands:
            a,b = max(lo,i[0]-j[1]),min(hi,i[1]-j[0])
            if a>b:
                continue
            n = cdf(i,j,b)-cdf(i,j,a-1)
            assert n>0
            support[a-x[0]+y[1]:b-x[0]+y[1]+1] = True
            u = max(i[0],a+j[0])
            v = min(i[1],b+j[1])
            s = state(times,blockers,u,u-a)
            assert s==state(times,blockers,v,v-b)
            mass[s] += n
    return mass,int(support.sum())


def recount(bounds,times,blockers,radius=441):
    # Independent allowed-shift masks, summed over x using prefix counts of y.
    xx,yy = [np.arange(a,b+1) for a,b in bounds]
    axis = []
    for z,seq in zip((xx,yy),times):
        good = np.ones(len(z),bool)
        for t,p in product(seq,blockers):
            good &= abs(t+z-p)>radius
        axis.append(good)
    xx = xx[axis[0]]
    acc = np.r_[0,np.cumsum(axis[1])]
    dmin,dmax = bounds[0][0]-yy[-1],bounds[0][1]-yy[0]
    d = np.arange(dmin,dmax+1)
    valid = np.ones(len(d),bool)
    for p,q in product(*times):
        valid &= abs(p+d-q)>radius
    ranges = np.flatnonzero(np.diff(np.r_[False,valid,False])).reshape(-1,2)
    result = 0
    for a,b in ranges:
        u = np.clip(xx-(b+dmin)+1-yy[0],0,len(yy))
        v = np.clip(xx-(a+dmin)+1-yy[0],0,len(yy))
        result += int((acc[v]-acc[u]).sum())
    return result


def inputs(root,anchor,folder,prior):
    peaks = {r['component']:r for r in read(folder/'id-nameoverlap-peaks.csv',
             '479b80fc8bba3e6f75ccd25ecaa9e967e491e21bcd3c2a7fb234cd68dd182afa')}
    rows = read(prior/'id-nameclock-support.csv','c161d42286ebf483df3980ae95e0a802de50a0ff41a09a17994163bf9a21f1d2')
    raw = defaultdict(list)
    anchors = read(anchor,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    freq = Counter(r['window'] for r in anchors)
    for r in anchors:
        raw[r['component']].append(r)
    digest = sha256()
    for i in range(1,363):
        digest.update(sha256((root/'S07'/f'{i}.wav').read_bytes()).digest())
    if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 release mismatch')
    for row in rows:
        c,v = row['component'],row['view']
        rec = peaks[c]
        origin = int(rec['origin'])
        n = int(rec['samples'])
        pos = sorted(map(int,rec['picks'].split()))
        clips = sorted({r['clip'] for r in raw[c]})
        assert len(clips)==2 and row['keep']=='1'
        offsets = {r['clip']:int(r['offset'])-origin for r in raw[c]}
        marks = [(int(r['local'])+offsets[r['clip']],r['clip'],r['window']) for r in raw[c]]
        clean = [[t for t,i,w in marks if i==clip and freq[w]==1 and
                  sum(abs(t-u)<=441 for u,_,_ in marks)==1] for clip in clips]
        times = clean if v=='clean' else [[p for p in pos if any(abs(p-t)<=88 for t in seq)] for seq in clean]
        blockers = sorted(set(pos)-set(times[0])-set(times[1])) if v=='blocked' else []
        assert [len(times[0]),len(times[1]),len(blockers)]==[int(row[k]) for k in ('marks0','marks1','blockers')]
        for mode in ('merged','native'):
            bounds = []
            for j,i in enumerate(clips):
                with wave.open(str(root/'S07'/f'{i}.wav')) as wav:
                    assert wav.getframerate()==44100 and wav.getnchannels()==1
                    length = wav.getnframes()
                a,b = (0,n) if mode=='merged' else (offsets[i],offsets[i]+length)
                required = times[j]+[t for t,k,w in marks if k==i]
                lo,hi = a-min(required),b-1-max(required)
                if mode=='merged':
                    assert hi-lo+1==int(row[f'space{j}'])
                assert lo<=0<=hi
                bounds.append((lo,hi))
            yield dict(component=c,day=row['day'],names=row['names'],view=v,mode=mode),bounds,times,blockers


def evaluate():
    for info,bounds,times,blockers in inputs(*map(Path,sys.argv[1:])):
        obs = state(times,blockers,0,0)
        mass,moves = count(bounds,times,blockers)
        total = sum(mass.values())
        assert mass[obs]>0 and total==recount(bounds,times,blockers)
        a,b = [hi-lo+1 for lo,hi in bounds]
        yield dict(**info,space0=a,space1=b,placements=total,relative=moves,acceptance=total/(a*b),
                   alt=obs[0],nested=obs[1],states=len(mass),contrasts=len({i-j for i,j in mass}),
                   neither=mass[0,0],alt_only=mass[1,0],nested_only=mass[0,1],both=mass[1,1])


def combine(rows):
    dist = Counter({0:1})
    alt,nested = Fraction(),Fraction()
    for r in rows:
        a,b,z = r['alt_only'],r['nested_only'],r['both']+r['neither']
        alt += Fraction(a+r['both'],a+b+z)
        nested += Fraction(b+r['both'],a+b+z)
        nxt = Counter()
        for d,w in dist.items():
            nxt[d+1] += w*a
            nxt[d-1] += w*b
            nxt[d] += w*z
        dist = nxt
    diff = sum(r['alt']-r['nested'] for r in rows)
    tail = Fraction(sum(n for k,n in dist.items() if k>=diff),sum(dist.values()))
    return dict(n=len(rows),fixed=sum(r['contrasts']==1 for r in rows),alt=sum(r['alt'] for r in rows),
                nested=sum(r['nested'] for r in rows),diff=diff,mean_alt=float(alt),mean_nested=float(nested),
                mean_diff=float(alt-nested),tail=float(tail),exact=tail)


def summary(rows):
    old = read(Path(sys.argv[4])/'id-nameclock-summary.csv','e9c08ee79fce60996c966b4ab12b76418c4e5e8f7d3f915451d059622390c863')
    targets = {r['component'] for r in rows if r['view']=='matched'}
    for mode in ('merged','native'):
        for s in old:
            v,scope,k = s['view'],s['scope'],s['value']
            pool = [r for r in rows if r['mode']==mode and (r['view']==v or
                    (v=='clean_subset' and r['view']=='clean' and r['component'] in targets))]
            if scope=='omit':
                pool = [r for r in pool if r['day']!=k]
            elif scope!='total':
                pool = [r for r in pool if r[scope]==k]
            result = combine(pool)
            assert all(result[w]==int(s[j]) for w,j in [('n','n'),('alt','alternating'),('nested','nested')])
            yield dict(mode=mode,view=v,scope=scope,value=k,**result,merged_simulation=s['at_least'])


if __name__=='__main__':
    data = list(evaluate())
    write('placements',data)
    write('summary',list(summary(data)))
