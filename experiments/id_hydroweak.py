"""Conditional overlap at below-threshold B locations with matched shifted searches."""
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
root,manifest,trace = map(Path,sys.argv[1:])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-hydroweak-{key}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def match(a,b,q,t):
    x = a[q-96:q+384]
    x = x-x.mean()
    y = b[t-240:t+528]
    assert len(x)==480 and len(y)==768
    s = np.r_[0,np.cumsum(y)]
    ss = np.r_[0,np.cumsum(y*y)]
    energy = ss[480:]-ss[:-480]-(s[480:]-s[:-480])**2/480
    assert min(energy)>0 and x@x>0
    z = abs(np.correlate(y,x,mode='valid'))/np.sqrt(energy*(x@x))
    assert len(z)==289
    w = np.lib.stride_tricks.sliding_window_view(y,480)
    w = w-w.mean(axis=1,keepdims=True)
    other = abs(w@x)/(np.linalg.norm(w,axis=1)*np.linalg.norm(x))
    assert np.allclose(z,other,rtol=0,atol=1e-8)
    return float(z.max()),int(z.argmax())-144


def score():
    for stamp,paths in sorted(files.items()):
        n = min(paths)
        _,a = read(paths[n])
        _,b = read(paths[n+1])
        for (s,index),group in cases.items():
            if stamp!=s:
                continue
            actual = group[0]
            below = actual['fixed']=='below'
            if not below and not actual['fixed_ref']:
                continue
            shifts = [d for d in group if d and (not below or group[d]['fixed']=='below')]
            for earlier in ([0,30] if below else [0]):
                q = index-fs*20-48*earlier
                t = q+int(actual['fixed_lag'])
                value,lag = match(a,b,q,t)
                controls = [match(a,b,q,t+48*d)[0] for d in shifts]
                yield dict(stamp=s,query=index,offer=int(actual['offer']),source='below' if below else 'linked',
                           earlier=earlier,shifts=' '.join(map(str,shifts)),n=len(controls),value=value,lag=lag,
                           controls=' '.join(map(str,controls)),delta=value-mean(controls) if controls else '',
                           credit=mean(.5 if value==v else float(value>v) for v in controls) if controls else '')


def summary(rows):
    for date in ('20240512','20240613'):
        stamps = sorted({s for s,q in cases if s.startswith(date)})
        for source,earlier in [('below',0),('below',30),('linked',0)]:
            for offer in ('all','offers'):
                sub = [r for r in rows if r['stamp'] in stamps and r['source']==source and
                       r['earlier']==earlier and (offer=='all' or r['offer'])]
                for scope,k in [('total','')]+[(name,s) for name in ('file','omit') for s in stamps]:
                    group = [r for r in sub if scope=='total' or ((scope=='file')==(r['stamp']==k))]
                    for require in ([1,4] if source=='below' else [4]):
                        data = [r for r in group if r['n']>=require]
                        days = sorted({r['stamp'] for r in data})
                        out = {}
                        for metric in ('value','delta','credit'):
                            out[metric] = mean(mean(r[metric] for r in data if r['stamp']==s) for s in days) if data else ''
                            out['query_'+metric] = mean(r[metric] for r in data) if data else ''
                        yield dict(date=date,source=source,earlier=earlier,subset=offer,scope=scope,key=k,
                                   minimum=require,total=len(group),eligible=len(data),files=len(days),**out)


with checked(trace,'478026bb964bce40a6dc9460fbe47301363af1c36b1eb34a94aeed8ea852b7a8').open() as f:
    cases = defaultdict(dict)
    for r in csv.DictReader(f):
        cases[r['stamp'],int(r['query'])][int(r['shift'])] = r
files = {}
for line in checked(manifest,'273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a').read_text().splitlines():
    name,digest = line.split()
    files.setdefault(name[6:-4],{})[int(name[3:5])] = checked(root/name,digest)
rows = list(score())
assert len(rows)==2*477+126
write('queries',rows)
write('summary',list(summary(rows)))
