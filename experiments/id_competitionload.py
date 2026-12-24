"""T-2242. Removing a competing catalogue label in three stages."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import warnings

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

here = Path(__file__).resolve().parent
warnings.simplefilter('error', ConvergenceWarning)
root = Path(sys.argv[1])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


reference = read(root/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
edges = read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
clip = np.array([int(r['clip']) for r in rows])
day,y = (np.array([r[k] for r in rows]) for k in ('day','label'))
x = np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
pos = {c:i for i,c in enumerate(clip)}
adj = np.zeros((len(clip),len(clip)),dtype=int)
for r in edges:
    adj[pos[int(r['a'])],pos[int(r['b'])]] = 1
n,component = connected_components(adj,directed=False)
block = np.array([clip[component==c].min() for c in component])
assert all(len(set(day[block==b]))==1 for b in set(block))
# #2141 weighted verifier with raw maxima exposed for historical calibration.
def predict(train,q,gallery,*,moments_only=False,moments=None,total=None):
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
    if moments_only:
        return mu,sd
    if moments is not None:
        mu,sd = moments
    if total is not None:
        w *= total/len(z)
        assert np.isclose(w.sum(),total)
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((d-mu)/sd,same,sample_weight=w)
    z,t,a,b = x[gallery],day[gallery],y[gallery],block[gallery]
    endpoints = list(zip(a,b))
    count = Counter(endpoints)
    size = np.array([count[k] for k in endpoints])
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
    return names,ranked


def write(name,rows):
    with (here/f'id-competitionload-{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def direct(train,query):
    a,d,b,z = y[train],day[train],block[train],x[train]
    if len(set(a))<2:
        return np.full(len(query),.5)
    groups = defaultdict(list)
    for i,k in enumerate(zip(a,d,b)):
        groups[k].append(i)
    w = np.empty(len(a))
    for (name,date,_),ix in groups.items():
        w[ix] = len(a)/(2*len(set(d[a==name]))*len(set(b[(a==name)&(d==date)]))*len(ix))
    assert np.isclose(w.sum(),len(a))
    assert all(np.isclose(w[a==k].sum(),len(a)/2) for k in set(a))
    mu = np.average(z,axis=0,weights=w)
    sd = np.sqrt(np.average((z-mu)**2,axis=0,weights=w))
    sd[np.ptp(z,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((z-mu)/sd,a,sample_weight=w)
    return model.predict_proba((x[query]-mu)/sd)[:,1]


def choices(names,scores,train,q,cache):
    result = []
    for j,s in enumerate(scores):
        first,second = np.argsort(-s)[:2]
        assert s[first]>s[second]
        a,b = sorted((names[first],names[second]))
        train_pair = train&np.isin(y,[a,b])
        key = train_pair.tobytes()
        if key not in cache:
            cache[key] = direct(train_pair,q)
        p = cache[key][j]
        winner = names[first]
        pair = b if p>.5 else a if p<.5 else winner
        result.append(dict(w=winner,runner=names[second],top=s[first],gap=s[first]-s[second],
                           call=winner if s[first]>=.8 else '',pair=pair,prob=p,
                           replace=pair if s[first]>=.8 else ''))
    return result


def trials():
    folds = defaultdict(list)
    for r in reference:
        folds[r['date'],r['omit']].append(r)
    for (date,omit),batch in sorted(folds.items()):
        past = day<date
        base = past&~np.isin(block,block[past&(y==omit)])
        q = np.array([pos[int(r['clip'])] for r in batch])
        names,scores = predict(base,q,base)
        cache = {}
        original = choices(names,scores,base,q,cache)
        for i,(r,o) in enumerate(zip(batch,original)):
            assert o['w']==r['first'] and o['call']==r['base']
            assert o['pair']==r['rerank'] and o['replace']==r['replace']
            assert abs(float(r['p_prior'])-o['prob'])<1e-12
            assert abs(float(r['top'])-o['top'])<1e-12 and abs(float(r['gap'])-o['gap'])<1e-12
            assert y[q[i]]==r['actual']
        for k in names:
            simple = base&(y!=k)
            clean = base&~np.isin(block,block[base&(y==k)])
            other = simple&~clean
            assert set(y[clean])==set(names)-{k} and len(set(y[clean]))>=2
            removed = sorted(set(zip(y[simple],day[simple]))-set(zip(y[clean],day[clean])))
            stages = dict(base=original,
                          listed=choices(names[names!=k],scores[:,names!=k],base,q,cache),
                          purged=choices(*predict(base,q,clean),base,q,cache),
                          refit=choices(*predict(clean,q,clean),clean,q,cache))
            for i,r in enumerate(batch):
                if r['actual']==k:
                    continue
                o = original[i]
                if k!=o['w']:
                    assert all(o[t]==stages['listed'][i][t] for t in ('w','call','top'))
                if k not in (o['w'],o['runner']):
                    assert o==stages['listed'][i]
                if not other.any():
                    assert stages['listed'][i]==stages['purged'][i]
                out = dict(date=date,omit=omit,clip=r['clip'],actual=r['actual'],status=r['status'],
                           deleted=k,role='winner' if k==o['w'] else 'runner' if k==o['runner'] else 'other',
                           collateral=int(other.sum()),affected_dates=len(set(day[other])),
                           lost_cells=' '.join(a+'@'+d for a,d in removed),
                           roster=' '.join(sorted(set(y[clean]))),gallery=' '.join(map(str,clip[clean])))
                for stage,dec in stages.items():
                    out.update({stage+'_'+t:v for t,v in dec[i].items()})
                yield out


def transition(r,before,after,method):
    k,t = ('w','call') if method=='first' else ('pair','replace')
    w,z = r[before+'_'+k],r[after+'_'+k]
    a,b = r[before+'_'+t],r[after+'_'+t]
    known = r['status']=='known'
    u = r['actual']
    err1,err2 = bool(a) and a!=u,bool(b) and b!=u
    return dict(n=1,switch=w!=z,between=w!=z and r['deleted'] not in (w,z),
                same_top_cross=r[before+'_w']==r[after+'_w'] and bool(a)!=bool(b),
                change=a!=b,hits_before=a==u,hits_after=b==u,lost=a==u and b!=u,gain=b==u and a!=u,
                same_hold_error=not a and err2 and r[before+'_w']==r[after+'_w'],new_known=known and err2 and not err1,resolved_known=known and err1 and not err2,
                new_absent=not known and err2 and not err1,resolved_absent=not known and err1 and not err2,
                hold_error=not a and err2,error_hold=err1 and not b,wrong_switch=err1 and err2 and a!=b,
                hold_hit=not a and b==u,hit_hold=a==u and not b,hit_error=a==u and err2,error_hit=err1 and b==u,
                errors_before=err1,errors_after=err2)


def summarize(rows):
    for masked in (0,1):
        pool = [r for r in rows if (r['omit']!='none')==masked]
        print('masked',masked,'opportunities',len(pool),'deletion folds',
              len(set((r['date'],r['omit'],r['deleted']) for r in pool)),'final galleries',
              len(set((r['date'],r['gallery']) for r in pool)))
        for role in ('survives','winner','other','runner'):
            group = [r for r in pool if (r['role']!='winner' if role=='survives' else r['role']==role)]
            for method in ('first','binary'):
                for src,dst in [('base','listed'),('listed','purged'),('purged','refit'),
                                ('listed','refit'),('base','refit')]:
                    groups = defaultdict(list)
                    for r in group:
                        state = transition(r,src,dst,method)
                        key = 'w' if method=='first' else 'pair'
                        pair = '-'.join(sorted((r[src+'_'+key],r[dst+'_'+key])))
                        tags = ['total','status='+r['status'],'date='+r['date'],'deleted='+r['deleted'],
                                'collateral' if r['collateral'] else 'no_collateral']
                        if state['switch']:
                            tags.append('switch='+pair)
                        if pair!='5560-5561':
                            tags.append('outside_switch')
                        for tag in tags:
                            groups[tag].append((r['clip'],state))
                    for d in sorted({r['date'] for r in group}):
                        subset = [item for item,r in zip(groups['total'],group) if r['date']!=d]
                        if subset:
                            groups['drop='+d] = subset
                    for tag,batch in sorted(groups.items()):
                        stats = Counter()
                        for _,state in batch:
                            stats.update(state)
                        if tag=='total' and role=='survives' and (src,dst)!=('listed','refit'):
                            print(masked,method,src,dst,*(int(v) for v in stats.values()))
                        yield dict(mask=masked,role=role,method=method,src=src,dst=dst,split=tag,
                                   clips=len({c for c,_ in batch}),
                                   changed_clips=len({c for c,s in batch if s['change']}),
                                   switched_clips=len({c for c,s in batch if s['switch']}),
                                   **{k:int(v) for k,v in stats.items()})



if __name__=='__main__':
    data = list(trials())
    assert len(data)==1589
    write('decisions',data)
    print('mask method src dst',*transition(data[0],'base','refit','first'))
    write('summary',list(summarize(data)))
