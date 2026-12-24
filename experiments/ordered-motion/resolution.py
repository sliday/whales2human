"""Post-score design sensitivity. Fixed-feature ridge, many synthetic outcomes."""
from collections import Counter
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

core = run_path(str(Path(__file__).with_name('run.py')))
rows = [r for info in core['read'](Path(sys.argv[1])) for r in core['build'](info,D(0))]
dev = core['dev']
dates = sorted({r.day for r in rows})
day = np.array([dates.index(r.day) for r in rows])
x = np.array([r.x for r in rows])
y = np.array([r.y for r in rows])
n = len(x)
g = sorted({r.group for r in rows})
order = np.random.default_rng(2303).random((999,len(g)))
orient = np.where(order<.5,-1.,1.)[:,[g.index(r.group) for r in rows]].T
freq = np.bincount(day)
assert len(dates)==14
taken = []
last = {}
for i in sorted(range(n),key=lambda i:(rows[i].day,rows[i].issue,rows[i].lines[2])):
    d,t = day[i],rows[i].issue
    if d not in last or t>last[d]+42:
        taken.append(i)
        last[d] = t
support = np.bincount(day[taken])
print('disjoint',support)
core['evaluate']([rows[i] for i in sorted(taken)],'only-disjoint')
core['evaluate']([r for i,r in enumerate(rows) if support[day[i]]>=5],'floor')


def fold(d,drop=-1):
    test = np.flatnonzero(day==d)
    train = np.flatnonzero([r.group[0] in dev and abs((r.day-dates[d]).days)>1
                            and day[i]!=drop for i,r in enumerate(rows)])
    return train,test,1/freq[day[train]]


@lru_cache(None)
def operator(d,width,drop=-1):
    tr,te,w = fold(d,drop)
    a = x[:, :width]
    mu = np.average(a[tr],0,w)
    sd = np.sqrt(np.average((a[tr]-mu)**2,0,w))
    sd[sd<1e-9] = 1.
    Z = np.column_stack([np.ones(n),(a-mu)/sd])
    reg = np.eye(width+1)
    reg[0,0] = 0
    A = Z[tr].T*w
    H = np.linalg.solve(A@Z[tr]+reg,A)
    return tr,te,Z,H


def predict(Y,width,drop=-1,check=False):
    p = np.zeros_like(Y)
    reverse = np.zeros_like(Y)
    slopes = {}
    for d in range(len(dates)):
        if d==drop:
            continue
        tr,te,Z,H = operator(d,width,drop)
        b = H@Y[tr]
        p[te] = Z[te]@b
        if width==26:
            slopes[tuple(tr)] = b[-1]
            sd = np.sqrt(np.average((x[tr,25]-np.average(x[tr,25],weights=1/freq[day[tr]]))**2,
                                     weights=1/freq[day[tr]]))
            reverse[te] = p[te]-2*x[te,25,None]*b[-1]/(sd if sd>=1e-9 else 1)
        if check:
            assert np.allclose(p[te,0],core['fit'](x[tr,:width],Y[tr,0],1/freq[day[tr]],x[te,:width]),atol=1e-11,rtol=0)
    return p,reverse,np.array(list(slopes.values()))


@lru_cache(None)
def extra_column(d):
    # Add each random signed contrast by a Schur complement to the same U fit.
    tr,te,Z,H = operator(d,25)
    w = 1/freq[day[tr]]
    raw = orient*x[:,25,None]
    mean = np.average(raw[tr],0,w)
    sd = np.sqrt(np.average((raw[tr]-mean)**2,0,w))
    sd[sd<1e-9] = 1
    col = (raw-mean)/sd
    resid = col-Z@(H@col[tr])
    gain = (resid[tr].T*w)/(1+(resid[tr]*col[tr]*w[:,None]).sum(0))[:,None]
    return gain,resid[te]


def by_date(a):
    return np.array([a[day==d].mean(0) for d in range(len(dates))])


def both_positive(values,drop=-1):
    return np.logical_and.reduce([values[[i for i in group if i!=drop]].mean(0)>0
                                  for group in (range(7),range(7,14))])


def random_gates(Y,U,actual,check):
    wins = np.zeros((2,Y.shape[1]),int)
    for side in range(2):
        losses = np.zeros((999,Y.shape[1]))
        for d in range(7*side,7*side+7):
            tr,te,_,_ = operator(d,25)
            G,R = extra_column(d)
            b = G@Y[tr]
            base = U[te]-Y[te]
            if check:
                for j in (0,499,998):
                    z = x[:,:26].copy()
                    z[:,25] *= orient[:,j]
                    ref = core['fit'](z[tr],Y[tr,0],1/freq[day[tr]],z[te])
                    np.testing.assert_allclose(ref,U[te,0]+R[:,j]*b[j,0],atol=1e-11,rtol=0)
            for j in range(0,len(te),16):
                v = R[j:j+16,:,None]*b
                v += base[j:j+16,None,:]
                losses += np.abs(v,out=v).sum(0)/len(te)
        wins[side] = (losses/7>actual[side*7:side*7+7].mean(0)).sum(0)
    if check:
        print('real swap check',*wins[:,0])
        assert tuple(wins[:,0])==(669,478)
    return (wins>=950).all(0)


def gates(Y,check=False):
    U = predict(Y,25,check=check)[0]
    O,R,slopes = predict(Y,26,check=check)
    loss = by_date(abs(O-Y))
    delta = by_date(abs(U-Y))-loss
    simple = both_positive(delta) & ((delta[:7]>0).sum(0)>=4) & ((delta[7:]>0).sum(0)>=4)
    good = simple & ((slopes>0).sum(0)>len(slopes)/2)
    for comp in [R,np.zeros_like(Y),predict(Y,17)[0],predict(Y,23)[0]]:
        good &= both_positive(by_date(abs(comp-Y))-loss)
    for drop in range(14):
        if not good.any() and not check:
            break
        u = predict(Y,25,drop,check)[0]
        o = predict(Y,26,drop,check)[0]
        good &= both_positive(by_date(abs(u-Y)-abs(o-Y)),drop)
    if check:
        random_gates(Y,U,loss,True)
    keep = np.flatnonzero(good)
    partial = len(keep)
    for ix in np.array_split(keep,max(1,(len(keep)+63)//64)):
        if len(ix):
            good[ix] &= random_gates(Y[:,ix],U[:,ix],loss[:,ix],False)
    return sum(simple),partial,sum(good)


gates(y[:,None],True)
m = predict(y[:,None],25)[0]
for seed in (2305,2306):
    ids = [(r.group[0],int(r.issue//42)) if seed==2305 else r.day for r in rows]
    keys = sorted(set(ids))
    rand = np.random.default_rng(seed).random((2000,len(keys)))
    signs = np.where(rand<.5,-1.,1.)[:,[keys.index(k) for k in ids]].T
    null = m+signs*(y[:,None]-m)
    for beta in (0,.025,.05,.10,.20,.40):
        raw = null+beta*x[:,25,None]/np.log(2.)
        Y = np.maximum(-x[:,6,None],raw)
        print('sensitivity',seed,len(keys),beta,'clip',np.mean(Y!=raw),'passes',*gates(Y),flush=True)
