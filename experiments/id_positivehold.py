"""Refit #2144 after removing one positive cell and keeping all negative pairs."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import runpy
import sys
import warnings

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
root = Path(sys.argv[1])
src = runpy.run_path(str(here/'id_positivehold_support.py'))
clip,day,y,read,rows = (src[k] for k in ('clip','day','y','read','rows'))
reference = read(root/'id-sharedmarks-decisions.csv','bfe28976c6532cd7b412650075b4bafe6e3ad0a9faf0a849a6e4d01624e99283')
ref = {(int(r['clip']),r['omit']):r['block_base'] for r in reference if '+' not in r['omit']}
edges = read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in edges:
    adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
n,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
assert all(len(set(day[block==b]))==1 for b in set(block))


def fit(train,q,target,drop_negatives=False):
    z,t,a,b = x[train],day[train],y[train],block[train]
    i,j = np.triu_indices(len(z),1)
    keep = t[i]!=t[j]
    neg = keep & (a[i]!=a[j])
    keep &= ~((a[i]==target)&(a[j]==target))
    if drop_negatives:
        keep &= (a[i]!=target)&(a[j]!=target)
        assert not np.any((a[i[keep]]==target)|(a[j[keep]]==target))
    else:
        assert np.all(keep[neg])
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
    second,top = np.sort(ranked,axis=1)[:,-2:].T
    winners = np.where(top>second,names[ranked.argmax(1)],'')
    return winners,top,np.where(top>=.80,winners,'')


def trials(drop_negatives=False):
    seen = set()
    n = 0
    for d,omit,q,train,counts in src['folds']():
        _,base_score,base = decide(train,fit(train,q,''))
        for i,b in zip(q,base):
            assert b==ref[clip[i],omit]
            seen.add((clip[i],omit))
        quota = np.count_nonzero(base!='')
        for target in sorted(counts):
            n += 1
            winners,score,fixed = decide(train,fit(train,q,target,drop_negatives))
            order = sorted(np.flatnonzero(winners!=''),key=lambda j:(-score[j],clip[q[j]]))
            assert len(order)>=quota
            if 0<quota<len(order) and score[order[quota-1]]==score[order[quota]]:
                print('tie',d,omit,target)
            keep = set(order[:quota])
            for j,i in enumerate(q):
                yield dict(date=d,omit=omit,target=target,positive_pairs=counts[target],
                           clip=clip[i],block=block[i],label=y[i],base=base[j],base_score=base_score[j],
                           winner=winners[j],score=score[j],fixed=fixed[j],matched=winners[j] if j in keep else '')
    assert len(seen)==len(ref)==583 and n==60


def write(data,path):
    with path.open('w') as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


def compare(scope,subset,key):
    groups = defaultdict(list)
    for r in subset:
        if r['label']!=r['omit'] and r['label']!='5703' and r['target']!='5703':
            groups[r['clip'],r['omit']].append(r)
    metrics = np.zeros((3,4))
    distinct = set()
    for (i,_),group in groups.items():
        distinct.add(i)
        own, = [r for r in group if r['label']==r['target']]
        other = [r for r in group if r['label']!=r['target']]
        assert other
        for j,(items,method) in enumerate([([own],'base'),([own],key),(other,key)]):
            for r in items:
                b = r['base']==r['label']
                a = r[method]==r['label']
                metrics[j] += np.array([a,bool(r[method]) and not a,b and not a,a and not b])/len(items)
    print(scope,key,len(groups),len(distinct),*(f'{z:.4f}' for z in metrics.ravel()),
          f'{100*(metrics[2,0]-metrics[1,0])/len(groups):.4f}' if groups else '-')


def summarize(rows,method):
    hit = lambda r,k: r[k]==r['label']
    return [len(rows),len({r['clip'] for r in rows}),
            sum(hit(r,method) for r in rows),sum(bool(r[method]) and not hit(r,method) for r in rows),
            sum(not r[method] for r in rows),sum(hit(r,'base') and not hit(r,method) for r in rows),
            sum(not hit(r,'base') and hit(r,method) for r in rows)]


def report(data):
    print('scope policy trials clips | hits wrong lost gained for base, own, other | other minus own pp')
    for key in ['fixed','matched']:
        compare('primary',data,key)
        for name in ['5560','5561','5727']:
            compare(name,[r for r in data if r['label']==name],key)
        for d in sorted(set(r['date'] for r in data)):
            compare('date_'+d,[r for r in data if r['date']==d],key)
            compare('drop_'+d,[r for r in data if r['date']!=d],key)

    print('target scope method trials clips hits wrong withheld lost gained')
    print('target missing method trials clips false withheld new withdrawn switched to_target destinations')
    for target in sorted(set(y)):
        subset = [r for r in data if r['target']==target]
        known = [r for r in subset if r['label']!=r['omit']]
        missing = [r for r in subset if r['label']==r['omit']]
        for method in ('base','fixed','matched'):
            for scope,panel in [('own',[r for r in known if r['label']==target]),
                                ('other',[r for r in known if r['label']!=target]),
                                ('other5703',[r for r in known if r['label']!=target and r['label']=='5703'])]:
                print(target,scope,method,*summarize(panel,method))
            issued = [r for r in missing if r[method]]
            print(target,'missing',method,len(missing),len({r['clip'] for r in missing}),
                  len(issued),len(missing)-len(issued),sum(not r['base'] for r in issued),
                  sum(bool(r['base']) and not r[method] for r in missing),
                  sum(bool(r['base']) and r['base']!=r[method] for r in issued),
                  sum(r[method]==target for r in issued),sorted(Counter(str(r[method]) for r in issued).items()))


if __name__=='__main__':
    data = list(trials())
    write(data,here/'id-positivehold-decisions.csv')
    report(data)
