"""Fixed AMAR timing matches, paired interval losses. No downloads."""
import csv
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import id_lagtag as lt
import id_twoarrays as old
import id_relink as rl
lt.old = old

FS = 16000
SOS = butter(4, (2000,7200), btype="bandpass", fs=FS, output="sos")


def links(x, y, lag, gate):
    m = np.abs(x[:,None]+lag-y[None,:]) <= gate + 1e-10
    i,j = np.where(m & (m.sum(0)==1) & (m.sum(1)[:,None]==1))
    return [(int(i[h]), int(j[h])) for h in
            np.flatnonzero((np.diff(i)==1) & (np.diff(j)==1))]


def localizer(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    data, rate = sf.read(path, dtype="float32")
    if rate!=FS or data.shape[1]!=4:
        raise ValueError(path)

    @lru_cache(None)
    def locate(sample, channel):
        raw = data[sample-800:sample+801,channel-1].astype(float)
        assert len(raw) == 1601
        z = sosfiltfilt(SOS, raw)
        envelope = np.convolve(abs(hilbert(z)),np.ones(8)/8,"same")

        def peak(v, center):
            return center-16 + int(np.argmax(v[center+784:center+817]))
        e = peak(envelope,0)
        return np.array([sample, sample+e, sample+peak(abs(z),e), sample+peak(abs(z),0)])
    return locate


def observations(root, tracks):
    seen = set()
    with (HERE/'id-twoarrays.csv').open() as f:
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            day = stamp[:8]
            split = 'transfer' if day in seen else 'screen'
            seen.add(day)
            offset = int(r['offset'])-51
            a = rl.series(tracks,r['first'],0)
            b = rl.series(tracks,r['second'],offset)
            fa,fb = [localizer(root/r[k],r[k+'_sha256']) for k in ('first','second')]
            for w,(u,v) in enumerate(zip(a,b)):
                for k,(j,lag,_) in lt.seeds(u,v).items():
                    x = u[k][(u[k]>=12.02)&(u[k]<16)]
                    y = v[j]
                    base = dict(split=split, day=day, stamp=stamp, block=w, a=k,b=j,
                                lag_ms=round(lag*1000))
                    yield dict(**base, eligible=max(0,len(x)-1),
                               shifted=len(links(x,y,lag+.5,.010)),
                               matched=len(links(x,y,lag,.010)))
                    for gate in (10,5):
                        for h,i in links(x,y,lag,gate/1000):
                            for c in (2,3) if gate==10 else (2,):
                                row = dict(**base, gate=gate, channel=c, pos=h, partner=i)
                                for side,fn,t in [('a',fa,x[h:h+2]+20*w),
                                                  ('b',fb,y[i:i+2]+20*w+offset)]:
                                    for q,s in enumerate(np.rint(t*FS).astype(int)):
                                        for method,value in zip(('raw','env','abs','sym'),fn(s,c)):
                                            row[f'{side}{q}_{method}'] = int(value)
                                yield row
            del fa,fb


def key(r):
    return r['day'],r['stamp'],r['block'],r['a']


def summarize(rows, ppm=0, ratio=False):
    gap = {}
    for r in rows:
        t = np.array([[r[f'{s}1_{m}']-r[f'{s}0_{m}'] for m in
                       ('raw','env','abs','sym')] for s in 'ab'])
        assert (t>0).all()
        gap[key(r),r['pos']] = t
    layers = defaultdict(list)
    for (group,i),g in gap.items():
        if ratio:
            if (group,i+1) not in gap:
                continue
            g = g/(g+gap[group,i+1])
        loss = abs(g[1]*(1+ppm/1e6)-g[0]) * (1e6 if ratio else 1e6/FS)
        layers[group].append(loss)
    raw = np.concatenate(list(layers.values()))
    print('n wins_env ties wins_abs', len(raw), *(int((np.sign(raw[:,1]-raw[:,2])==v).sum())
                                                  for v in [-1,0,1]))
    for _ in range(3):
        above = defaultdict(list)
        for group,values in layers.items():
            above[group[:-1]].append(np.mean(values,axis=0))
        layers = above
    days = {d:np.mean(v,axis=0) for (d,),v in layers.items()}
    for which in ['all',*days,*['-'+d for d in days]]:
        use = [v for d,v in days.items() if which in ('all',d) or
               (which.startswith('-') and which[1:]!=d)]
        if use:
            means = np.mean(use,axis=0)
            print(which,*[f'{x:.4f}' for x in (*means,means[2]-means[1])])


def report(links, obs):
    for split in ('transfer','screen'):
        subset = [r for r in links if r['split']==split]
        print(split,'day files blocks linked_tracks eligible matched shifted')
        for d in ['all',*sorted({r['day'] for r in subset})]:
            p = [r for r in subset if d in ('all',r['day'])]
            print(d,*(len({key(r)[:i] for r in p if r['matched']}) for i in [2,3,4]),
                  *(sum(r[c] for r in p) for c in ('eligible','matched','shifted')))
        print('raw envelope abs symmetric abs_minus_envelope')
        for gate,c,ppm,ratio in [(10,2,0,False),(10,2,100,False),(10,2,-100,False),
                                 (10,2,0,True),(5,2,0,False),(10,3,0,False)]:
            p = [r for r in obs if (r['split'],r['gate'],r['channel'])==(split,gate,c)]
            if gate==10 and c==2:
                assert len(p)==sum(r['matched'] for r in subset)
            unique = {(r['stamp'],s,r[f'{s}{q}_raw']):r[f'{s}{q}_abs']!=r[f'{s}{q}_env']
                      for r in p for q in (0,1) for s in 'ab'}
            print('gate channel ppm ratio changed/total',gate,c,ppm,ratio,
                  sum(unique.values()),len(unique))
            summarize(p,ppm,ratio)


if __name__=='__main__':
    data = list(observations(*map(Path,sys.argv[1:])))
    panels = []
    for name in ('links','intervals'):
        part = [r for r in data if ('eligible' in r)==(name=='links')]
        with (HERE/f'id-dualanchor-{name}.csv').open('w') as f:
            writer = csv.DictWriter(f, fieldnames=list(part[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(part)
        panels.append(part)
    report(*panels)
