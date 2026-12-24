"""Post-score test of whether the two earlier openings need to be local."""
from collections import Counter,defaultdict
from decimal import Decimal as D
from math import log
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

core = run_path(str(Path(__file__).with_name('run.py')))
fit,dev,later = (core[k] for k in ('fit','dev','later'))
samples = []
streams = {}
for info in core['read'](Path(sys.argv[1])):
    samples.extend(core['build'](info,D(0)))
    streams.update(info[4])


def distant(case):
    group = streams[case.group[:3]]
    role = case.group[-1]
    times = {i:t for t,i,_,_ in group}
    start = times[case.lines[0]]
    candidates = [(i,log(sum(g))) for t,i,r,g in group if r==role and
                  start-30<=t<start and min(g)>=D('.01') and sum(g)<=D('.8')
                  and t+sum(g)<=start]
    early = times[case.lines[2]]-min(t for t,_,r,_ in group if r>1)<30
    if len(candidates)<2:
        return [np.nan,np.nan],early
    (i,a),(j,b) = candidates[-2:]
    assert not set(case.lines).intersection([i,j])
    return [(a+b)/2,abs(b-a)],early


def robust(x,y,w,z):
    mu = np.average(x,axis=0,weights=w)
    sd = np.sqrt(np.average((x-mu)**2,axis=0,weights=w))
    sd[sd<1e-9] = 1.
    X = np.column_stack([np.ones(len(x)),(x-mu)/sd])
    Z = np.column_stack([np.ones(len(z)),(z-mu)/sd])
    reg = np.eye(X.shape[1])
    reg[0,0] = 0.
    weights = w
    for i in range(11):
        h = X.T*weights
        b = np.linalg.solve(h@X+reg,h@y)
        weights = w*.05/np.maximum(.05,abs(X@b-y))
    return Z@b


def evaluate(rows,label):
    x = np.array([r.x for r in rows])
    y = np.array([r.y for r in rows])
    freq = Counter(r.day for r in rows)
    pairs,early = zip(*map(distant,rows))
    far = x[:,:25].copy()
    far[:,23:] = pairs
    valid = np.isfinite(far[:,23])
    early = np.array(early)
    groups = defaultdict(list)
    for j,r in enumerate(rows):
        groups[r.group].append(j)
    draw = np.random.default_rng(2304).random((999,len(groups)))
    shifted = np.empty((999,len(rows)),int)
    centers = x[:,:25].copy()
    for j,k in enumerate(sorted(groups)):
        ix = np.array(groups[k])
        n = len(ix)
        centers[ix,23:] = centers[ix,23:].mean(0)
        offsets = (n*draw[:,j]).astype(int)
        shifted[:,ix] = ix[(np.arange(n)[None,:]-offsets[:,None])%n]
    a,b = x[:,23]-x[:,25]/2,x[:,23]+x[:,25]/2
    models = [x[:,:21],x[:,:23],x[:,:25],x[:,:24],x[:,[*range(23),24]],
              np.column_stack([x[:,:23],a,b]),centers,
              x[:,[*range(14),*range(17,23)]],x[:,[*range(14),*range(17,25)]]]
    daily = {}
    null = {}
    errors = np.zeros((len(x),12))
    for d in sorted(freq):
        tr = np.array([i for i,r in enumerate(rows) if r.group[0] in dev and abs((r.day-d).days)>1])
        te = np.array([i for i,r in enumerate(rows) if r.day==d])
        w = np.array([1/freq[rows[i].day] for i in tr])
        ps = [fit(m[tr],y[tr],w,m[te]) for m in models]
        ps.extend(robust(m[tr],y[tr],w,m[te]) for m in models[1:3])
        ps.append(fit(x[tr,:25],y[tr],w,far[te]))
        errors[te] = abs(np.column_stack(ps)-y[te,None])
        daily[d] = errors[te,:11].mean(0)
        print('date',label,d,len(te),*daily[d])
        if label=='all':
            null[d] = []
            z = x[:,:25].copy()
            for shift in shifted:
                z[:,23:] = x[shift,23:25]
                pred = fit(z[tr],y[tr],w,z[te])
                null[d].append(abs(pred-y[te]).mean())
    for panel,tags in [('dev',dev),('later',later)]:
        inside = np.array([r.group[0] in tags for r in rows])
        days = sorted({r.day for i,r in enumerate(rows) if inside[i]})
        a = np.array([daily[d] for d in days])
        print('average',label,panel,*a.mean(0))
        if label=='all':
            scores = np.mean([null[d] for d in days],0)
            print('null',panel,sum(scores>a[:,2].mean()),*np.quantile(scores,[.025,.5,.975]))
        masks = [('matched',valid),('early',early),('later',~early)]
        masks.extend(('unit-'+u,np.array([r.unit==u for r in rows])) for u in sorted(set(r.unit for r in rows)))
        for key,mask in masks:
            ix = np.flatnonzero(mask & inside)
            if not len(ix):
                continue
            bydate = defaultdict(list)
            for i in ix:
                bydate[rows[i].day].append(errors[i,[1,2,11] if key=='matched' else [1,2]])
            out = np.array([np.mean(v,0) for v in bydate.values()])
            print('subset',label,panel,key,len(ix),len(out),*out.mean(0),sum(out[:,1]<out[:,-1] if key=='matched' else out[:,1]<out[:,0]))


evaluate(samples,'all')
evaluate([r for r in samples if r.group[0]!='061b'],'omit061')
