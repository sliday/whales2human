"""Constructed collisions on a fixed stereo pool. No audio is exported."""
from pathlib import Path
import sys
import csv
import hashlib
import itertools
import numpy as np
from scipy.io.wavfile import read

root = Path(sys.argv[1])
waves = sorted(root.glob('*.wav'))
listing = ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
                  for p in waves + sorted(root.glob('*_selections.txt')))
assert hashlib.sha256(listing.encode()).hexdigest() == '8b603dbe7e3c7debd6acd6f8a047ba6da3f2b6a35df81c95e58bd1e2d7a18b04'


def feature(path):
    rate, audio = read(path)
    if rate != 48000 or audio.ndim != 2 or audio.shape[1] != 2:
        return
    with (root / (path.stem+'_selections.txt')).open() as f:
        times = [float(r['End Time (s)'])-.010 for r in csv.DictReader(f, delimiter='\t')]
    a, b = [round(rate*t) for t in (min(times), max(times))]
    if a < 192 or b+192 > len(audio) or b-a < 384:
        return
    clips = []
    for j in (a,b):
        x = audio[j-192:j+192] * np.hanning(384)[:,None]
        if not np.linalg.norm(x):
            return
        clips.append(x/np.linalg.norm(x))
    u = np.fft.rfft(clips[0],axis=0)
    energy = np.sum(abs(u)**2,axis=1)
    cov = u[:,:,None]*u[:,None,:].conj()/np.where(energy,energy,1)[:,None,None]
    return cov + .05*np.eye(2), clips[1]


def loss(first, second, polarity):
    a, x = first
    b, y = second
    y = y*polarity
    mixture = x+y
    w = a@np.linalg.inv(a+b)
    z = (w@np.fft.rfft(mixture,axis=0)[:,:,None])[:,:,0]
    est = np.fft.irfft(z,axis=0)
    return [np.sum((p-x)**2 + (mixture-p-y)**2)/2
            for p in (est, mixture/2, mixture-est)]


data = {w.stem: pair for w in waves if (pair:=feature(w)) is not None}
print('kept',len(data),'of',len(waves),'excluded',[w.stem for w in waves if w.stem not in data])
for polarity in (1,-1):
    print('polarity',polarity,'pairs, spatial, half, swapped, wins over half')
    tests = {(i,j):loss(data[i],data[j],polarity) for i,j in itertools.combinations(data,2)}
    for key in ['none',*data]:
        r = np.array([v for ij,v in tests.items() if key not in ij])
        if len(r):
            print('omit',key,len(r),*np.mean(r,axis=0).round(6),sum(r[:,0]<r[:,1]))
    ij = max(tests,key=lambda k:tests[k][0]-tests[k][1])
    print('worst relative pair',*ij,*np.round(tests[ij],6))
