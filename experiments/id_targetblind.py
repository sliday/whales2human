"""Simultaneous candidate-specific verification and a shared probe diagnostic."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import sys
import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
root = Path(sys.argv[1])
src = runpy.run_path(str(here/'id_targetblind_support.py'))
clip,day,y,read,rows,block = (src[k] for k in ('clip','day','y','read','rows','block'))
reference = read(root/'id-sharedmarks-decisions.csv','bfe28976c6532cd7b412650075b4bafe6e3ad0a9faf0a849a6e4d01624e99283')
ref = {(int(r['clip']),r['omit']):r['block_base'] for r in reference if '+' not in r['omit']}
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])


def fit(train,q,target):
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = (t[i]!=t[j])&(a[i]!=target)&(a[j]!=target)
    i,j = i[keep],j[keep]
    same = a[i]==a[j]
    # One unit per cross-date component pair within its label cell.
    # A component has exactly one date, so every endpoint product is complete.
    endpoints = list(zip(a,b))
    count = Counter(endpoints)
    size = np.array([count[k] for k in endpoints])
    mass = 1./(size[i]*size[j])
    code = np.unique(a,return_inverse=True)[1]
    cell = np.minimum(code[i],code[j])*len(z)+np.maximum(code[i],code[j])
    w = mass/np.bincount(cell,weights=mass)[cell]
    assert len(set(same))==2
    for s in (True,False):
        w[same==s] *= len(z)/(2*w[same==s].sum())
    d = abs(z[i]-z[j])
    mu = np.average(d,axis=0,weights=w)
    sd = np.sqrt(np.average((d-mu)**2,axis=0,weights=w))
    sd[np.ptp(d,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((d-mu)/sd,same,sample_weight=w)
    delta = abs(x[q,None,:]-z).reshape(-1,z.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:,1].reshape(len(q),len(z))
    return prob


def decide(train,prob):
    a,t,b = y[train],day[train],block[train]
    count = Counter(zip(a,b))
    size = np.array([count[k] for k in zip(a,b)])
    names = np.unique(a)
    scores = []
    for k in names:
        by_day = []
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by_day.append(np.average(prob[:,take],weights=1./size[take],axis=1))
        scores.append(np.mean(by_day,axis=0))
    ranked = np.array(scores).T
    return ranked


def select(values,names,clips,budget=None):
    names = np.array(names)
    second,top = np.sort(values,axis=1)[:,-2:].T
    passes = (values>=.8).sum(axis=1)
    winners = np.where(top>second,names[values.argmax(1)],'')
    fixed = np.where(top>=.8,winners,'')
    single = np.where(passes==1,fixed,'')
    if budget is None:
        budget = int((fixed!='').sum())
    order = sorted(np.flatnonzero(winners!=''),key=lambda i:(-top[i],clips[i]))
    if len(order)<budget:
        raise ValueError('Insufficient unique winners')
    if 0<budget<len(order) and top[order[budget-1]]==top[order[budget]]:
        print('quota boundary tie',budget)
    matched = np.full_like(winners,'')
    selected = order[:budget]
    matched[selected] = winners[selected]
    return passes,fixed,single,matched


def assemble():
    seen = set()
    for purge in (0,1):
        for d,omit,q,train,names,bad in src['folds'](purge):
            assert not bad and len(names)==4
            if purge:
                assert src['unmixed'][train].all() and src['unmixed'][q].all()
            shared = decide(train,fit(train,q,''))
            # Each cube slice uses the identical ordered gallery and held queries.
            cube = np.array([decide(train,fit(train,q,name)) for name in names])
            diagonal = np.column_stack([cube[j,:,j] for j in range(len(names))])
            passes,base,base_one,same = select(shared,names,clip[q])
            assert np.array_equal(base,same)
            m,fixed,one,matched = select(diagonal,names,clip[q],int((base!='').sum()))
            for i,j in enumerate(q):
                if not purge:
                    assert base[i]==ref[clip[j],omit]
                    seen.add((clip[j],omit))
                meta = dict(purge=purge,date=d,omit=omit,clip=clip[j],block=block[j],label=y[j])
                data.append(dict(**meta,base_n=passes[i],own_n=m[i],base=base[i],
                                 base_one=base_one[i],fixed=fixed[i],one=one[i],matched=matched[i]))
                for k,candidate in enumerate(names):
                    v = cube[:,i,k]
                    probes.append(dict(**meta,candidate=candidate,shared=shared[i,k],
                                       own=diagonal[i,k],spread=np.ptp(v),
                                       cross=int(v.min()<.8<=v.max()),
                                       **{'fit_'+a:v[names.index(a)] if a in names else ''
                                          for a in sorted(set(y))}))
    assert len(seen)==len(ref)==583


def report(scope,rows):
    known = [r for r in rows if r['label']!=r['omit']]
    missing = [r for r in rows if r['label']==r['omit']]
    for key in ('base','base_one','fixed','one','matched'):
        hits = sum(r[key]==r['label'] for r in known)
        wrong = sum(bool(r[key]) and r[key]!=r['label'] for r in known)
        false = sum(bool(r[key]) for r in missing)
        lost = sum(r['base']==r['label']!=r[key] for r in known)
        gained = sum(r['base']!=r['label']==r[key] for r in known)
        print(scope,key,len(known),hits,wrong,len(known)-hits-wrong,lost,gained,
              len(missing),false,len(missing)-false)


def diagnostics(rows,tests):
    for status in ('known','missing'):
        for method in ('base_n','own_n'):
            counts = Counter(r[method] for r in rows if (r['label']==r['omit'])==(status=='missing'))
            print('passes',status,method,*(counts[i] for i in range(5)))
    print('probe count mean_spread median_spread p90_spread straddles')
    v = [r['spread'] for r in tests]
    print('probe',len(v),*(f'{z:.6f}' for z in [np.mean(v),np.median(v),np.quantile(v,.9)]),
          sum(r['cross'] for r in tests))
    for k in sorted(set(y)):
        nonmatch = [r for r in tests if r['candidate']==k and r['label']!=k]
        values = [r['fit_'+k] for r in tests if r['fit_'+k]!='']
        print('candidate',k,'nonmatch base own',len(nonmatch),sum(r['shared']>=.8 for r in nonmatch),
              sum(r['own']>=.8 for r in nonmatch),'fit_probe_n_mean',len(values),f'{np.mean(values):.6f}')
        for method in ('base','fixed','one','matched'):
            calls = [r for r in rows if r[method]==k]
            print('destination',k,method,'correct known_wrong absent',
                  sum(r['label']==k for r in calls),
                  sum(r['label']!=k and r['label']!=r['omit'] for r in calls),
                  sum(r['label']==r['omit'] for r in calls))
    # Within-fold differences use identical probes even for different fitted models.
    for date,omit in sorted({(r['date'],r['omit']) for r in tests}):
        f = [r for r in tests if r['date']==date and r['omit']==omit]
        print('common_means',date,omit,*(f'{k}={np.mean([r["fit_"+k] for r in f]):.6f}'
                                        for k in sorted(set(y)-{omit})))


data,probes = [],[]
assemble()
for key,records in [('decisions',data),('probes',probes)]:
    with (here/f'id-targetblind-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=records[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
for purge in (0,1):
    cases = [r for r in data if r['purge']==purge]
    print('purge',purge,'clips',len(set(r['clip'] for r in cases)))
    print('scope policy known hits wrong withheld lost gained absent false withheld')
    report('all',cases)
    for k in ['label','date','omit']:
        for v in sorted({r[k] for r in cases}):
            report(k+'_'+v,[r for r in cases if r[k]==v])
            if k=='date':
                report('drop_'+v,[r for r in cases if r[k]!=v])
    diagnostics(cases,[r for r in probes if r['purge']==purge])
