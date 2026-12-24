"""Clock-free ranking among newly detected B peaks."""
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
root,manifest,trace = map(Path,sys.argv[1:])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-hydroblindweak-{key}.csv').open('w') as f:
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
        keep = (abs(p[:,None]-old)>2400).all(axis=1)
        p = p[keep]
        pools[stamp] = p+20*fs
        cuts = centered(a[q[:,None]+np.arange(-96,384)])
        score = np.empty((len(q),len(p)))
        for j,t in enumerate(p):
            y = b[t-240:t+528]
            bank = centered(np.lib.stride_tricks.sliding_window_view(y,480))
            score[:,j] = abs(cuts@bank.T).max(axis=1)
        for k,r in enumerate(q):
            best,value = '',''
            if len(p):
                top = score[k].argmax()
                best = int(p[top]+20*fs)
                value = float(score[k,top])
                # Check winning candidate via rolling moments instead of matrix products.
                y = b[p[top]-240:p[top]+528]
                s,ss = np.r_[0,np.cumsum(y)],np.r_[0,np.cumsum(y*y)]
                energy = ss[480:]-ss[:-480]-(s[480:]-s[:-480])**2/480
                check = max(abs(np.correlate(y,cuts[k],mode='valid'))/np.sqrt(energy))
                assert abs(check-value)<1e-8
            yield dict(stamp=stamp,query=int(r+20*fs),candidates=len(p),best=best,value=value)


def score(row):
    stamp,q = row['stamp'],row['query']
    entries = cases[stamp,q]
    t = q+int(entries[0]['fixed_lag'])
    pool = pools[stamp]
    def trial(d):
        center = t+48*d
        avail = sum(abs(pool-center)<=144)
        assert avail<=1
        return int(avail),int(bool(row['best']) and abs(row['best']-center)<=144)
    a,h = trial(0)
    out = dict(**row,source=entries[0]['fixed'],available=a,hit=h,
               uniform=a/len(pool) if len(pool) else 0)
    for mode in ('below','all'):
        shifts = [d for d in (-500,-250,250,500) if mode=='all' or entries[d]['fixed']=='below']
        controls = [trial(d) for d in shifts]
        out[mode+'_n'] = len(shifts)
        out[mode+'_shifts'] = ' '.join(map(str,shifts))
        for i,k in enumerate(('available','hit')):
            out[mode+'_'+k] = mean(x[i] for x in controls) if controls else ''
    return out


def summary(data):
    for date in ('20240512','20240613'):
        group = [r for r in data if r['stamp'].startswith(date) and r['source']=='below']
        subsets = [('total','',group)]
        for stamp in sorted({r['stamp'] for r in group}):
            subsets.extend([('file',stamp,[r for r in group if r['stamp']==stamp]),
                            ('omit',stamp,[r for r in group if r['stamp']!=stamp])])
        for scope,key,rows in subsets:
            for mode in ('below','all'):
                part = [r for r in rows if r[mode+'_n']]
                stamps = sorted(set(r['stamp'] for r in part))
                by = [[r for r in part if r['stamp']==s] for s in stamps]
                freqs = Counter((r['stamp'],r['best']) for r in part if r['best'])
                fields = ['available','hit','uniform',mode+'_available',mode+'_hit']
                rates = {'file_'+k.replace(mode+'_','shift_'):mean(mean(r[k] for r in chunk) for chunk in by)
                         for k in fields}
                yield dict(date=date,scope=scope,key=key,mode=mode,total=len(rows),n=len(part),
                           pool=sum(len(pools[s]) for s in stamps),targets=len(freqs),
                           reuse=max(freqs.values(),default=0),available=sum(r['available'] for r in part),
                           hit=sum(r['hit'] for r in part),uniform=sum(r['uniform'] for r in part),
                           shift_available=sum(r[mode+'_available'] for r in part),
                           shift_hit=sum(r[mode+'_hit'] for r in part),**rates)


from collections import Counter
files,pools = {},{}
for line in checked(manifest,'273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a').read_text().splitlines():
    name,digest = line.split()
    files.setdefault(name[6:-4],{})[int(name[3:5])] = checked(root/name,digest)
rows = list(predict())
assert len(rows)==638
write('proposals',rows)
write('pools',[dict(stamp=s,candidate=t) for s,p in pools.items() for t in p])
with checked(trace,'478026bb964bce40a6dc9460fbe47301363af1c36b1eb34a94aeed8ea852b7a8').open() as f:
    cases = defaultdict(dict)
    for r in csv.DictReader(f):
        cases[r['stamp'],int(r['query'])][int(r['shift'])] = r
assert set(cases)=={(r['stamp'],r['query']) for r in rows}
data = list(map(score,rows))
write('decisions',data)
write('summary',list(summary(data)))
