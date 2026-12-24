"""Reproduce the fixed BLE first-pair support and held-pair transfer."""
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf


here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
fs = 16000
mid = 15*fs//2
sos = signal.butter(4, (2000,7500), btype='bandpass', fs=fs, output='sos')
names = (here/'id-delayreplicate-files.txt').read_text().splitlines()
hashes = dict(line.split() for line in (here/'id-delayreplicate-prefixes.sha256').read_text().splitlines())
assert list(hashes)==names and len(set(k[8:16] for k in names))==18
screen = {a[0]:a[1:] for a in map(str.split,(here/'id-delayreplicate-support.txt').read_text().splitlines()[:-1])}


def read(name):
    path = root/(name+'.prefix')
    if path.stat().st_size!=1048576 or sha256(path.read_bytes()).hexdigest()!=hashes[name]:
        raise ValueError(f'Prefix mismatch for {name}')
    with sf.SoundFile(path) as audio:
        if (audio.samplerate,audio.channels,audio.format)!=(fs,4,'FLAC'):
            raise ValueError(f'Unexpected recording format for {name}')
        return audio.read(2*mid)


def features(x,t,shift=None):
    if shift is None:
        cut = x[t-72:t+72]
    else:
        cut = x[mid+(np.arange(t-72,t+72)-mid+shift)%mid]
    a = cut[8:-8,0]
    b = np.lib.stride_tricks.sliding_window_view(cut[:,1],128)
    rho = (b@a)/np.maximum(1e-20, np.linalg.norm(a)*np.linalg.norm(b,axis=1))
    return int(rho.argmax())-8, float(rho.max()), float(np.log(max(1e-20,np.sqrt(np.mean(a*a)))))


def screen_first(x):
    first = signal.sosfiltfilt(sos,x[:,:2],axis=0)
    envelope = abs(signal.hilbert(first[:,0]))
    threshold = 10**.6*np.repeat(np.median(envelope.reshape(-1,fs),axis=1),fs)
    events = signal.find_peaks(envelope,height=threshold,distance=480)[0]
    marks = []
    for t in events:
        if 72<=t<=len(x)-72:
            lag,rho,_ = features(first,t)
            if rho>=.6:
                marks.append((int(t),lag,rho))
    counts = {i:tuple(sum(i<=lag<=i+1 and (t<mid)==early for t,lag,_ in marks)
                      for early in (True,False)) for i in range(-8,8)}
    choices = [(i,j) for i,j in combinations(counts,2) if j>=i+3 and min(counts[i]+counts[j])>=2]
    selected = None
    if choices:
        def priority(pair):
            a,b = pair
            n = counts[a]+counts[b]
            return -min(n),-sum(n),a,b
        best = min(choices,key=priority)
        selected = best,sorted((t,idx,lag,rho) for idx,i in enumerate(best)
                               for t,lag,rho in marks if i<=lag<=i+1)
    return (len(events),len(marks),len(choices)),selected


eligible = {}
for name in names:
    try:
        x = read(name)
    except RuntimeError:
        assert screen[name][0]=='insufficient'
        continue
    if len(x)<2*mid or screen[name][0]=='insufficient':
        # The frozen manifest excludes one incomplete excerpt even if
        # a different decoder handles their truncated terminal frames.
        assert screen[name][0]=='insufficient'
        continue
    counts,selected = screen_first(x)
    assert counts==tuple(map(int,screen[name]))
    if selected:
        eligible[name] = selected
assert len(eligible)==4


def credit(labels,early,reference,late):
    medians = [np.median(reference[early & (labels==k)]) for k in (0,1)]
    dif = np.abs(late-medians[1])-np.abs(late-medians[0])
    return (1 + (1-2*labels[~early])*np.sign(dif))/2


def balanced(hits,y):
    return float(np.mean([hits[y==k].mean() for k in (0,1)]))


def write(key,rows):
    with (here/f'id-delayreplicate-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


outputs,controls,summary = [],[],{}
print('date bins counts early0 late0 early1 late1 nearest_mark_distance_samples rho>=.6 total late_hits lag level time balanced_lag level time shifted')
for name,(bins,marks) in sorted(eligible.items()):
    day = name[8:16]
    second = signal.sosfiltfilt(sos,read(name)[:,2:],axis=0)
    times,y = np.array([q[:2] for q in marks]).T
    early = times<mid
    target = y[~early]
    distance = int(times[~early].min()-times[early].max())
    assert distance>=144
    lag,rho,level = np.array([features(second,t) for t in times]).T
    lag_hit = credit(y,early,lag,lag[~early])
    level_hit = credit(y,early,level,level[~early])
    time_hit = (target==y[early][-1]).astype(float)
    shifts = []
    for k in range(1,30):
        shifted = np.array([features(second,t,fs*k//4)[0] for t in times[~early]])
        values = credit(y,early,lag,shifted)
        shifts.append(balanced(values,target))
        controls.append(dict(day=day,shift_s=k/4,balanced=shifts[-1],correct=float(values.sum()),
                             late=len(values),lags=' '.join(map(str,shifted))))
    raw = [lag_hit,level_hit,time_hit]
    summary[day] = np.array([balanced(h,target) for h in raw]+[np.mean(shifts)])
    sizes = [int(np.sum((y==j)&(early==half))) for j in (0,1) for half in (True,False)]
    print(day,*bins,*sizes,distance,int((rho>=.6).sum()),len(marks),
          *[float(h.sum()) for h in raw],*[round(float(v),6) for v in summary[day]])
    for i,(t,label,lag12,rho12) in enumerate(marks):
        keys = ('delay_credit','level_credit','time_credit')
        result = {key:'' if early[i] else float(h[i-early.sum()]) for key,h in zip(keys,raw)}
        outputs.append(dict(file=name,sample=t,early=int(early[i]),group=label,lag12=lag12,rho12=rho12,
                            lag34=int(lag[i]),rho34=rho[i],log_rms3=level[i],**result))
write('marks',outputs)
write('shifts',controls)
late = [r for r in outputs if not r['early']]
print('pooled n correct delay level time shifted',len(late),
      *[sum(r[key] for r in late) for key in ('delay_credit','level_credit','time_credit')],
      round(sum(r['correct'] for r in controls)/29,6))
print('averages delay level time shifted and delay gains')
for omit in ['none',*summary]:
    mean = np.mean([v for k,v in summary.items() if k!=omit],axis=0)
    print(omit,*[round(float(a),6) for a in [*mean,*(mean[0]-mean[1:])]])

print('early stability: day group0 n median modal_fraction group1 n median modal_fraction stable balanced_late')
for name in sorted(eligible):
    day = name[8:16]
    early = [r for r in outputs if r['file']==name and r['early']]
    diagnostic = []
    for group in (0,1):
        lags = [r['lag34'] for r in early if r['group']==group]
        modal = max(lags.count(lag) for lag in set(lags))/len(lags)
        diagnostic.append((len(lags),float(np.median(lags)),modal))
    stable = min(item[2] for item in diagnostic)>=.75 and abs(diagnostic[0][1]-diagnostic[1][1])>=1
    print(day,*diagnostic,int(stable),round(float(summary[day][0]),6))
print('raw checks: day max_abs_r exact_duplicates pairs_at_least_.99')
for name in sorted(eligible):
    pcm = read(name)
    r = np.corrcoef(pcm.T)
    pairs = list(combinations(range(4),2))
    peak = max(abs(r[i,j]) for i,j in pairs)
    duplicates = [(i+1,j+1) for i,j in pairs if np.array_equal(pcm[:,i],pcm[:,j])]
    flagged = [(i+1,j+1) for i,j in pairs if abs(r[i,j])>=.99]
    print(name[8:16],round(float(peak),6),duplicates,flagged)

bands = []
lowpass = signal.butter(4,1000,btype='lowpass',fs=fs,output='sos')
for name in sorted(eligible):
    pcm = read(name)
    high = signal.sosfiltfilt(sos,pcm,axis=0)
    low = signal.sosfiltfilt(lowpass,pcm,axis=0)
    for i,j in combinations(range(4),2):
        c = [np.corrcoef(high[8:-8,i],high[8+l:len(high)-8+l,j])[0,1] for l in range(-8,9)]
        peak = int(np.argmax(np.abs(c)))
        bands.append(dict(date=name[8:16],i=i+1,j=j+1,raw=np.corrcoef(pcm[:,i],pcm[:,j])[0,1],
                          low=np.corrcoef(low[:,i],low[:,j])[0,1],working=c[8],
                          lag=peak-8,peak=c[peak]))
write('bands',bands)
print('post hoc peak absolute correlation over channel pairs: raw low working shifted_working')
for day in sorted(summary):
    print(day,*[round(float(max(abs(r[k]) for r in bands if r['date']==day)),6)
                for k in ('raw','low','working','peak')])
