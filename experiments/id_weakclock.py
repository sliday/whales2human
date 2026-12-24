"""Sample-level timing references on fixed weak winners."""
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
root,manifest,trace,proposals = map(Path,sys.argv[1:])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-weakclock-{key}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def detect(x,multiple):
    threshold = multiple*np.median(abs(x-np.median(x)))/0.67448975
    p = find_peaks(abs(x),height=threshold,distance=2400)[0]
    return p[(p>=96)&(p+384<=len(x))]


def table(path,h):
    with checked(path,h).open() as f:
        return list(csv.DictReader(f))


files = {}
for line in checked(manifest,'273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a').read_text().splitlines():
    name,digest = line.split()
    files.setdefault(name[6:-4],{})[int(name[3:5])] = checked(root/name,digest)
choices = table(proposals,'6bc9ea0cbba5d7f845fdff5bdcb6ef7200d7b96d5127c8db455a6e1274304339')
labels = {(r['stamp'],int(r['query'])):r for r in table(trace,
          '478026bb964bce40a6dc9460fbe47301363af1c36b1eb34a94aeed8ea852b7a8') if r['shift']=='0'}
assert len(labels)==len(choices)==638


def calibrate(paths):
    n = min(paths)
    offset = {9:5,11:6,15:-304}[n]*48
    a = detect(read(paths[n])[0],8)
    b = detect(read(paths[n+1])[0],8)
    pairs = [(int(i),int(j-i-offset)) for i in a if 3*fs<=i<17*fs for j in b
             if 2*fs<=j<18*fs and abs(j-i-offset)<=144]
    assert len({i for i,d in pairs})==len(pairs)
    span = (pairs[-1][0]-pairs[0][0])/fs if pairs else 0
    if len(pairs)<3 or span<5:
        return pairs,span,None
    slope = float(np.median([(v-u)*fs/(j-i) for i,u in pairs for j,v in pairs if i<j]))
    intercept = float(np.median([d-slope*i/fs for i,d in pairs]))
    return pairs,span,(round(float(np.median([d for i,d in pairs]))),slope,intercept)


def residuals():
    for stamp,paths in sorted(files.items()):
        pairs,span,fit = calibrate(paths)
        for q,d in pairs:
            early.append(dict(stamp=stamp,query=q,residual=d))
        calib.append(dict(stamp=stamp,n=len(pairs),span=span,median=fit[0] if fit else '',
                          slope=fit[1] if fit else '',intercept=fit[2] if fit else ''))
        for r in choices:
            if r['stamp']!=stamp:
                continue
            q,w = int(r['query']),int(r['best'])
            old = labels[stamp,q]
            ref = int(old['fixed_lag'])
            offsets = {k:int(old[k+'_lag'])-ref for k in ('fixed','local','drift')}
            if fit:
                offsets.update(median=fit[0],linear=round(fit[1]*q/fs+fit[2]))
            for k,change in offsets.items():
                strong = int(old['fixed_ref'])-q-ref-change if old['fixed_ref'] else ''
                weak = w-q-ref-change
                yield dict(stamp=stamp,query=q,winner=w,clock=k,below=int(old['fixed']=='below'),
                           correction=change,strong=strong,weak=weak,initial=int(abs(w-q-ref)<=144))


def contrast(rows):
    for date in ('20240512','20240613'):
        stamps = sorted(s for s in files if s.startswith(date))
        for mode in ('all','below'):
            sub = [r for r in rows if r['stamp'] in stamps and (mode=='all' or r['below'])]
            for scope,v in [('total','')]+[(name,s) for name in ('file','omit') for s in stamps]:
                for k in ('fixed','local','drift','median','linear'):
                    data = [r for r in sub if r['clock']==k and (scope=='total' or ((scope=='file')==(r['stamp']==v)))]
                    d = np.array([r['weak'] for r in data])
                    orig = np.array([r['initial'] for r in data],dtype=bool)
                    now = abs(d)<=144
                    out = dict(date=date,mode=mode,scope=scope,key=v,clock=k,files=len({r['stamp'] for r in data}),
                               n=len(data),initial=int(orig.sum()),gained=int((now & ~orig).sum()),
                               lost=int((orig & ~now).sum()))
                    for shift in (0,-500,-250,250,500):
                        ds = abs(d-shift*48)
                        center = int(sum(ds<=144))
                        wide = int(sum(ds<=1440))
                        yield dict(**out,shift=shift,central=center,wide=wide,outer=wide-center,
                                   excess=center-(wide-center)*289/2592)


def distributions(rows):
    for prefix in [*sorted(files),'20240512','20240613','9','11','15']:
        stamps = [s for s,p in files.items() if (str(min(p))==prefix if len(prefix)<3 else s.startswith(prefix))]
        for k in ('fixed','local','drift','median','linear'):
            sub = [r for r in rows if r['stamp'] in stamps and r['clock']==k]
            for group in ('early','strong','original_weak'):
                if group=='early':
                    if k!='fixed':
                        continue
                    d = [r['residual'] for r in early if r['stamp'] in stamps]
                elif group=='strong':
                    d = [r['strong'] for r in sub if r['strong']!='']
                else:
                    d = [r['weak'] for r in sub if r['initial'] and r['below']]
                if d:
                    q1,med,q3 = np.percentile(d,[25,50,75])
                    yield dict(key=prefix,clock=k,group=group,n=len(d),q1=q1,median=med,q3=q3,
                               med_abs=np.median(np.abs(d)),inside=sum(abs(t)<=144 for t in d))


early,calib = [],[]
rows = list(residuals())
write('residuals',rows)
write('early',early)
write('calibration',calib)
write('distributions',list(distributions(rows)))
write('counts',list(contrast(rows)))
