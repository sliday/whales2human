"""Inject offline peaks and measure the cost of a fixed distance gate."""
from collections import Counter
import csv
from pathlib import Path
import runpy

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

here = Path(__file__).resolve().parent
main = runpy.run_path(str(here/'id_partialstream.py'))


class Probe:
    def __init__(self):
        self.rows = []

    @staticmethod
    def detect(audio,fs,rows):
        sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
        z = sosfiltfilt(sos,audio)
        threshold = 8*np.median(abs(z-np.median(z)))/.67448975
        peak = find_peaks(abs(z),height=threshold,distance=fs//20)[0]
        marks = sorted(t for row in rows for t in row)
        return peak[np.searchsorted(marks,peak-fs//100)==
                    np.searchsorted(marks,peak+fs//100,side='right')]

    def score(self,r,times,x,peaks,audio,fs):
        extra = peaks[(peaks>times[3])&(peaks<=times[3]+round(.6*fs))]
        cuts = extra[:,None]+np.arange(-round(.002*fs),round(.008*fs))
        z = np.vstack([x,audio[cuts]])
        v = main['spectrum'](z-z.mean(1,keepdims=True))
        prefix = np.array(list(r['prefix']))
        pairs = np.stack([v[:4][prefix==c] for c in 'AB'])
        radius = np.linalg.norm(pairs[:,0]-pairs[:,1],axis=1)
        dist = np.linalg.norm(v[4:,None,:]-pairs.mean(1),axis=2)
        forced = main['closer'](dist)
        gated = ''.join(c if row[i]<=radius[i] else '-'
                        for c,row,i in zip(forced,dist,dist.argmin(1)))
        n = len(r['truth'])
        assert forced[:n]==r['spectrum']
        self.rows.append(dict(panel=r['panel'],trial=r['trial'],group=r['group'],
                              kind=r['kind'],truth=r['truth'],forced=forced[:n],
                              gated=gated[:n],extra_forced=forced[n:],extra_gated=gated[n:]))

    def report(self):
        for key in ('forced','gated'):
            c = Counter()
            for r in self.rows:
                pred = r[key]
                extra = r['extra_'+key]
                c['extra_peaks'] += len(extra)
                c['with_extra'] += bool(extra)
                c['extra_assigned'] += len(extra)-extra.count('-')
                for t,p in zip(r['truth'],pred):
                    if t=='X':
                        c['third_assigned'] += p!='-'
                    else:
                        c['correct'] += t==p
                        c['wrong'] += p not in (t,'-')
                        c['miss'] += p=='-'
                if r['kind']=='one':
                    missing = 'A' if 'A' not in r['truth'] else 'B'
                    c['before'] += missing in pred
                    c['after'] += missing in pred+extra
                if r['kind']=='empty':
                    c['empty_assigned'] += len(extra)-extra.count('-')
            print(key,dict(c))


rows = []
for remote in (True,False):
    probe = Probe()
    main['collect'](remote,probe)
    probe.report()
    rows.extend(probe.rows)
with (here/'id-partialstream-control.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
