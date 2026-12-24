"""Rebuild full-grid ranks by repeated maxima and scalar anchor lookup."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


meta = {r['clip']:r['label'] for r in read(here/'id-pooledlag-features.csv')}
data = read(sys.argv[2])
freq = Counter(r['window'] for r in data)
spans = defaultdict(dict)
marks = defaultdict(list)
for r in data:
    c,i = r['component'],r['clip']
    offset = int(r['offset'])
    spans[c][i] = offset
    marks[c].append((offset+int(r['local']),meta[i],freq[r['window']]))
grid = {(r['component'],int(r['second'])):r for r in read(here/'id-namedaypool-decisions.csv')}
ranks = {(r['component'],int(r['second'])):list(map(int,r['picks'].split()))
         for r in read(here/'id-namedaypool-peaks.csv')}
sos = butter(4,[3000/22050,20000/22050],btype='bandpass',output='sos')
for c,pool in marks.items():
    origin = min(spans[c].values())
    audio = {i:sf.read(root/'S07'/(i+'.wav'))[0] for i in spans[c]}
    size = max(len(x)+spans[c][i]-origin for i,x in audio.items())
    y = np.full(size,np.nan)
    for i,x in audio.items():
        begin = spans[c][i]-origin
        y[begin:begin+len(x)] = x
    assert np.isfinite(y).all()
    y = np.pad(y,882,mode='reflect')
    pool.sort()
    for s in range(size//44100):
        r = grid.pop((c,s))
        z = abs(sosfiltfilt(sos,y[s*44100:(s+1)*44100+1764]))
        cand = find_peaks(z)[0]
        cand = cand[(cand>=882)&(cand<44982)]
        labels = []
        for pos in ranks[c,s]:
            v = cand[np.argmax(z[cand])]
            assert v-882==pos
            cand = cand[abs(cand-v)>441]
            u = origin+s*44100+pos
            near = sorted((abs(t-u),i) for i,(t,n,w) in enumerate(pool)
                          if (t-origin)//44100==s and abs(t-u)<=88)
            label = '-'
            if near:
                _,j = near[0]
                t,name,count = pool[j]
                valid = count==1 and (not j or t-pool[j-1][0]>441) and (j+1==len(pool) or pool[j+1][0]-t>441)
                label = name if valid else 'x'
                if len(near)>1 and near[0][0]==near[1][0]:
                    label = '?'
            labels.append(label)
        assert labels==r['assignment'].split()
        for k in (4,13):
            names = r['names'].split()
            hit = len(names)==2 and all(labels[:k].count(n)>=2 for n in names)
            assert int(r[f'joint{k}'])==hit
            if k==4:
                assert (r['label']=='exact')==(hit and labels[0]==labels[1])
assert not grid
print('Verified all native ranks and labels')
