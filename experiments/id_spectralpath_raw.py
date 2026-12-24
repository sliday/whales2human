"""Rebuild six-band spectral changes using the #1399 aligned click anchors."""
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.argv = [str(here/'id_pulse.py'),sys.argv[1],str(here/'id_waveform.py')]
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(sys.argv[0])

freq = np.fft.rfftfreq(88,1/44100)
edges = np.arange(2000,20001,3000)
taper = np.hanning(88)


def profile(audio, k):
    wave = audio[k-44:k+44]*taper
    power = abs(np.fft.rfft(wave))**2
    bands = np.histogram(freq,bins=edges,weights=power)[0]
    if bands.sum():
        bands /= bands.sum()
    return np.log(bands+1e-12)


def change(x):
    return x[-2:].mean(axis=0)-x[:2].mean(axis=0)


with (here/'id-pooledlag-features.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['label'] in ('5560','5561')
            and r['day'] in ('2005-01-23','2005-02-03','2005-02-17')]
assert len(rows)==102
with (here/'id-spectralpath-features.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['clip',*[k+str(j) for k in 'dme' for j in range(6)]])
    for r in rows:
        i = int(r['clip'])
        x = p['g']['audio'][i]
        ks = list(p['peaks'](i))
        assert len(ks)>=4 and min(np.diff(ks))>0
        v = np.array([profile(x,k) for k in ks])
        early = np.array([profile(x,k-1323) for k in ks])
        med = np.median(v,axis=0)
        assert np.allclose(med,p['g']['spectrum'](i),rtol=0,atol=1e-12)
        out.writerow([i,*change(v),*med,*change(early)])
