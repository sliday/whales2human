"""Repeat frozen subthreshold timing contrasts on the #2151 next files."""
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


from statistics import mean

here = Path(__file__).parent
root,manifest,trace = map(Path,sys.argv[1:])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-hydroearlier-{key}.csv').open('w') as f:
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


def detect(z):
    threshold = 8*np.median(np.abs(z-np.median(z)))/0.67448975
    idx = find_peaks(np.abs(z),height=threshold,distance=fs//20)[0]
    return idx[(idx>=96)&(idx+384<=len(z))]


def score():
    for stamp,paths in sorted(files.items()):
        n = min(paths)
        _,a = read(paths[n])
        _,b = read(paths[n+1])
        ia,ib = detect(a),detect(b)
        ia = ia[(ia>=3*fs)&(ia<32*fs)]
        ib = ib[(ib>=2*fs)&(ib<33*fs)]
        locs = find_peaks(abs(b))[0]
        threshold = 8*np.median(abs(b-np.median(b)))/.67448975
        mag = np.zeros(len(b))
        mag[locs] = abs(b[locs])/threshold
        def ratio(t):
            return float(max(mag[t-144:t+145]))
        sub = [r for r in cases if r['stamp']==stamp]
        assert list(ia+20*fs)==[int(r['query']) for r in sub]
        for q,r in zip(ia,sub):
            t = q+{9:5,11:6,15:-304}[n]*48
            refs = ib[abs(ib-t)<=144]+20*fs
            assert len(refs)<=1 and (str(refs[0]) if len(refs) else '')==r['fixed']
            assert int(r['best']) in ib+20*fs and int(r['candidates'])==len(ib)
            target = ratio(t)
            below = 0<target<1
            if not below and not len(refs):
                continue
            assert bool(len(refs))!=below
            controls = {d:ratio(t+d*48) for d in (-500,-250,250,500)}
            shifts = [d for d,v in controls.items() if not below or 0<v<1]
            for earlier in ([0,30] if below else [0]):
                x,y = q-48*earlier,t-48*earlier
                val,lag = match(a,b,x,y)
                scores = {d:match(a,b,x,y+48*d)[0] for d in shifts}
                for restriction in (['any','same'] if below else ['any']):
                    use = [d for d in shifts if restriction=='any' or (target<.5)==(controls[d]<.5)]
                    comp = [scores[d] for d in use]
                    yield dict(stamp=stamp,query=int(r['query']),offer=int(float(r['matched'])),
                               source='below' if below else 'linked',earlier=earlier,restriction=restriction,
                               ratio=target,band=('lower' if target<.5 else 'upper') if below else 'linked',
                               shifts=' '.join(map(str,use)),ratios=' '.join(str(controls[d]) for d in use),
                               n=len(use),value=val,lag=lag,controls=' '.join(map(str,comp)),
                               delta=val-mean(comp) if comp else '',
                               credit=mean(.5 if val==v else float(val>v) for v in comp) if comp else '')
def summary(rows):
    for date in ('20240512','20240613'):
        stamps = sorted({s for s in files if s.startswith(date)})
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


with checked(trace,'e8876feb3327c8b9c8de0cc4e54a97b7afa3842b549357aea6829ddc3646c235').open() as f:
    cases = [r for r in csv.DictReader(f) if r['stage']=='next' and r['method']=='peaks']
assert len(cases)==311
files = {}
for line in checked(manifest,'a3d5a95e430b96e07c935314f84c5b1f335189388252ec2f22db1c71c9a792e1').read_text().splitlines():
    name,digest = line.split()
    files.setdefault(name[6:-4],{})[int(name[3:5])] = checked(root/name,digest)
rows = list(score())
write('queries',rows)
stats = []
for rule in ['any','same']:
    for band in ['all','lower','upper']:
        sub = [r for r in rows if r['restriction']==rule and band in ('all',r['band'])]
        stats += [dict(rule=rule,band=band,**r) for r in summary(sub) if r['total']]
write('summary',stats)
