"""One-channel fixed timing links and within-block partner ranking."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from id_crossmono_repeat import votes, L

REPS = 9999
SHIFTS = (0,-500,500)


def inputs(root, name, offset):
    with np.load(root/'quality1622'/(Path(name).stem+'.npz')) as z:
        t = z['times']
        v = z['x'][:,[0,*range(5,17)]]
    groups = np.split(np.arange(len(t)),np.flatnonzero(np.diff(np.floor(t)))+1)
    ids = np.sort(np.concatenate([g[np.argsort(-v[g,0],kind='stable')[:8]] for g in groups]))
    return t[ids]-offset,v[ids]


def links(root, shifts=SHIFTS, interior=None):
    seen = set()
    manifest = 'id-lagtag-interior.csv' if interior else 'id-twoarrays.csv'
    with (HERE/manifest).open() as f:
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            day = stamp[:8]
            split = 'transfer' if day in seen else 'screen'
            seen.add(day)
            offset = int(r['offset'])-51
            if interior:
                split = 'interior'
                x, first = interior(root,r,'first')
                y, second = interior(root,r,'second')
                y = y-offset
            else:
                x, first = inputs(root,r['first'],0)
                y, second = inputs(root,r['second'],offset)
            for block in range(9):
                a,b = x-block*20,y-block*20
                v = votes(a[(a>=2)&(a<7)], b[(b>=0)&(b<10)])
                top = L[v==v.max()]
                lag = top[np.argmin(abs(top))]
                if v.max()<8 or v.max()-v[abs(L-lag)>20].max()<2:
                    continue
                q = np.flatnonzero((a>=12.51)&(a<17.49))
                p = np.flatnonzero((b>=10)&(b<20))
                for shift in shifts:
                    matches = abs(a[q,None]+(lag+shift)/1000-b[p])<=.0050000001
                    h,j = np.where(matches)
                    i,k = q[h],p[j]
                    assert len(i)==len(set(i))==len(set(k))
                    assert np.all(np.diff(k)>0)
                    meta = dict(split=split,day=day,stamp=stamp,block=block,
                                lag_ms=lag,shift_ms=shift,n=len(i))
                    yield meta,np.rint(x[i]*16000).astype(int),np.rint((y[k]+offset)*16000).astype(int),first[i],second[k]


def scores(x,y,t):
    d = np.linalg.norm(x[:,None,:]-y[None,:,:],axis=2)
    n = len(t)
    rank = ((d[:,:,None]>d[:,None,:]).sum(1)
            + .5*((d[:,:,None]==d[:,None,:]).sum(1)-1))/(n-1)
    assert np.allclose(rank.mean(1),.5)
    dt = abs(t[:,None]-t)
    np.fill_diagonal(dt,dt.max()+1)
    other = dt.argmin(1)
    closest = d[np.arange(n),other]
    near = (closest>d.diagonal()).astype(float)+.5*(closest==d.diagonal())
    best = d==d.min(1,keepdims=True)
    top = best.diagonal()/best.sum(1)
    return rank,near,top,other


def aggregate(rows):
    for name in ('block','stamp','day'):
        out = defaultdict(list)
        for key,value in rows.items():
            out[key[:-1]].append(value)
        rows = {k:np.mean(v,axis=0) for k,v in out.items()}
        if name=='stamp':
            days = rows
    return rows[()],days


def save(name,rows):
    with (HERE/f'id-crosspulse-{name}.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def run(root, interior=None):
    rng = np.random.default_rng(2214)
    blocks,pairs = [],[]
    tables = defaultdict(dict)
    for meta,a,b,x,y in links(root,interior=interior):
        blocks.append(meta)
        n = len(a)
        if n<2:
            continue
        r,m,t,other = scores(x[:,1:],y[:,1:],b)
        level,l,u,_ = scores(x[:,:1],y[:,:1],b)
        idx = np.arange(n)
        shuffle = rng.permuted(np.broadcast_to(idx,(REPS,n)),axis=1)
        null = r[idx,shuffle].mean(1)
        values = [r.diagonal(),level.diagonal(),m,l,t,u,np.ones(n)/n]
        panel = meta['split'],meta['shift_ms']
        key = meta['day'],meta['stamp'],meta['block']
        tables[panel][key] = np.r_[np.mean(values,axis=1),null]
        for j in idx:
            pairs.append(dict(**meta,a=a[j],b=b[j],nearest_b=b[other[j]],
                              rank=r[j,j],level=level[j,j],near=m[j],near_level=l[j],
                              top=t[j],top_level=u[j]))
    prefix = 'interior-' if interior else ''
    save(prefix+'blocks',blocks)
    save(prefix+'pairs',pairs)
    print('split shift scope blocks matches singletons')
    print('date rank level near near_level top top_level chance null95 permutation_p')
    for split in (('interior',) if interior else ('transfer','screen')):
        common = set.intersection(*(set(tables[split,s]) for s in SHIFTS))
        for shift in SHIFTS:
            for scope in ('all','common'):
                rows = {k:v for k,v in tables[split,shift].items() if scope=='all' or k in common}
                selected = [z for z in blocks if z['split']==split and z['shift_ms']==shift
                            and (scope=='all' or (z['day'],z['stamp'],z['block']) in common)]
                print(split,shift,scope,len(rows),sum(z['n'] for z in selected if z['n']>=2),
                      sum(z['n']==1 for z in selected))
                overall,days = aggregate(rows)
                for label in ['all',*sorted(k[0] for k in days),*sorted('-'+k[0] for k in days)]:
                    vals = np.mean([d for (day,),d in days.items()
                                    if label in ('all',day) or (label.startswith('-') and label[1:]!=day)],axis=0)
                    if label=='all':
                        assert np.allclose(vals,overall)
                    p = (1+(vals[7:]>=vals[0]-1e-12).sum())/(1+REPS)
                    print(label,*(f'{z:.6f}' for z in [*vals[:7],np.quantile(vals[7:],.95),p]))


if __name__=='__main__':
    run(Path(sys.argv[1]))
