"""Chronological component-weighted verification with past pseudo-absences."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
source = runpy.run_path(str(here/'id_priorcut_support.py'))
clip,day,y,block,rows = (source[k] for k in ('clip','day','y','block','rows'))
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])


# #2141 weighted verifier with raw maxima exposed for historical calibration.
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
    delta = abs(x[q,None,:]-z).reshape(-1,z.shape[1])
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


def score():
    data,hist = [],[]
    for d,omit,tr,q,ps in source['folds']():
        assert np.all(day[tr]<d) and omit not in y[tr]
        assert not set(block[tr]).intersection(block[(day<d)&(y==omit)])
        ix = np.array([i for _,a in ps for i in a],int)
        counts = Counter(block[ix])
        assert len(set(ix))==len(ix)
        weights = np.array([1/counts[b] for b in block[ix]])
        vals = []
        for fit,test in ps:
            assert tr[test].all() and tr[fit].all()
            assert max(day[fit])<min(day[test])
            assert not set(y[test]).intersection(y[fit])
            assert not set(block[fit]).intersection(block[np.isin(y,y[test])])
            vals.extend(predict(fit,test)[0])
        vals = np.array(vals)
        supported = len(counts)>=10 and len(set(day[ix]))>=2 and len(set(y[ix]))>=2
        cut = threshold(vals,weights) if supported else .8
        print(d,omit,int(supported),len(counts),f'{cut:.9f}',
              *(f'{weights[vals>=c].sum():.4f}' for c in [.8,cut]))
        for i,v,w in zip(ix,vals,weights):
            hist.append(dict(date=d,omit=omit,past=day[i],clip=clip[i],block=block[i],
                             actual=y[i],score=v,weight=w))
        scores,names = predict(tr,q)
        gallery = set(y[tr])
        for i,v,winner in zip(q,scores,names):
            status = 'known' if y[i] in gallery else ('hidden' if y[i]==omit else 'natural')
            data.append(dict(date=d,omit=omit,clip=clip[i],block=block[i],actual=y[i],
                             status=status,supported=int(supported),cut=cut,score=v,
                             fixed=winner if v>=.8 else '',prior=winner if v>=cut else ''))
    for table,records in [('decisions',data),('history',hist)]:
        with (here/f'id-priorcut-{table}.csv').open('w') as f:
            writer = csv.DictWriter(f, fieldnames=records[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
    return data


def show(scope,data):
    sizes = Counter((r['status'],r['block']) for r in data)
    for weighted in [False,True]:
        for model in ['fixed','prior']:
            m = Counter()
            for r in data:
                status = r['status']
                w = 1/sizes[status,r['block']] if weighted else 1
                m[status] += w
                if r[model]:
                    if status=='known':
                        m['hit' if r[model]==r['actual'] else 'wrong'] += w
                    else:
                        m[status+'_false'] += w
            def ratio(a,b):
                return f'{a/b:.5f}' if b>0 else '-'
            output = [m[k] for k in ('hidden','hidden_false','natural','natural_false','known','hit','wrong')]
            withheld = m['known']-m['hit']-m['wrong']
            total = m['hit']+m['wrong']+m['hidden_false']+m['natural_false']
            print(scope, 'blocks' if weighted else 'clips',model,
                  *(f'{a:.5f}' for a in output+[withheld,total]),
                  ratio(m['hidden_false'],m['hidden']),ratio(m['hit'],m['hit']+m['wrong']),
                  ratio(m['hit'],m['known']))


print('date omission supported blocks cutoff pseudo_errors_fixed prior')
data = score()
print('scope unit gate hidden false natural false known right wrong withheld issued hidden_rate precision coverage')
for group in ('primary','schedule','natural'):
    subset = [r for r in data if (r['omit']=='none')==(group=='natural')
              and (group!='primary' or r['supported'])]
    show(group,subset)
    for d in sorted({r['date'] for r in subset}):
        show(group+'_day_'+d,[r for r in subset if r['date']==d])
        show(group+'_drop_'+d,[r for r in subset if r['date']!=d])
    if group!='natural':
        for k in sorted({r['omit'] for r in subset}):
            show(group+'_omit_'+k,[r for r in subset if r['omit']==k])
