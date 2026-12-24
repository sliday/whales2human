"""Held-out transient comparisons, not source identification."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, correlate, find_peaks, resample_poly, sosfiltfilt


here = Path(__file__).resolve().parent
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


def offset(a,b):
    def env(x):
        return np.log(np.maximum(1e-12,np.sqrt(np.mean(x.reshape(-1,48)**2,axis=1))))
    first = env(a)[3000:17000]
    first -= first.mean()
    other = env(b)[1000:19000]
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


def features(z,i):
    a = z[i-96:i+384]
    a = a-a.mean()
    ac = np.abs(np.correlate(a,a,"full")[479+96:479+240])/(a@a)
    profile = np.maximum.reduceat(ac, np.ceil(np.arange(30)*48/10).astype(int))
    return (96+int(np.argmax(ac))),profile/np.linalg.norm(profile)


def matches(a,b,ms):
    pairs = []
    for i in a:
        if len(b):
            diff = abs(b-i-ms*48)
            if diff.min()<=144:
                pairs.append((i,b[np.argmin(diff)]))
    assert len(set(j for _,j in pairs))==len(pairs)
    return pairs


def run(n, other, writer):
    ac,a = audio[n]
    bc,b = audio[n+1]
    cc,c = audio[other]
    lag,r = offset(ac,bc)
    alt,ar = offset(ac,cc)
    conditions = {"aligned":lag, "utc":0, "minus1000":lag-1000, "minus500":lag-500,
                  "plus500":lag+500, "plus1000":lag+1000, "other":alt}
    ia,ib,ic = map(detect,(a,b,c))
    ia = ia[(ia>=3*fs)&(ia<32*fs)]
    for shift in conditions.values():
        ia = ia[(ia+48*shift>=96+144)&(ia+48*shift+144+384<=len(b))]
    groups = {k:matches(ia,ic if k=="other" else ib,ms) for k,ms in conditions.items()}
    paired = groups["aligned"]
    medians = [features(bc,i)[0] for i in detect(bc)]
    median = float(np.median(medians)) if medians else np.nan
    print(n,n+1,"offset_ms r",lag,round(r,5),"other",other,alt,round(ar,5),
          "anchors",len(ia),"counts",{k:len(v) for k,v in groups.items()})
    print("calibration peaks median_samples",len(medians),median)
    values = []
    for k,(i,j) in enumerate(paired):
        x,u = features(a,i)
        y,v = features(b,j)
        q,w = features(b,paired[(k+1)%len(paired)][1])
        metrics = (int(abs(x-y)<=4.8),int(abs(x-q)<=4.8),int(abs(x-median)<=4.8)
                   if medians else np.nan, float(u@v),float(u@w))
        values.append(metrics)
        writer.writerow((n,i+20*fs,j+20*fs,lag,x,y,q,median,*metrics))
    avg = np.mean(values,axis=0) if values else np.full(5,np.nan)
    ok = (len(paired)>=10 and len(paired)>max(len(g) for k,g in groups.items()
          if k not in ("aligned","utc")) and avg[0]>avg[1] and avg[0]>avg[2] and avg[3]>avg[4])
    print("peak rotate median profile rotate",*np.round(avg,5),"pass",bool(ok))
    return np.r_[len(paired)/len(ia) if len(ia) else np.nan,avg]


audio = {}
lines = (here/"id-externalpanel-hashes.txt").read_text().splitlines()
assert len(lines)==6
for line in lines:
    name,digest = line.split()
    path = Path(sys.argv[1])/name
    assert sha256(path.read_bytes()).hexdigest()==digest
    audio[int(name[3:5])] = read(path)
with (here/"id-externalpanel-matches.csv").open("w") as f:
    writer = csv.writer(f,lineterminator="\n")
    writer.writerow("first sample48 sample192_at48 offset_ms lag48 lag192_at48 rotated median peak_hit rotated_hit median_hit profile_cos rotated_cos".split())
    results = [run(n,other,writer) for n,other in [(9,12),(11,16),(15,10)]]
print("date coverage peak rotate median profile rotate")
print("May 12",*np.round(np.mean(results[:2],axis=0),5))
print("Jun 13",*np.round(results[2],5))


def rotations(first, second, pairs, shift):
    peaks, profiles = [], []
    for z,indices in zip((first, second),zip(*pairs)):
        lag,profile = zip(*(features(z,i-shift) for i in indices))
        peaks.append(np.asarray(lag))
        profiles.append(np.vstack(profile))
    values = np.array([(np.mean(abs(peaks[0]-np.roll(peaks[1],j))<=4.8),
                        np.sum(profiles[0]*np.roll(profiles[1],j,axis=0))/len(pairs))
                       for j in range(len(pairs))])
    for key,v in zip(("peak","profile"),values.T):
        print(key,*(round(float(x),6) for x in (v[0],v[1:].mean(),v[0]-v[1:].mean())),
              int(np.sum(v[1:]>=v[0])))


print("diagnostic: full PCM rail counts / samples")
for line in lines:
    name = line.split()[0]
    _,raw = wavfile.read(Path(sys.argv[1])/name)
    print(name,int(np.sum((raw==-32768)|(raw==32767))),len(raw))
print("shift_samples metric observed mean_rotation difference rotations_ge_observed")
with (here/"id-externalpanel-matches.csv").open() as f:
    rows = list(csv.DictReader(f))
for n in (9,11,15):
    pairs = [(int(r["sample48"])-20*fs,int(r["sample192_at48"])-20*fs)
             for r in rows if int(r["first"])==n]
    for shift in (0,1440):
        print(n,shift,"rotations",len(pairs)-1)
        rotations(audio[n][1],audio[n+1][1],pairs,shift)
print("sensitivity after removing loudest matched 48 kHz peak")
for n in (9,11,15):
    pairs = [(int(r["sample48"])-20*fs,int(r["sample192_at48"])-20*fs)
             for r in rows if int(r["first"])==n]
    first = audio[n][1]
    times = np.array([i for i,j in pairs])
    gaps = np.diff(times)
    sizes = [len(g) for g in np.split(times,np.flatnonzero(gaps>fs)+1)]
    print(n,"group sizes",sizes,"median_gap_s",round(float(np.median(gaps)/fs),5))
    i = np.argmax(abs(first[times]))
    print(n,"removed sample",int(times[i])+20*fs)
    del pairs[i]
    rotations(first,audio[n+1][1],pairs,0)
