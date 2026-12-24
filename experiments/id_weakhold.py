"""Earlier minute replication of blind weak candidate search."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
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


from collections import defaultdict
from statistics import mean

here = Path(__file__).parent
root,manifest = map(Path,sys.argv[1:])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-weakhold-{key}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def detect(x,multiple):
    threshold = multiple*np.median(abs(x-np.median(x)))/0.67448975
    p = find_peaks(abs(x),height=threshold,distance=2400)[0]
    return p[(p>=96)&(p+384<=len(x))]


def centered(x):
    y = x-x.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(y,axis=1,keepdims=True)
    assert np.all(norm>0)
    return y/norm


cut = 0.2769037594651947
def quota(gap,keep):
    n = int(sum(keep))
    threshold = sorted(gap,reverse=True)[n-1] if n else np.inf
    w = (gap>threshold).astype(float)
    if n:
        w[gap==threshold] = (n-sum(w))/sum(gap==threshold)
    assert abs(sum(w)-n)<1e-8
    return w


def predict():
    for stamp,paths in sorted(files.items()):
        n = min(paths)
        _,a = read(paths[n])
        _,b = read(paths[n+1])
        q = detect(a,8)
        q = q[(q>=3*fs)&(q<32*fs)]
        old = detect(b,8)
        p = detect(b,4)
        p = p[(p>=2*fs)&(p<33*fs)]
        p = p[(abs(p[:,None]-old)>2400).all(axis=1)]
        assert len(p)>=3
        pools[stamp] = p+20*fs
        cuts = centered(a[q[:,None]+np.arange(-96,384)])
        score = np.empty((len(q),len(p)))
        for j,t in enumerate(p):
            y = b[t-240:t+528]
            bank = centered(np.lib.stride_tricks.sliding_window_view(y,480))
            score[:,j] = abs(cuts@bank.T).max(axis=1)
        d = np.clip(1-score,0,1)
        best = d.argmin(axis=1)
        first,second = np.partition(d,1,axis=1)[:,:2].T
        assert (first<second).all()
        gap = (second-first)/second
        mutual = np.array([sum(d[:,j]<=d[i,j])==1 for i,j in enumerate(best)])
        assert np.array_equal(mutual,(d.argmin(axis=0)[best]==np.arange(len(q))))
        gate = gap>cut
        other = quota(gap,mutual)
        for i,k in enumerate(q):
            t = p[best[i]]
            y = b[t-240:t+528]
            s,ss = np.r_[0,np.cumsum(y)],np.r_[0,np.cumsum(y*y)]
            energy = ss[480:]-ss[:-480]-(s[480:]-s[:-480])**2/480
            check = max(abs(np.correlate(y,cuts[i],mode='valid'))/np.sqrt(energy))
            assert abs(check+first[i]-1)<1e-8
            yield dict(stamp=stamp,device=n,query=k+20*fs,candidates=len(p),best=t+20*fs,
                       gap=float(gap[i]),top=1,mutual=int(mutual[i]),same_gap=float(other[i]),
                       fixed=int(gate[i]),both=int(gate[i] and mutual[i]))


def evaluate(rows):
    for stamp,paths in sorted(files.items()):
        _,b = read(paths[min(paths)+1])
        threshold = 8*np.median(abs(b-np.median(b)))/0.67448975
        raw = find_peaks(abs(b))[0]
        strong = raw[abs(b[raw])>=threshold]+20*fs
        raw = raw+20*fs
        old = detect(b,8)+20*fs
        pool = pools[stamp]
        for r in rows:
            if stamp!=r['stamp']:
                continue
            t = r['query']+48*{9:5,11:6,15:-304}[r['device']]
            def label(d):
                center = t+48*d
                assert center-144>=22*fs and center+144<53*fs
                i = np.searchsorted(raw,center-144)
                below = int(i<len(raw) and raw[i]<=center+144 and not np.any(abs(strong-center)<=144))
                avail = int(min(abs(pool-center))<=144)
                hit = int(abs(r['best']-center)<=144)
                return below,avail,hit
            below,a,h = label(0)
            controls = {d:label(d) for d in (-500,-250,250,500)}
            out = dict(**r,below=below,available=a,hit=h,linked=int(min(abs(old-t))<=144))
            for mode in ('all','below'):
                keys = [k for k,v in controls.items() if mode=='all' or v[0]]
                out[mode+'_n'] = len(keys)
                out[mode+'_shifts'] = ' '.join(map(str,keys))
                for i,key in enumerate(('available','hit'),1):
                    out[mode+'_'+key] = mean(controls[k][i] for k in keys) if keys else ''
            yield out


def summary(data):
    for stamp,p in sorted(pools.items()):
        sample = [r for r in data if r['stamp']==stamp]
        for subset,mode in [('all','all'),('below','all'),('below','below')]:
            part = [r for r in sample if subset=='all' or r['below']]
            ready = [r for r in part if r[mode+'_n']]
            for rule in ('top','mutual','same_gap','fixed','both'):
                slots = sum(r[rule] for r in ready)
                avail = sum(r['available'] for r in ready)
                yield dict(stamp=stamp,device=sample[0]['device'],subset=subset,controls=mode,rule=rule,
                           pool=len(p),total=len(part),n=len(ready),available=avail,uniform=avail/len(p),
                           shifted_available=sum(r[mode+'_available'] for r in ready),
                           issues=slots,refused=len(ready)-slots,agree=sum(r[rule]*r['hit'] for r in ready),
                           shift_agree=sum(r[rule]*r[mode+'_hit'] for r in ready),
                           targets=len({r['best'] for r in ready if r[rule]}))


files,pools = {},{}
for line in checked(manifest,'a3d5a95e430b96e07c935314f84c5b1f335189388252ec2f22db1c71c9a792e1').read_text().splitlines():
    name,digest = line.split()
    files.setdefault(name[6:-4],{})[int(name[3:5])] = checked(root/name,digest)
rows = list(predict())
assert len(rows)==311
write('proposals',rows)
write('pools',[dict(stamp=s,candidate=t) for s,p in pools.items() for t in p])
data = list(evaluate(rows))
assert sum(r['linked'] for r in data)==93
write('decisions',data)
write('summary',list(summary(data)))
