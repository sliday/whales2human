"""Verify T-2259 picks by masking and Brier totals from independent fits."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt
from scipy.optimize import minimize
from scipy.special import expit
import soundfile as sf

root,table = map(Path,sys.argv[1:])
here = Path(__file__).parent.resolve()


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


if sha256(table.read_bytes()).hexdigest()!='8abe0479ebacd650bde3ce01fa6d8971b8360dcd8298b067c5c771c8a190157e':
    raise ValueError(table)
train = read(table)
data = read(here/'id-eighthtag-decisions.csv')
hashes = {name:h for h,name in (line.split(maxsplit=1) for line in
          (here/'stereo-caller-label.sha256').read_text().splitlines() if line.strip())}
for r in data:
    name = 'S07/'+r['clip']+'.wav'
    path = root/name
    if sha256(path.read_bytes()).hexdigest()!=hashes[name]:
        raise ValueError(name)
    x,fs = sf.read(path)
    t = np.array(list(map(int,r['frames'].split())))
    lo = min(t)-min(t)%6000-5400
    hi = max(t)+(-max(t))%6000+5400
    assert (lo,hi)==(int(r['lo']),int(r['hi']))
    y = abs(sosfiltfilt(butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos'),
                         x[lo:hi+1,int(r['channel'])-1]))
    ok = np.zeros(len(y),bool)
    ok[find_peaks(y)[0]] = True
    ok[:2400] = ok[-2400:] = False
    picks = []
    for _ in range(8):
        assert ok.any()
        i = np.argmax(np.where(ok,y,-np.inf))
        picks.append(i)
        ok[i-1200:i+1201] = False
    assert np.array_equal(np.array(picks)+lo,list(map(int,r['picks'].split())))
    assert int(r['complete'])==np.all(abs(np.sort(picks[:7])+lo-t)<=240)
    assert abs(float(r['gap'])-(np.log(y[picks[-2]])-np.log(y[picks[-1]])))<1e-10
    assert np.isclose(y[picks[-2]]/np.quantile(y,.5),float(r['ratio']),rtol=1e-12)

for panel in ('Remote','S04'):
    subset = [r for r in train if r['panel']==panel]
    y = np.array([int(r['complete']) for r in subset])
    for key,features in [('base',['ratio']),('aug',['ratio','gap']),('gap_only',['gap'])]:
        x = np.array([[float(r[k]) for k in features] for r in subset])
        test = np.array([[float(r[k]) for k in features] for r in data])
        z = np.column_stack((np.ones(len(x)),(x-x.mean(0))/x.std(0)))
        def obj(b):
            p = z@b
            return (np.logaddexp(0,p)-y*p).sum()+b[1:]@b[1:]/2,z.T@(expit(p)-y)+np.r_[0,b[1:]]
        fit = minimize(obj,np.zeros(z.shape[1]),method='BFGS',jac=True,tol=1e-10)
        assert np.linalg.norm(fit.jac)<1e-6
        b = fit.x
        pred = expit(b[0]+((test-x.mean(0))/x.std(0))@b[1:])
        assert np.max(abs(pred-[float(r[panel+'_'+key]) for r in data]))<1e-7
        for r,v in zip(data,pred):
            r[panel+'_'+key] = v
            r[panel+'_prior'] = y.mean()
for s in read(here/'id-eighthtag-summary.csv'):
    def selected(r):
        part = s['subset']
        return r['channel']==s['channel'] and (part=='all' or part=='rows_'+r['tracks'] or
                part=='cluster_'+r['cluster'] or (part.startswith('drop_') and part!='drop_'+r['cluster']))
    batch = [r for r in data if selected(r)]
    assert int(s['n'])==len(batch)
    for k in ('prior','base','aug','gap_only'):
        assert abs(float(s[k])-sum((r[s['train']+'_'+k]-int(r['complete']))**2 for r in batch)/len(batch))<1e-7
print('Verified all 134 peak sets, both sources and all Brier totals.')
