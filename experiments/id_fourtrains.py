"""Enumerate peak sets before any locator or label comparison."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ANCHOR = Path(sys.argv[3]).resolve()
if sha256((ANCHOR/'id_fouranchor.py').read_bytes()).hexdigest() != 'adaaa14cf7c5ef71f84bb6203f44661db3be0889e991bede1cfe70609780a0b6':
    raise ValueError(ANCHOR)
sys.path.insert(0,str(ANCHOR))
from id_fouranchor import timings, clip_detections, inputs, WIN, STEP, TOL, SCALES
from id_fourjoin import read_pcm


def write(name,rows):
    with (HERE/f'id-fourtrains-{name}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def enumerate_sets(t,p):
    offsets = np.arange(.5-WIN,.5+WIN+STEP/2,STEP)
    padded = np.r_[t,np.inf,-np.inf]
    for scale in SCALES:
        q = p*scale+offsets[:,None]
        j = np.searchsorted(t,q)
        d = np.where(abs(padded[j]-q)<abs(padded[j-1]-q),j,j-1)
        for ii in d[(abs(padded[d]-q)<=TOL).all(axis=1)]:
            if len(set(ii))!=4:
                raise ValueError('reused detection')
            yield tuple(np.rint(t[ii]*44100).astype(int))


def feature(x,j):
    if j<220 or j+221>len(x):
        return None
    y = x[j-220:j+221].astype(float)
    y -= y.mean()
    magnitude = abs(np.fft.rfft(y*np.hanning(441)))[20:191]
    norm = np.linalg.norm(magnitude)
    if not norm:
        return None
    return magnitude/norm,np.log(np.sqrt(np.mean(y*y)))


def run():
    files,rows = inputs(Path(sys.argv[1]))
    idx = np.array([j for j,(_,p) in rows.items() if len(p)==4])
    P = np.stack([rows[j][1] for j in idx])
    out = []
    for i,path in files.items():
        fs,duration,ts,_,_ = clip_detections(str(path))
        t = np.sort(ts[0])
        assert fs==44100 and np.all(np.diff(t)>2*TOL)
        groups = defaultdict(set)
        for line in idx[timings(t,P,.5)==4]:
            sets = set(enumerate_sets(t,rows[line][1]))
            if not sets:
                raise ValueError((i,line))
            for s in sets:
                groups[s].add(line)
        x = read_pcm(str(path))[0][:,0]
        feat = {j:feature(x,j) for s in groups for j in s}
        for s,lines in sorted(groups.items()):
            shape = level = ''
            if all(feat[j] is not None for j in s):
                vectors,rms = zip(*(feat[j] for j in s))
                a = np.array(vectors)
                shape = float((a@a.T)[np.triu_indices(4,1)].mean())
                level = float(np.mean(rms))
            out.append(dict(clip=i,samples='|'.join(map(str,s)),lines='|'.join(map(str,sorted(lines))),
                            shape=shape,level=level))
    write('sets',out)


if __name__ == '__main__':
    run()
