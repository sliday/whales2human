"""One-day gallery, disjoint training identities and dates, independent candidate decisions."""
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning

here = Path(__file__).parent.resolve()
with (here/'id-pooledlag-features.csv').open() as f:
    rows = list(csv.reader(f))[1:]
clip,day,y,kind,clean = np.array(rows)[:,:5].T
x = np.array(rows)[:,5:].astype(float)
assert x.shape==(231,70)


def distance(v):
    centered = v-v.mean(1,keepdims=True)
    norm = np.linalg.norm(centered,axis=1,keepdims=True)
    unit = centered/np.where(norm==0,1,norm)
    return 1-np.clip(unit@unit.T,-1,1)


original = abs(x[:,None,:40]-x[None,:,:40])
compact = np.stack([np.log1p(original[:,:,39]),distance(x[:,9:39]),distance(x[:,40:])],axis=2)
models = dict(pooled=compact,original=original,lag=compact[:,:,:1],profiles=compact[:,:,1:])


def training(mask):
    a,b = np.triu_indices(len(y),1)
    ok = mask[a]&mask[b]&(day[a]!=day[b])
    a,b = a[ok],b[ok]
    same = y[a]==y[b]
    if len(set(same))<2:
        return None
    cells = [tuple(sorted(pair)) for pair in zip(y[a],y[b])]
    sizes = Counter(cells)
    groups = Counter(i==j for i,j in sizes)
    weights = np.array([mask.sum()/(2*groups[s]*sizes[g]) for s,g in zip(same,cells)])
    return a,b,same,weights


def score(features,fit,gallery,test,ids):
    a,b,same,w = fit
    z = features[a,b]
    mu = np.average(z,axis=0,weights=w)
    sd = np.sqrt(np.average((z-mu)**2,axis=0,weights=w))
    constant = np.ptp(z,axis=0)==0
    sd[constant] = 1
    def scale(u):
        out = (u-mu)/sd
        out[:,constant] = 0
        return out
    model = LogisticRegression(solver='lbfgs',max_iter=2000,C=1,tol=1e-9)
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning)
        model.fit(scale(z),same,sample_weight=w)
    values = features[np.ix_(test,gallery)].reshape(-1,len(mu))
    prob = model.predict_proba(scale(values))[:,1].reshape(len(test),len(gallery))
    return np.column_stack([prob[:,y[gallery]==name].mean(1) for name in ids])


def summarize(values,dates,lab):
    for drop in [None]+sorted(set(v[0] for v in values)):
        keep = [(names,v) for names,v in values if names!=drop]
        if not keep:
            continue
        pairs = sorted(set(names for names,_ in keep))
        avg = np.mean([np.mean([v for names,v in keep if names==p],axis=0) for p in pairs],axis=0)
        print('summary',dates,lab,drop or 'all',len(pairs),len(keep),*np.round(avg,6))


def run(tag,prior,matched,remove,writer):
    allow = clean=='1' if remove else np.ones(len(y),bool)
    stats = {k:[] for k in [*models,'direct']}
    for ids in combinations(sorted(set(y)),2):
        names = '/'.join(ids)
        both = np.isin(y,ids)
        support = allow & ((kind=='1+1+3') if matched else True)
        dates = sorted(set.intersection(*(set(day[support&(y==k)]) for k in ids)))
        for d,e in combinations(dates,2):
            tr = allow & ~both & (day!=d) & (day!=e)
            if prior:
                tr &= day<e
            fit = training(tr)
            if fit is None:
                print('unsupported',tag,names,d,e)
                continue
            g = np.flatnonzero(both&support&(day==d))
            t = np.flatnonzero(both&support&(day==e))
            assert not set(y[tr])&set(ids) and not set(day[tr])&{d,e}
            preds = {k:score(v,fit,g,t,ids) for k,v in models.items()}
            centers = [np.median(x[g[y[g]==k],39]) for k in ids]
            preds['direct'] = -abs(x[t,39,None]-centers)
            for method,prob in preds.items():
                parts = []
                for j,k in enumerate(ids):
                    select = t[y[t]==k]
                    a,b = prob[y[t]==k][:,[j,1-j]].T
                    cut = -4.41 if method=='direct' else .80
                    yes,no = a>=cut,b>=cut
                    forced = (a>b)+.5*(a==b)
                    parts.append(np.array([yes,no,yes&no,~yes&~no,yes&~no,no&~yes,forced]).mean(1))
                    for i,u,v in zip(select,a,b):
                        writer.writerow([tag,method,names,d,e,clip[i],k,len(g),round(u,9),round(v,9),int(u>=cut),int(v>=cut)])
                result = np.mean(parts,axis=0)
                stats[method].append((names,result))
                print('fold',tag,method,names,d,e,tr.sum(),len(g),len(t),*np.round(result,6))
    for k,values in stats.items():
        summarize(values,tag,k)


if __name__=='__main__':
    print('metrics true false double neither true_only wrong_only forced')
    with (here/'id-pooledlag-decisions.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('panel method ids enroll test clip true gallery_n own_score other_score own_accepted other_accepted'.split())
        for prior in (False,True):
            for name,matched,remove in [('all',False,False),('same',True,False),('clean',True,True)]:
                run(('past-' if prior else '')+name,prior,matched,remove,writer)
