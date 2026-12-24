"""Reciprocal recovery on intact and alternate minute pools."""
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
root,early,later = map(Path,sys.argv[1:4])
methods = ('spectrum','peaks','background')
cut = .20457400070136805


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-hydromutual-{key}.csv').open('w') as f:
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


def matched(rows,rule):
    k = sum(r[rule] for r in rows)
    scores = sorted((r['gap'] for r in rows if r['forward']),reverse=True)
    threshold = scores[k-1] if k else np.inf
    fraction = (k-sum(v>threshold for v in scores))/scores.count(threshold) if k else 0
    for r in rows:
        r[rule+'_gap'] = fraction if r['gap']==threshold else int(r['gap']>threshold)
    assert abs(sum(r[rule+'_gap'] for r in rows)-k)<1e-8


def replay():
    context = Path(sys.argv[4]) if len(sys.argv)>4 else here/'id-hydrocontext-decisions.csv'
    decoys = Path(sys.argv[5]) if len(sys.argv)>5 else here/'id-hydrodecoy-decisions.csv'
    with checked(context,'e8876feb3327c8b9c8de0cc4e54a97b7afa3842b549357aea6829ddc3646c235').open() as f:
        ref = {(r['stamp'],int(r['query'])):r for r in csv.DictReader(f) if r['method']=='peaks'}
    with checked(decoys,'d656f0aa0e0057f8872daa7cf8a2f3c6cff34d9ca4af6a860abfd70854e23949').open() as f:
        other = {(r['stamp'],int(r['query'])):r for r in csv.DictReader(f)
                 if r['method']=='peaks' and r['mode']=='other'}
    files = inputs()
    for stamp,(stage,n,ia,a,ib,b) in files.items():
        assert len(ia)>=3
        for mode,source in [('intact',ref),('other',other)]:
            target = stamp if mode=='intact' else source[stamp,ia[0]]['target']
            _,rec,_,_,ic,c = files[target]
            assert n==rec
            dist = cdist(a['peaks'],c['peaks'],metric='cosine')
            reverse = cdist(c['peaks'],a['peaks'],metric='cosine')
            rows = []
            for i,q in enumerate(ia):
                r = source[stamp,q]
                idx = np.arange(len(ic))
                if mode=='other':
                    assert r['target']==target
                    idx = midpoints(idx,int(r['size']))
                j,g,v = rank(ic[idx],dist[i,idx])
                assert j==int(r['best']) and abs(g-float(r['gap']))<1e-10 and v==int(r['issued'])
                ix, = np.flatnonzero(ic==j)
                back,h,w = rank(ia,reverse[ix])
                unique = back==q and h>0
                assert unique==bool(np.sum(dist[:,ix]<=dist[i,ix])==1)
                rows.append(dict(stage=stage,stamp=stamp,target=target,mode=mode,query=q,
                                 best=j,gap=g,back=back,reverse_gap=h,forward=v,
                                 mutual=int(v and unique),both=int(v and unique and w)))
            for rule in ('mutual','both'):
                matched(rows,rule)
                assert len({r['best'] for r in rows if r[rule]})==sum(r[rule] for r in rows)
            for row in rows:
                for k in ('fixed','local'):
                    v = ref[stamp,row['query']][k]
                    row[k] = ('false' if mode=='other' else 'unlinked' if not v else
                              'agree' if int(v)==row['best'] else 'wrong')
                yield row


def summary(rows):
    for stage in ('later','next'):
        for date in ('20240512','20240613'):
            sample = [r for r in rows if r['stage']==stage and r['stamp'].startswith(date)]
            for stamp in ['all']+sorted(set(r['stamp'] for r in sample)):
                for mode in ('intact','other'):
                    part = [r for r in sample if r['mode']==mode and (stamp=='all' or stamp==r['stamp'])]
                    for clock in (['fixed','local'] if mode=='intact' else ['fixed']):
                        for rule in ('forward','mutual','mutual_gap','both','both_gap'):
                            counts = {k:sum(r[rule] for r in part if r[clock]==k)
                                      for k in ('agree','wrong','unlinked','false')}
                            n = sum(counts.values())
                            lost = sum(r['forward'] for r in part if r[clock]=='agree')-counts['agree']
                            yield dict(stage=stage,date=date,stamp=stamp,mode=mode,clock=clock,
                                       rule=rule,n=len(part),issues=n,refused=len(part)-n,lost=lost,**counts)


rows = list(replay())
assert len(rows)==1898
write('decisions',rows)
write('summary',list(summary(rows)))
