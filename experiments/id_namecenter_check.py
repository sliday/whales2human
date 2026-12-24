"""Cross-check refined windows using byte splicing and direct lag dot products."""
from collections import defaultdict
from pathlib import Path
import csv
import sys
import wave
import numpy as np
from scipy.signal import butter,sosfiltfilt

here = Path(__file__).parent
root,ap = map(Path,sys.argv[1:])


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


shifts = defaultdict(dict)
for r in read(ap):
    shifts[r['component']][r['clip']] = int(r['offset'])
sos = butter(4,(3000/22050,20000/22050),btype='bandpass',output='sos')
cuts = defaultdict(list)
for r in read(here/'id-namecenter-marks.csv'):
    c,s = r['component'],int(r['second'])
    out = bytearray()
    for i,offset in sorted(shifts[c].items(),key=lambda x:x[1]):
        with wave.open(str(root/'S07'/(i+'.wav'))) as f:
            pcm = f.readframes(f.getnframes())
        a = 2*(offset-min(shifts[c].values()))
        out[a:a+len(pcm)] = pcm
    y = np.frombuffer(out,'<i2').astype(float)
    start,stop = s*44100-882,(s+1)*44100+882
    x = np.pad(y[max(0,start):stop],(max(0,-start),max(0,stop-len(y))),mode='reflect')
    z = abs(sosfiltfilt(sos,x))[882:-882]
    center = int(r['ref'])
    idx = max(range(center-88,center+89),key=lambda j:z[j])
    assert idx-center==int(r['delta'])
    t = idx+s*44100
    cut = y[t-88:t+353]
    cuts[c,s,r['group']].append(cut-cut.mean())
for r in read(here/'id-namecenter-decisions.csv'):
    for j in ('0','1'):
        pair = cuts[r['component'],int(r['second']),j]
        curves = [[abs(x[:-i]@x[i:])/(x@x) for i in range(89,221)] for x in pair]
        assert int(r['lag'+j])==np.mean(curves,axis=0).argmax()+89
        rms = np.mean([np.linalg.norm(x)/21/32768 for x in pair])
        assert abs(float(r['rms'+j])-rms)<1e-12
print('Verified all local shifts, lags and RMS levels')
