"""Rebuild split-view costs to all four training groups from S01/S07."""
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import runpy
import sys

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_cepstrum import cepstrum

sys.argv = [str(here/'id_pulse.py'),sys.argv[1],str(here/'id_waveform.py')]
with redirect_stdout(io.StringIO()):
    p = runpy.run_path(sys.argv[0])

with (here/'id-pooledlag-features.csv').open() as f:
    rows = list(csv.DictReader(f))
keys = ['x'+str(i) for i in range(9,40)] + ['c'+str(i) for i in range(30)]
full = np.array([[float(r[k]) for k in keys] for r in rows])


def extract(i):
    x = p['g']['audio'][i]
    anchors = list(p['peaks'](i))
    if np.min(np.diff(anchors)) < 441:
        print("Check spacing",i,anchors)
    segments = [x[k-88:k+353] for k in anchors]
    ac = np.array([p['curve'](w) for w in segments])
    cep = np.array([cepstrum(w)[p['lags']] for w in segments])

    def features(indices):
        a,b = ac[indices].mean(0),cep[indices].mean(0)
        return np.r_[np.maximum.reduceat(a,p['starts']),p['lags'][a.argmax()],
                     np.maximum.reduceat(b,p['starts'])]

    n = len(anchors)//2
    keep = np.r_[0:n,len(anchors)-n:len(anchors)]
    assert np.min(np.diff(np.array(anchors)[keep])) >= 441
    return len(anchors),features(slice(None)),[features(k) for k in
            (keep[:n],keep[n:],keep[::2],keep[1::2])]


def unit(x):
    y = x-x.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(y,axis=1,keepdims=True)
    return y/np.where(norm==0,1,norm)


def costs(x,y):
    out = np.log1p(abs(x[:,30,None]-y[:,30]))
    for s in (slice(30),slice(31,None)):
        out += 1-np.clip(unit(x[:,s])@unit(y[:,s]).T,-1,1)
    return out


names = ('5560','5561','5703','5727')
with (here/'id-crosswindow-costs.csv').open('w') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['clip','clicks','panel','view',*names])
    for j,r in enumerate(rows):
        clicks,whole,parts = extract(int(r['clip']))
        np.testing.assert_allclose(whole,full[j],atol=1e-12,rtol=0)
        if r['day']=='2005-01-23':
            continue
        d = costs(np.array(parts),full)
        for panel in ('all','clean'):
            if panel=='clean' and r['clean']=='0':
                continue
            groups = [[i for i,v in enumerate(rows) if v['day']=='2005-01-23'
                       and v['label']==k and (panel=='all' or v['clean']=='1')] for k in names]
            scores = np.stack([np.median(d[:,g],axis=1) for g in groups],axis=1)
            for view,s in zip(('first','last','odd','even'),scores):
                w.writerow([r['clip'],clicks,panel,view,*s])
