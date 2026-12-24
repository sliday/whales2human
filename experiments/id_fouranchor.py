"""Duration-free comparison. Freeze acoustic counts before opening locators."""
import csv
from hashlib import sha256
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = Path(sys.argv[2]).resolve()
if sha256((BASE/'id_fourjoin.py').read_bytes()).hexdigest() != '241db4c14aeb236456f607dfb903fd37293973d1834f6992927843d3aaaedd42':
    raise ValueError(BASE)
sys.path.insert(0,str(BASE))
from id_fourjoin import inputs, clip_detections, SCALES, WIN, STEP, TOL, anchored


def write(name,rows):
    with (HERE/f'id-fouranchor-{name}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def timings(t,p,anchor):
    # At least three marks must individually be reachable. Discarding
    # 0..2-hit patterns cannot affect a 4-vs-3 or 4-vs-4 decision.
    out = np.zeros(len(p),dtype=int)
    starts = np.arange(anchor-WIN,anchor+WIN+STEP/2,STEP)
    padded = np.r_[t,np.inf,-np.inf]
    def distance(q):
        z = np.searchsorted(t,q)
        return np.minimum(abs(padded[z]-q), abs(padded[z-1]-q))
    for scale in SCALES:
        a = p*scale
        idx = np.flatnonzero((distance(a+anchor)<WIN+TOL+1e-10).sum(axis=1)>=3)
        if not len(idx):
            continue
        hits = (distance(a[idx,None,:]+starts[None,:,None])<=TOL).sum(axis=2)
        out[idx] = np.maximum(out[idx],hits.max(axis=1))
    return out


if __name__ == '__main__':
    files,rows = inputs(Path(sys.argv[1]))
    idx = np.array([j for j,(_,p) in rows.items() if len(p)==4])
    P = np.stack([rows[j][1] for j in idx])
    # Makes all four-hit assignments one-to-one.
    if np.min(np.diff(P,axis=1))*min(SCALES)<=2*TOL:
        raise ValueError('overlapping tolerance')
    out = []
    for i,path in files.items():
        fs,duration,ts,_,_ = clip_detections(str(path))
        t = np.sort(ts[0])
        eligible = {j for j,(d,p) in rows.items() if abs(d+1-duration)*fs<=1.00001}
        for ms in (500,470,530):
            scores = timings(t,P,ms/1000)
            h = dict(zip(idx,scores))
            for j in sorted(eligible|set(idx[scores>=3])):
                s = h.get(j,0)
                if j in eligible:
                    actual = anchored([t],rows[j][1],anchor=ms/1000)
                    if j in h and max(2,s)!=max(2,actual):
                        raise ValueError((i,j,s,actual))
                    s = actual
                out.append(dict(clip=i,ms=ms,line=j,eligible=int(j in eligible),hits=s))
    write('scores',out)
