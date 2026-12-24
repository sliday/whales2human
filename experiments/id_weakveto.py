"""Reciprocal and forward-gap decisions on weak peaks."""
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
root,manifest,trace = map(Path,sys.argv[1:4])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-weakveto-{key}.csv').open('w') as f:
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
folder = Path(sys.argv[4]) if len(sys.argv)>4 else here
files,pools = {},defaultdict(list)
for line in checked(manifest,'273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a').read_text().splitlines():
    name,digest = line.split()
    files.setdefault(name[6:-4],{})[int(name[3:5])] = checked(root/name,digest)
with checked(folder/'id-hydroblindweak-pools.csv','b7c788a01ddb9d77efc2db6c23a992daa3ef501dca43b80c8f21445f09910f3e').open() as f:
    for r in csv.DictReader(f):
        pools[r['stamp']].append(int(r['candidate']))
with checked(folder/'id-hydroblindweak-proposals.csv','6bc9ea0cbba5d7f845fdff5bdcb6ef7200d7b96d5127c8db455a6e1274304339').open() as f:
    frozen = {(r['stamp'],int(r['query'])):r for r in csv.DictReader(f)}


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
        q = detect(a,8)
        q = q[(q>=3*fs)&(q<32*fs)]
        cuts = centered(a[q[:,None]+np.arange(-96,384)])
        alt, = [s for s,p in files.items() if s!=stamp and n in p]
        m = min(len(pools[stamp]),len(pools[alt]))
        for target in (stamp,alt):
            _,b = read(files[target][n+1])
            p = np.array(pools[target])
            score = np.empty((len(q),len(p)))
            for j,t in enumerate(p-20*fs):
                bank = centered(np.lib.stride_tricks.sliding_window_view(b[t-240:t+528],480))
                score[:,j] = abs(cuts@bank.T).max(axis=1)
            for mode,idx in [('full',np.arange(len(p))),('equal',(2*np.arange(m)+1)*len(p)//(2*m))]:
                d = np.clip(1-score[:,idx],0,1)
                j = d.argmin(axis=1)
                y = p[idx[j]]
                first,second = np.partition(d,1,axis=1)[:,:2].T
                assert (second>first).all()
                gap = (second-first)/second
                reverse = np.partition(d,1,axis=0)[:2]
                mutual = (d.argmin(axis=0)[j]==np.arange(len(q)))&(reverse[0,j]<reverse[1,j])
                gate = gap>cut
                both = gate&mutual
                cmp1,cmp2 = quota(gap,mutual),quota(gap,both)
                assert len(set(y[mutual]))==sum(mutual)
                for k,query in enumerate(q+20*fs):
                    if stamp==target and mode=='full':
                        old = frozen[stamp,query]
                        assert y[k]==int(old['best']) and abs(1-first[k]-float(old['value']))<1e-9
                    yield dict(stamp=stamp,target=target,mode=mode,query=query,size=len(idx),winner=y[k],
                               gap=gap[k],top=1,mutual=int(mutual[k]),same_gap=cmp1[k],
                               fixed=int(gate[k]),both=int(both[k]),both_gap=cmp2[k])


def summary(rows):
    for date in ('20240512','20240613'):
        sample = [r for r in rows if r['stamp'].startswith(date)]
        for stamp in ['all']+sorted(set(r['stamp'] for r in sample)):
            for mode in ('full','equal'):
                for src in ('intact','swap'):
                    for subset in ('all','below'):
                        sub = [r for r in sample if r['mode']==mode and (stamp=='all' or r['stamp']==stamp)
                               and (src=='intact')==(r['stamp']==r['target']) and (subset=='all' or r['below'])]
                        for rule in ('top','mutual','same_gap','fixed','both','both_gap'):
                            count = sum(r[rule] for r in sub)
                            agree = sum(r[rule]*r['hit'] for r in sub)
                            yield dict(date=date,stamp=stamp,mode=mode,source=src,subset=subset,rule=rule,
                                       n=len(sub),issued=count,refused=len(sub)-count,agree=agree,
                                       lost=sum(r['hit'] for r in sub)-agree,wrong_minute=count if src=='swap' else '',
                                       unique=len({(r['target'],r['winner']) for r in sub if r[rule]}))


rows = list(predict())
assert len(rows)==4*638
write('proposals',rows)
with checked(trace,'478026bb964bce40a6dc9460fbe47301363af1c36b1eb34a94aeed8ea852b7a8').open() as f:
    times = {(r['stamp'],int(r['query'])):r for r in csv.DictReader(f) if r['shift']=='0'}
for r in rows:
    t = times[r['stamp'],r['query']]
    r['below'] = int(t['fixed']=='below')
    r['hit'] = int(r['stamp']==r['target'] and abs(r['winner']-r['query']-int(t['fixed_lag']))<=144)
write('summary',list(summary(rows)))
