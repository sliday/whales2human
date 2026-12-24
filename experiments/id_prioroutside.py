"""One natural outsider date after fitting the full 2005 verification history."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)


def pinned(path, digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return runpy.run_path(str(path))


src = Path(sys.argv[2]) if len(sys.argv)>2 else here
data = pinned(src/'id_priorcut_support.py','4ab3e169b148e21740c11310bff9bb60ebd56a30db7e547e52378138d9ab42fa')
clip,day,y,block,rows = (data[k] for k in ('clip','day','y','block','rows'))
usable = data['usable']
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])


# #2198 at 650df8271, accepting a query matrix directly.
def predict(train,q):
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = t[i]!=t[j]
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
    delta = abs(q[:,None,:]-z).reshape(-1,z.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:,1].reshape(len(q),len(z))
    names = np.unique(a)
    scores = []
    for k in names:
        by_day = []
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by_day.append(np.average(prob[:,take],weights=1./size[take],axis=1))
        scores.append(np.mean(by_day,axis=0))
    ranked = np.array(scores).T
    second,top = np.sort(ranked,axis=1)[:,-2:].T
    return np.where(top>second,top,0),names[ranked.argmax(1)]


def threshold(scores,weights):
    for cut in [.80]+sorted({np.nextafter(v,np.inf) for v in scores if v>=.8}):
        if weights[scores>=cut].sum()<=weights.sum()*.10+1e-12:
            return float(cut)
    raise RuntimeError('No valid cutoff')


def calibrate():
    ix,vals = [],[]
    for t in sorted(set(day)):
        prior = day<t
        for k in sorted(set(y[prior]) & set(y[day==t])):
            fit = prior & ~np.isin(block,block[prior & (y==k)])
            if usable(fit):
                test = np.flatnonzero((day==t) & (y==k))
                assert max(day[fit])<t and k not in y[fit]
                ix.extend(test)
                vals.extend(predict(fit,x[test])[0])
    counts = Counter(block[ix])
    weights = np.array([1/counts[b] for b in block[ix]])
    scores = np.array(vals)
    print('2005 calibration observations blocks dates names',
          len(ix),len(counts),len(set(day[ix])),len(set(y[ix])))
    ready = len(counts)>=10 and len(set(day[ix]))>=2 and len(set(y[ix]))>=2
    cut = threshold(scores,weights) if ready else .80
    print('cutoff',cut,'weighted historical errors at .80 and prior',
          *(round(weights[scores>=v].sum(),6) for v in [.8,cut]))
    return cut


def run():
    assert len(x)==231 and max(day)<'2007-02-15'
    cut = calibrate()
    view = data['read'](here/'id-pooledlag-absent.csv',
                        '20a76be7b42c95bc7fc8cb2b72a889f48ed39b9dfca383833669ca99114e8741')
    assert len(view)==26 and not set(y).intersection(r['label'] for r in view)
    queries = np.array([[float(r[f'x{j}']) for j in range(40)] for r in view])
    verify = pinned(here/'id_verifier.py','a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d')['verify']
    original,_ = verify(x,y,day,queries)
    scores,names = predict(np.ones(len(x),bool),queries)
    decisions = []
    for r,old,v,name in zip(view,original,scores,names):
        i = int(r['clip'])
        assert old=={802:'5727',808:'5727',807:'5130'}.get(i)
        decisions.append(dict(channel=r['channel'],clip=i,block=791 if i==816 else i,
                              label=r['label'],original=old or '',score=v,cut=cut,
                              fixed=name if v>=.8 else '',prior=name if v>=cut else '',
                              strict=name if v>=.9 else ''))
    with (here/'id-prioroutside-decisions.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=decisions[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(decisions)
    print('model channel issues clips weighted blocks labels')
    for key in ['original','fixed','prior','strict']:
        views = []
        for c in ['1','2']:
            selected = [r for r in decisions if r['channel']==c]
            sizes = Counter(r['block'] for r in selected)
            assert len(sizes)==12 and len(selected)==13
            calls = [r for r in selected if r[key]]
            print(key,c,len(calls),len(selected),sum(1/sizes[r['block']] for r in calls),
                  len(sizes),[(k,sum(r['label']==k for r in calls),sum(r['label']==k for r in selected))
                              for k in sorted({r['label'] for r in selected})])
            views.append({r['clip']:r[key] for r in selected})
        assert set(views[0])==set(views[1]) and len(views[0])==13
        print('channel disagreements',sorted(i for i in views[0] if views[0][i]!=views[1][i]))


if __name__=='__main__':
    run()
