"""Search one band and measure the other without realigning."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfiltfilt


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
root,manifest,trace,folder = map(Path,sys.argv[1:])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-weakbands-{key}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def table(path,digest):
    with checked(path,digest).open() as f:
        return list(csv.DictReader(f))


def bands(path):
    z = read(path)[1]
    f = np.fft.rfftfreq(len(z),1/fs)
    ft = np.fft.rfft(z)
    return [np.fft.irfft(ft*mask,n=len(z)) for mask in
            ((3000<=f)&(f<11500),(11500<=f)&(f<=20000))]


def centered(x):
    y = x-x.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(y,axis=1,keepdims=True)
    assert np.all(norm>0)
    return y/norm


def search(stamp,other,q,p,bands_a,bands_b,limit):
    for k in (0,1):
        a,b = bands_a[k],bands_b[k]
        cuts = centered(a[q[:,None]+np.arange(-96,384)])
        score = np.empty((len(q),len(p)))
        offsets = np.empty(score.shape,int)
        for j,t in enumerate(p):
            x = np.lib.stride_tricks.sliding_window_view(b[t-240:t+528],480)
            z = abs(cuts@centered(x).T)
            score[:,j] = z.max(axis=1)
            offsets[:,j] = z.argmax(axis=1)-144
        for pool,m in [('full',len(p)),('equal',limit)]:
            j = score[:,:m].argmax(axis=1)
            lag = offsets[np.arange(len(q)),j]
            t = p[j]+lag
            best = score[np.arange(len(q)),j]
            def at(x,y,shift):
                left = centered(x[q[:,None]+np.arange(-96,384)])
                right = centered(y[t[:,None]+np.arange(-96,384)+48*shift])
                return abs((left*right).sum(axis=1))
            assert np.allclose(at(a,b,0),best,atol=1e-10,rtol=0)
            ref = {s:at(bands_a[1-k],bands_b[1-k],s) for s in shifts}
            for i,v in enumerate(q):
                yield dict(stamp=stamp,other=other,query=v+20*fs,search=('low','high')[k],
                           pool=pool,candidates=m,best=p[j[i]]+20*fs,lag=lag[i],value=best[i],
                           held=ref[0][i],controls=' '.join(str(ref[s][i]) for s in shifts[1:]),
                           delta=ref[0][i]-mean(float(ref[s][i]) for s in shifts[1:]))


def predict():
    for stamp,paths in sorted(files.items()):
        n = min(paths)
        other, = [s for s,p in files.items() if s!=stamp and n in p]
        a = bands(paths[n])
        q = np.array(sorted(q for s,q in choices if s==stamp))-20*fs
        limit = min(len(pools[s]) for s in (stamp,other))
        for s in (stamp,other):
            b = bands(files[s][n+1])
            p = np.array(sorted(pools[s]))-20*fs
            print(stamp,s,len(q),len(p),flush=True)
            yield from search(stamp,s,q,p,a,b,limit)


shifts = [0,-500,-250,250,500]
files = {}
for line in checked(manifest,'273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a').read_text().splitlines():
    name,digest = line.split()
    files.setdefault(name[6:-4],{})[int(name[3:5])] = checked(root/name,digest)
choices = {(r['stamp'],int(r['query'])):r for r in table(folder/'id-hydroblindweak-proposals.csv',
           '6bc9ea0cbba5d7f845fdff5bdcb6ef7200d7b96d5127c8db455a6e1274304339')}
pools = defaultdict(list)
for r in table(folder/'id-hydroblindweak-pools.csv','b7c788a01ddb9d77efc2db6c23a992daa3ef501dca43b80c8f21445f09910f3e'):
    pools[r['stamp']].append(int(r['candidate']))
assert len(choices)==638
rows = list(predict())
write('proposals',rows)


def summarize():
    for date in ('20240512','20240613'):
        stamps = sorted(s for s in files if s.startswith(date))
        for band in ('low','high'):
            for sub in ('all','below','original'):
                for size in ('full','equal'):
                    data = [r for r in decisions if r['stamp'] in stamps and r['search']==band and
                            r['pool']==size and (sub=='all' or r[sub])]
                    for scope,v in [('total','')]+[(name,s) for name in ['file','omit'] for s in stamps]:
                        part = [r for r in data if scope=='total' or ((scope=='file')==(r['stamp']==v))]
                        linked = [r for r in part if r['hit']]
                        def avg(rows,key):
                            by = defaultdict(list)
                            for r in rows:
                                by[r['stamp']].append(float(r[key]))
                            return mean(mean(g) for g in by.values()) if by else ''
                        yield dict(date=date,search=band,pool=size,subset=sub,scope=scope,key=v,n=len(part),
                                   hit=len(linked),wrong_hit=sum(r['wrong_hit'] for r in part),
                                   **{f'shift_{s}':sum(r[f'shift_{s}'] for r in part) for s in shifts[1:]},
                                   held=avg(part,'held'),wrong=avg(part,'wrong'),advantage=avg(part,'advantage'),
                                   delta=avg(part,'delta'),hit_held=avg(linked,'held'),hit_delta=avg(linked,'delta'))


labels = {(r['stamp'],int(r['query'])):r for r in table(trace,
          '478026bb964bce40a6dc9460fbe47301363af1c36b1eb34a94aeed8ea852b7a8') if r['shift']=='0'}
decoys = {(r['stamp'],r['query'],r['search'],r['pool']):r for r in rows if r['stamp']!=r['other']}
decisions = []
for r in rows:
    if r['stamp']!=r['other']:
        continue
    s,q = r['stamp'],r['query']
    d = decoys[s,q,r['search'],r['pool']]
    target = q+int(labels[s,q]['fixed_lag'])
    decisions.append(dict(stamp=s,query=q,search=r['search'],pool=r['pool'],below=int(labels[s,q]['fixed']=='below'),
                          original=int(abs(int(choices[s,q]['best'])-target)<=144),
                          hit=int(abs(r['best']-target)<=144),wrong_hit=int(abs(d['best']-target)<=144),
                          **{f'shift_{u}':int(abs(r['best']-target-48*u)<=144) for u in shifts[1:]},
                          held=r['held'],wrong=d['held'],advantage=r['held']-d['held'],delta=r['delta']))
assert len(decisions)==638*4 and sum(r['original'] for r in decisions)==29*4
write('decisions',decisions)
write('summary',list(summarize()))
