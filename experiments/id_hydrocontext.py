"""Recorder-specific contrast on prior transients and background tiles."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy.spatial.distance import cdist
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt


fs = 48000
sos = butter(4, [3000,20000], fs=fs, btype="bandpass", output="sos")


def read(path):
    rate, x = wavfile.read(path)
    assert rate in (fs,4*fs) and x.dtype==np.int16 and x.shape==(55*rate,)
    def block(z):
        z = z.astype(float)
        if rate!=fs:
            z = resample_poly(z,1,4)
        return sosfiltfilt(sos,z)
    return block(x[:20*rate]),block(x[20*rate:])


def detect(z):
    threshold = 8*np.median(np.abs(z-np.median(z)))/0.67448975
    idx = find_peaks(np.abs(z),height=threshold,distance=fs//20)[0]
    return idx[(idx>=96)&(idx+384<=len(z))]


here = Path(__file__).parent
root,folder = map(Path,sys.argv[1:])
methods = ('spectrum','peaks','background')
cut = .20457400070136805


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-hydrocontext-{key}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def unit(x):
    norm = np.linalg.norm(x,axis=1,keepdims=True)
    assert np.all(norm>0)
    return x/norm


def spectrum(x):
    return unit(abs(np.fft.rfft((x-x.mean(1,keepdims=True))*np.hanning(480),axis=1)[:,30:201]))


def features(path,first):
    prior,test = read(path)
    all_peaks = detect(prior)
    p = all_peaks[(all_peaks>=fs)&(all_peaks<19*fs)]
    tiles = np.arange(fs,19*fs,480)
    keep = (abs(tiles[:,None]+240-all_peaks)>960).all(axis=1)
    pool = [prior[p[:,None]+np.arange(-96,384)],prior[tiles[keep,None]+np.arange(480)]]
    idx = detect(test)
    lo,hi = (3,32) if first else (2,33)
    idx = idx[(idx>=lo*fs)&(idx<hi*fs)]
    base = spectrum(test[idx[:,None]+np.arange(-96,384)])
    out = {'spectrum':base}
    for key,sample in zip(methods[1:],pool):
        if len(sample)>=3:
            med = np.median(spectrum(sample),axis=0)
            if np.all(med>0):
                out[key] = unit(base/med)
    return idx+20*fs,out,len(p),int(keep.sum())


def panel(stage,stamp,paths):
    n = min(paths)
    ia,a,pa,ba = features(paths[n],True)
    ib,b,pb,bb = features(paths[n+1],False)
    print(stage,stamp,len(ia),len(ib),pa,pb,ba,bb)
    budget = None
    for method in methods:
        if method not in a or method not in b:
            print(stamp,method,'unsupported')
            continue
        dist = np.maximum(0,1-a[method]@b[method].T)
        u,v = np.partition(dist,1,axis=1)[:,:2].T
        assert len(ib)>=3 and np.all(v>0)
        gap = (v-u)/v
        winner = ib[dist.argmin(axis=1)]
        alt = cdist(a[method],b[method],metric="cosine")
        order = np.argsort(alt,axis=1)
        two = np.take_along_axis(alt,order[:,:2],axis=1)
        assert np.array_equal(winner,ib[order[:,0]])
        assert np.allclose(gap,1-two[:,0]/two[:,1],atol=1e-10,rtol=0)
        if method=='spectrum':
            budget = int(sum(gap>cut))
        assert sum(gap>0)>=budget
        boundary = sorted(gap,reverse=True)[budget-1] if budget else np.inf
        fraction = (budget-sum(gap>boundary))/max(1,sum(gap==boundary))
        for q,j,g in zip(ia,winner,gap):
            yield dict(stage=stage,stamp=stamp,device=n,query=int(q),candidates=len(ib),
                       peaks_a=pa,peaks_b=pb,tiles_a=ba,tiles_b=bb,method=method,best=int(j),
                       gap=float(g),issued=int(g>cut),matched=float(fraction if g==boundary else g>boundary))


def predict():
    for stage,name,digest in [('next','hydroblind','a3d5a95e430b96e07c935314f84c5b1f335189388252ec2f22db1c71c9a792e1'),
                              ('later','hydrohold','273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a')]:
        manifest = checked(folder/f'id-{name}-hashes.txt',digest)
        groups = {}
        for line in manifest.read_text().splitlines():
            filename,h = line.split()
            groups.setdefault(filename[6:-4],{})[int(filename[3:5])] = checked(root/filename,h)
        for stamp,paths in sorted(groups.items()):
            yield from panel(stage,stamp,paths)


def summary(rows):
    for stage in ('later','next'):
        for date in ('20240512','20240613'):
            sample = [r for r in rows if r['stage']==stage and r['stamp'].startswith(date)]
            subsets = [('total','',sample)]
            for stamp in sorted({r['stamp'] for r in sample}):
                subsets += [('file',stamp,[r for r in sample if r['stamp']==stamp]),
                            ('omit',stamp,[r for r in sample if r['stamp']!=stamp])]
            for scope,v,part in subsets:
                for method in methods:
                    sub = [r for r in part if r['method']==method]
                    if not sub:
                        continue
                    for clock in ('fixed','local'):
                        linked = [r for r in sub if r[clock]]
                        unlinked = [r for r in sub if not r[clock]]
                        for budget in ('matched','issued'):
                            agree = sum(r[budget] for r in linked if r['best']==r[clock])
                            wrong = sum(r[budget] for r in linked if r['best']!=r[clock])
                            outside = sum(r[budget] for r in unlinked)
                            assert abs(agree+wrong+outside-sum(r[budget] for r in sub))<1e-8
                            yield dict(stage=stage,date=date,scope=scope,value=v,method=method,clock=clock,
                                       budget=budget,n=len(sub),links=len(linked),top=sum(r['best']==r[clock] for r in linked),
                                       offers=agree+wrong+outside,agree=agree,wrong=wrong,outside=outside)


rows = list(predict())
write('proposals',rows)
with checked(folder/'id-phasebank-decisions.csv','a661ca3fddda27b0a12e29103160dc3293e39eb82869184890436250f527004c').open() as f:
    reference = {(r['stamp'],int(r['query'])):r for r in csv.DictReader(f)
                 if r['method']=='spectrum' and r['stage']!='calibration'}
assert len(reference)==sum(r['method']=='spectrum' for r in rows)
for r in rows:
    old = reference[r['stamp'],r['query']]
    if r['method']=='spectrum':
        assert all(str(r[k])==old[k] for k in ('stage','best','issued','candidates','device'))
        assert abs(r['gap']-float(old['gap']))<1e-10
    for clock in ('fixed','local'):
        r[clock] = int(old[clock]) if old[clock] else ''
write('decisions',rows)
write('summary',list(summary(rows)))
