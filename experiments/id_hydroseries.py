"""Cross-recorder similarity between distinct time-linked transients."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt


here = Path(__file__).resolve().parent
fs = 48000
sos = butter(4,[3000,20000],fs=fs,btype="bandpass",output="sos")
offsets = {9:5,11:6,15:-304}
rng = np.random.default_rng(2154)
files = {}
for line in (here/"id-hydroseries-hashes.txt").read_text().splitlines():
    name,digest = line.split()
    path = Path(sys.argv[1])/name
    assert sha256(path.read_bytes()).hexdigest()==digest
    files[name[6:-4],int(name[3:5])] = path
assert len(files)==24


def read(path):
    rate,x = wavfile.read(path)
    z = x[20*rate:].astype(float)
    if rate!=fs:
        z = resample_poly(z,1,4)
    z = sosfiltfilt(sos,z)
    threshold = 8*np.median(np.abs(z-np.median(z)))/0.67448975
    idx = find_peaks(np.abs(z),height=threshold,distance=fs//20)[0]
    return z,idx[(idx>=96)&(idx+384<=len(z))]


def marks(a,b,offset):
    out = []
    for i in a[(a>=3*fs)&(a<32*fs)]:
        diff = abs(b-i-offset*48)
        if len(diff) and min(diff)<=144:
            out.append((i,b[np.argmin(diff)]))
    pairs = np.array(out)
    assert np.all(np.diff(pairs,axis=0)>=int(.04*fs))
    return np.split(pairs,np.flatnonzero(np.diff(pairs[:,0])>fs)+1)


def features(x,t):
    def extract(time):
        block = x[time[:,None]+np.arange(-96,384)]
        block -= block.mean(axis=1,keepdims=True)
        fft = np.abs(np.fft.rfft(np.hanning(480)*block,axis=1))[:,30:201]
        return fft/np.linalg.norm(fft,axis=1,keepdims=True),np.log(np.sqrt(np.mean(block**2,axis=1)))
    s,level = extract(t)
    return s,level,extract(t-1440)[0]


def wins(d):
    return (np.sign(d)+1)/2


def difference(m,order):
    i,j,k = order[...,:-2],order[...,1:-1],order[...,2:]
    return m[i,j]-m[i,k]


runs,triples = [],[]
for (stamp,n),file in sorted(files.items()):
    if n%2==0:
        continue
    a,ia = read(file)
    b,ib = read(files[stamp,n+1])
    groups = marks(ia,ib,offsets[n])
    print("time",stamp,"links",sum(map(len,groups)),"eligible",sum(len(g)>=3 for g in groups))
    for number,g in enumerate(groups):
        if len(g)<3:
            continue
        x,lx,bx = features(a,g[:,0])
        y,ly,by = features(b,g[:,1])
        order = np.arange(len(g))
        cosine = x@y.T
        level = -abs(lx[:,None]-ly)
        background = bx@by.T
        ds,dl,db,dr = (difference(m,order) for m in (cosine,level,background,cosine.T))
        selected = dl<=0
        shuffled = rng.permuted(np.tile(order,(4999,1)),axis=1)
        null = wins(difference(cosine,shuffled)).mean(axis=1)
        runs.append((stamp,len(ds),np.array([wins(ds).mean(),ds.mean(),wins(dl).mean(),
            wins(db).mean(),wins(ds[::3]).mean(),wins(dr).mean(),
            wins(ds[selected]).mean() if selected.any() else np.nan]),null))
        for t,values in enumerate(zip(ds,dl,db,dr)):
            triples.append((stamp,number,t,*(g[t:t+3].flatten()+20*fs),*values))

with (here/"id-hydroseries-triples.csv").open("w") as f:
    writer = csv.writer(f,lineterminator="\n")
    writer.writerow("stamp run index a_i b_i a_j b_j a_k b_k spectrum level background reverse".split())
    writer.writerows(triples)
assert len(runs)==40 and len(triples)==163


def summarize(group):
    average = np.mean([r[2] for r in group],axis=0)
    subset = [r[2][-1] for r in group if np.isfinite(r[2][-1])]
    if subset:
        average[-1] = np.mean(subset)
    return average,np.mean([r[3] for r in group],axis=0)


print("spectral mean_cosine_difference level background disjoint reverse level_against")
for date in ["20240512","20240613"]:
    entries = [r for r in runs if r[0].startswith(date)]
    windows = sorted(set(r[0] for r in entries))
    assert len(entries)>=10 and len(windows)>=3
    obs,null = [],[]
    for w in windows:
        group = [r for r in entries if r[0]==w]
        mean,permuted = summarize(group)
        obs.append(mean)
        null.append(permuted)
        print(w,len(group),sum(r[1] for r in group),*np.round(mean,6))
    result = np.nanmean(obs,axis=0)
    randomized = np.mean(null,axis=0)
    print(date,len(entries),sum(r[1] for r in entries),*np.round(result,6))
    print("tail",float((1+sum(randomized>=result[0]-1e-12))/5000))
    print("level_against runs triples",sum(np.isfinite(r[2][-1]) for r in entries),
          sum(t[0].startswith(date) and t[10]<=0 for t in triples))
    for j,w in enumerate(windows):
        print("drop",w,round(float(np.delete(obs,j,axis=0)[:,0].mean()),6))
