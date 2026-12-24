from __future__ import annotations
import argparse, hashlib, math, re
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.stats import rankdata

EXPECTED = {
 'sw14_106aprh10.mat','sw14_106bprh10.mat','sw14_114aprh10.mat','sw14_114bprh10.mat','sw14_119aprh10.mat','sw14_119bprh10.mat',
 'sw15_061bprh10.mat','sw15_078aprh10.mat','sw15_078bprh10.mat','sw15_078cprh10.mat','sw15_085aprh10.mat','sw15_090aprh10.mat',
 'sw15_090bprh10.mat','sw15_091aprh10.mat','sw15_091bprh10.mat','sw15_097aprh10.mat','sw15_100aprh10.mat','sw15_100bprh10.mat',
 'sw16_103aprh10.mat','sw16_115bprh10.mat','sw16_133aprh10.mat','sw16_134aprh13.mat'}

def checked_files(root: Path):
    manifest={}
    for line in (Path(__file__).with_name('inputs.sha256')).read_text().splitlines():
        m=re.fullmatch(r'([0-9a-f]{64})  S06/(.+)',line)
        if m: manifest[m.group(2)]=m.group(1)
    paths=sorted(root.glob('*.mat'))
    if {p.name for p in paths} != EXPECTED: raise ValueError(f'expected exactly 22 staged MAT files, found {len(paths)}')
    for p in paths:
        h=hashlib.sha256(p.read_bytes()).hexdigest()
        if manifest.get(p.name)!=h: raise ValueError(f'hash mismatch: {p.name}')
    return paths

def episodes(raw, fs):
    raw=np.asarray(raw,dtype=float).reshape(-1)
    d=median_filter(raw,size=5,mode='nearest')
    d[:2]=np.nan; d[-2:]=np.nan
    run=math.ceil(5*fs)
    low=np.isfinite(d)&(d<=10)
    edges=np.diff(np.r_[False,low,False].astype(np.int8))
    starts=np.flatnonzero(edges==1); ends=np.flatnonzero(edges==-1)
    surface=[(a,b) for a,b in zip(starts,ends) if b-a>=run]
    dives=[]
    for (prev_a,prev_b),(next_a,next_b) in zip(surface,surface[1:]):
        lo,hi=prev_b,next_a
        if lo>=hi or not np.isfinite(raw[prev_a:next_b]).all() or not np.isfinite(d[lo:hi]).all(): continue
        mx=float(np.max(d[lo:hi]))
        if mx>=200: dives.append(mx)
    return dives

def zrank(x):
    r=rankdata(x,method='average').astype(float)
    return (r-r.mean())/r.std(ddof=0)

def residualize(z):
    x=np.arange(len(z),dtype=float); x-=x.mean()
    q=z-(np.dot(z,x)/np.dot(x,x))*x
    # An exactly affine rank order can leave roundoff after the OLS fit.
    return np.zeros_like(q) if np.linalg.norm(q) <= 4*np.finfo(float).eps*np.linalg.norm(z) else q

def detrender(z):
    q=residualize(z)
    sd=q.std(ddof=0)
    return np.zeros_like(q) if sd == 0 else q/sd

def score(z,lag=1): return float(np.mean(z[:-lag]*z[lag:]))
def aggregate(series, lag=1, trend=False):
    bydate={}
    for key,z in series.items():
        v=detrender(z) if trend else z
        bydate.setdefault(key[:8],[]).append(score(v,lag))
    return {d:float(np.mean(v)) for d,v in bydate.items()}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('directory',type=Path); ap.add_argument('--details',action='store_true'); a=ap.parse_args()
    paths=checked_files(a.directory)
    rawseries={}; counts={}; rates={}
    for p in paths:
        data=loadmat(p,squeeze_me=True,variable_names=['p','fs'])
        fs=float(data['fs']); raw=np.asarray(data['p'],dtype=float)
        ds=episodes(raw,fs); ds=ds[1:]
        key=p.name[:8]
        if len(ds)>=4:
            rawseries[p.name]=zrank(ds); counts[p.name]=len(ds); rates[p.name]=fs
    dates=sorted({k[:8] for k in rawseries})
    print(f'ELIGIBILITY gate: {len(dates)} date codes / 14; {len(rawseries)} deployments with >=4 dives after first removal')
    if len(dates)<10:
        print('HOLD: fewer than 10 date codes; no score computed'); return
    for p in sorted(counts): print(f'eligible {p} dives={counts[p]} fs={rates[p]:g}')
    observed=aggregate(rawseries)
    obs=float(np.mean(list(observed.values())))
    rng=np.random.default_rng(20261223); null=np.empty(4999)
    z_by_date={k:rawseries[k] for k in rawseries}
    keys=list(rawseries)
    for b in range(4999):
        shuffled={k:rng.permutation(rawseries[k]) for k in keys}
        null[b]=np.mean(list(aggregate(shuffled).values()))
    pval=(1+int(np.count_nonzero(null>=obs)))/5000
    print(f'PRIMARY date-equal lag1={obs:.8f}; null_mean={null.mean():.8f}; null_ge={np.count_nonzero(null>=obs)}/4999; p={pval:.4f}; max={null.max():.8f}')
    for d,v in sorted(observed.items()): print(f'date {d}: lag1={v:.8f}')
    loo=[float(np.mean([v for k,v in observed.items() if k!=drop])) for drop in observed]
    print(f'leave-one-date-out range={min(loo):.8f}..{max(loo):.8f}')
    print(f'lag2 date-equal={np.mean(list(aggregate(rawseries,lag=2).values())):.8f}')
    tr=aggregate(rawseries,trend=True); obs_tr=float(np.mean(list(tr.values())))
    rng_tr=np.random.default_rng(20261223); null_tr=np.empty(4999)
    for b in range(4999):
        shuffled={k:rng_tr.permutation(v) for k,v in rawseries.items()}
        null_tr[b]=np.mean(list(aggregate(shuffled,trend=True).values()))
    ge_tr=int(np.count_nonzero(null_tr>=obs_tr))
    print(f'detrended lag1={obs_tr:.8f}; null_mean={null_tr.mean():.8f}; null_ge={ge_tr}/4999; p={(1+ge_tr)/5000:.4f}')
    plain_series={k:residualize(v) for k,v in rawseries.items()}
    plain=aggregate(plain_series); obs_plain=float(np.mean(list(plain.values())))
    rng_plain=np.random.default_rng(20261223); null_plain=np.empty(4999)
    for b in range(4999):
        shuffled={k:residualize(rng_plain.permutation(v)) for k,v in rawseries.items()}
        null_plain[b]=np.mean(list(aggregate(shuffled).values()))
    ge_plain=int(np.count_nonzero(null_plain>=obs_plain))
    print(f'plain residual lag1={obs_plain:.8f}; null_mean={null_plain.mean():.8f}; null_ge={ge_plain}/4999; p={(1+ge_plain)/5000:.4f}')
    no134={k:v for k,v in rawseries.items() if k[:8]!='sw16_134'}
    if len({k[:8] for k in no134})>=10: print(f'omit 134 lag1={np.mean(list(aggregate(no134).values())):.8f}')
if __name__=='__main__': main()
