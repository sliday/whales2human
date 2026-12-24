"""Absent-event tests using frozen hydrocontext features."""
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
root,early,later,phase = map(Path,sys.argv[1:5])
methods = ('spectrum','peaks','background')
cut = .20457400070136805


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-hydrodecoy-{key}.csv').open('w') as f:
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


def inputs():
    files = {}
    for stage,manifest,digest in [('next',early,'a3d5a95e430b96e07c935314f84c5b1f335189388252ec2f22db1c71c9a792e1'),
                                  ('later',later,'273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a')]:
        groups = {}
        for line in checked(manifest,digest).read_text().splitlines():
            filename,h = line.split()
            groups.setdefault(filename[6:-4],{})[int(filename[3:5])] = checked(root/filename,h)
        for stamp,paths in sorted(groups.items()):
            n = min(paths)
            ia,a,*_ = features(paths[n],True)
            ib,b,*_ = features(paths[n+1],False)
            files[stamp] = stage,n,ia,a,ib,b
    return files


def midpoints(pos,m):
    return pos[(2*np.arange(m)+1)*len(pos)//(2*m)]


def rank(pos,d):
    if len(pos)<3:
        return None,0.,0
    i,j = np.argsort(d,kind='stable')[:2]
    g = float((d[j]-d[i])/d[j]) if d[j]>0 else 0.
    return int(pos[i]),g,int(g>cut)


def replay():
    context = Path(sys.argv[5]) if len(sys.argv)>5 else here/'id-hydrocontext-decisions.csv'
    with checked(context,'e8876feb3327c8b9c8de0cc4e54a97b7afa3842b549357aea6829ddc3646c235').open() as f:
        ref = {(r['stamp'],int(r['query']),r['method']):r for r in csv.DictReader(f)}
    with checked(phase,'a661ca3fddda27b0a12e29103160dc3293e39eb82869184890436250f527004c').open() as f:
        raw = {(r['stamp'],int(r['query'])):r for r in csv.DictReader(f)
               if r['method']=='spectrum' and r['stage']!='calibration'}
    files = inputs()
    for stamp,(stage,n,ia,a,ib,b) in files.items():
        order = sorted(t for t,x in files.items() if x[1]==n)
        assert len(order)==3
        alt = order[(order.index(stamp)+1)%3]
        _,_,_,_,ic,c = files[alt]
        for method in methods:
            dist = cdist(a[method],b[method],metric='cosine')
            other = cdist(a[method],c[method],metric='cosine')
            for ix,q in enumerate(ia):
                r = ref[stamp,q,method]
                best,gap,base = rank(ib,dist[ix])
                assert best==int(r['best']) and base==int(r['issued']) and abs(gap-float(r['gap']))<1e-10
                ok = np.flatnonzero(abs(ib-q-48*{9:5,11:6,15:-304}[n])>2400)
                for k in ('fixed','local'):
                    if r[k]:
                        assert int(r[k]) in ib and int(r[k]) not in ib[ok]
                m = min(len(ok),len(ic))
                for mode,idx in [('masked',ok),('matched',midpoints(ok,m)),
                                 ('other',midpoints(np.arange(len(ic)),m))]:
                    swapped = mode=='other'
                    pos = (ic if swapped else ib)[idx]
                    d = (other if swapped else dist)[ix,idx]
                    j,g,v = rank(pos,d)
                    if method=='spectrum' and mode=='masked' and r['fixed'] and len(ib)-len(ok)==1:
                        old = raw[stamp,q]
                        assert v==int(old['fixed_masked_issue']) and abs(g-float(old['fixed_masked_gap']))<1e-9
                    yield dict(stage=stage,stamp=stamp,device=n,query=q,linked=int(bool(r['fixed'])),
                               intact=base,method=method,mode=mode,target=alt if swapped else stamp,
                               original=len(ib),removed=len(ib)-len(ok),size=len(idx),best=j,gap=g,issued=v)


def summary(rows):
    for stage in ('later','next'):
        for date in ('20240512','20240613'):
            sample = [r for r in rows if r['stage']==stage and r['stamp'].startswith(date)]
            for stamp in ['all']+sorted(set(r['stamp'] for r in sample)):
                for link in ['all',0,1]:
                    for method in methods:
                        for mode in ('masked','matched','other'):
                            part = [r for r in sample if r['method']==method and r['mode']==mode
                                    and (stamp=='all' or r['stamp']==stamp) and (link=='all' or r['linked']==link)]
                            if not part:
                                continue
                            issued = [r for r in part if r['issued']]
                            yield dict(stage=stage,date=date,stamp=stamp,linked=link,method=method,mode=mode,
                                       queries=len(part),intact=sum(r['intact'] for r in part),offers=len(issued),
                                       refused=len(part)-len(issued),distinct=len({(r['target'],r['best']) for r in issued}),
                                       minimum=min(r['size'] for r in part),maximum=max(r['size'] for r in part))


rows = list(replay())
assert len(rows)==949*3*3
write('decisions',rows)
write('summary',list(summary(rows)))
