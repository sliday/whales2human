"""Candidate losses and three early timing references on #2154."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, correlate, find_peaks, resample_poly, sosfiltfilt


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


def offset(a,b,left,right):
    def env(x):
        return np.log(np.maximum(1e-12,np.sqrt(np.mean(x.reshape(-1,48)**2,axis=1))))
    first = env(a)[left*1000:right*1000]
    first -= first.mean()
    other = env(b)[(left-2)*1000:(right+2)*1000]
    corr = correlate(other,first,mode="valid",method="fft")
    def rolling(v):
        s = np.r_[0,np.cumsum(v)]
        return s[len(first):]-s[:-len(first)]
    norm = np.sqrt((rolling(other**2)-rolling(other)**2/len(first))*(first@first))
    score = corr/norm
    assert np.isfinite(score).all()
    return int(np.argmax(score))-2000,float(score.max())


def detect(z):
    threshold = 8*np.median(np.abs(z-np.median(z)))/0.67448975
    idx = find_peaks(np.abs(z),height=threshold,distance=fs//20)[0]
    return idx[(idx>=96)&(idx+384<=len(z))]


here = Path(__file__).parent
root,manifest,source = map(Path,sys.argv[1:])


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-hydropool-{key}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def resolve(q,lag,ib,winner,raw,above):
    target = q+lag
    nearest = int(ib[np.argmin(abs(ib-target))])
    delta = nearest-target
    ref = nearest if abs(delta)<=144 else ''
    if target-144<22*fs or target+144>=53*fs:
        return 'outside','',delta
    if ref:
        return ('winner' if ref==winner else 'rival'),ref,delta
    if np.any(abs(above-target)<=144):
        return 'suppressed','',delta
    i = np.searchsorted(raw,target-144)
    if i<len(raw) and raw[i]<=target+144:
        return 'below','',delta
    return 'none','',delta


def trace(paths,stamp,queries):
    n = min(paths)
    ac,a = read(paths[n])
    bc,b = read(paths[n+1])
    fixed = {9:5,11:6,15:-304}[n]
    local,score = offset(ac,bc,3,17)
    early,s1 = offset(ac,bc,3,10)
    late,s2 = offset(ac,bc,10,17)
    clocks.append(dict(stamp=stamp,device=n,fixed=fixed,local=local,score=score,early=early,early_score=s1,
                       late=late,late_score=s2,apparent_ms_per_s=(late-early)/7))
    ia,ib = detect(a)+20*fs,detect(b)+20*fs
    ia = ia[(ia>=23*fs)&(ia<52*fs)]
    ib = ib[(ib>=22*fs)&(ib<53*fs)]
    assert list(ia)==[int(r['query']) for r in queries]
    threshold = 8*np.median(np.abs(b-np.median(b)))/0.67448975
    positions = find_peaks(abs(b))[0]
    raw = positions+20*fs
    above = raw[abs(b[positions])>=threshold]
    for r in queries:
        q,w = int(r['query']),int(r['best'])
        assert w in ib and len(ib)==int(r['candidates']) and float(r['matched']) in (0.,1.)
        drift = round((early+(late-early)*(q/fs-6.5)/7)*48)
        for shift in (0,-500,-250,250,500):
            out = dict(stamp=stamp,query=q,winner=w,offer=int(float(r['matched'])),shift=shift)
            refs = []
            for name,lag in [('fixed',fixed*48),('local',local*48),('drift',drift)]:
                status,ref,delta = resolve(q,lag+48*shift,ib,w,raw,above)
                if shift==0 and name!='drift':
                    start = q+lag-20*fs
                    block = abs(b[start-145:start+146])
                    z = block[1:-1]
                    largest = z[(z>block[:-2])&(z>block[2:])].max(initial=0.)
                    assert (largest>=threshold)==(status in ("winner","rival","suppressed"))
                    assert str(ref)==r[name]
                refs.append(ref)
                out.update({name:status,name+'_lag':lag,name+'_ref':ref,name+'_delta':delta})
            out['stability'] = ('outside' if any(out[k]=='outside' for k in ('fixed','local','drift')) else
                                'ambiguous' if len(set(refs))>1 else 'stable_link' if refs[0] else 'stable_missing')
            yield out


def summary(data):
    for date in ('20240512','20240613'):
        stamps = sorted({r['stamp'] for r in data if r['stamp'].startswith(date)})
        for key in [date]+stamps:
            for offer in ('all','offers'):
                for shift in (0,-500,-250,250,500):
                    sub = [r for r in data if r['stamp'].startswith(key) and r['shift']==shift and
                           (offer=='all' or r['offer'])]
                    for name in ('fixed','local','drift'):
                        vals = {k:sum(r[name]==k for r in sub) for k in
                                ('winner','rival','below','suppressed','none','outside')}
                        states = {k:sum(r['stability']==k for r in sub) for k in
                                  ('stable_link','stable_missing','ambiguous')}
                        assert sum(vals.values())==len(sub)
                        yield dict(panel=key,subset=offer,shift=shift,clock=name,n=len(sub),
                                   ceiling=vals['winner']+vals['rival'],**vals,**states,
                                   outside_any=len(sub)-sum(states.values()))


with checked(source,'e8876feb3327c8b9c8de0cc4e54a97b7afa3842b549357aea6829ddc3646c235').open() as f:
    queries = [r for r in csv.DictReader(f) if r['stage']=='later' and r['method']=='peaks']
assert len(queries)==638
files = {}
for line in checked(manifest,'273b7b8aad183229e888ccefe4e080b7a9ca792ac250ec4a30445fcda98f228a').read_text().splitlines():
    name,digest = line.split()
    files.setdefault(name[6:-4],{})[int(name[3:5])] = checked(root/name,digest)
clocks = []
data = [r for stamp,p in sorted(files.items()) for r in trace(p,stamp,[q for q in queries if q['stamp']==stamp])]
write('clocks',clocks)
write('trace',data)
write('summary',list(summary(data)))
