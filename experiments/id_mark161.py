"""Component 161 interventions in chronological #2221."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import math
import sys
import numpy as np

here = Path(__file__).resolve().parent
release = Path(sys.argv[2]).resolve()
for name,sha in [('id_runoff','57b047c2389781c91b70cc13b838c18d3f871c9bf36bfcaa35963f5e7fcd9ee3'),
                 ('id_runoffmask','6106bf4ad2cc01156ae62bb31c7d47dbe335613ef1eb0ef1a7d036c6047acaa2')]:
    if sha256((release/(name+'.py')).read_bytes()).hexdigest()!=sha:
        raise ValueError(name)
sys.path.insert(0,str(release))
from id_runoffmask import clip,day,y,block,read,predict,direct,pos


def write(key,rows):
    with (here/f'id-mark161-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from itertools import product
from id_runoff import x
from sklearn.linear_model import LogisticRegression

published = read(release/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
ref = {int(r['clip']):r for r in published if r['date']=='2005-02-18' and r['omit']=='none'}
q = np.array([pos[i] for i in sorted(ref)])
past = day<'2005-02-18'
assert len(q)==28 and sum(y[q]=='5703')==27 and sum(block==161)==1
components = sorted(set(block[past&(y=='5703')]))


def size(ix):
    pairs = list(zip(y[ix],block[ix]))
    counts = Counter(pairs)
    return np.array([counts[r] for r in pairs])


def fit(ix,features,mode='normal',frozen=None):
    ids = np.flatnonzero(ix)
    sz = size(ix)
    i,j = np.triu_indices(len(ids),1)
    i,j = i[day[ids[i]]!=day[ids[j]]],j[day[ids[i]]!=day[ids[j]]]
    a = y[ix]
    same = a[i]==a[j]
    if mode=='positive':
        keep = ~(same&(a[i]=='5703'))
    elif mode=='negative':
        keep = ~(~same&((block[ids[i]]==161)|(block[ids[j]]==161)))
    else:
        keep = np.ones(len(i),bool)
    i,j,same = i[keep],j[keep],same[keep]
    code = np.unique(a,return_inverse=True)[1]
    cell = np.minimum(code[i],code[j])*len(ids)+np.maximum(code[i],code[j])
    mass = 1./(sz[i]*sz[j])
    w = mass/np.bincount(cell,weights=mass)[cell]
    assert set(same)=={True,False}
    for s in (True,False):
        w[same==s] *= (past.sum() if frozen else len(ids))/(2*w[same==s].sum())
    d = abs(features[ids[i]]-features[ids[j]])
    if frozen:
        mu,sd = frozen
    else:
        mu = np.average(d,axis=0,weights=w)
        sd = np.sqrt(np.average((d-mu)**2,axis=0,weights=w))
        sd[np.ptp(d,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((d-mu)/sd,same,sample_weight=w)
    return model,mu,sd,int(sum(same&(a[i]=='5703')))


def gallery(fitted,ix,features):
    model,mu,sd,_ = fitted
    delta = abs(x[q,None,:]-features[ix]).reshape(-1,x.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:,1].reshape(len(q),-1)
    sz = size(ix)
    out = []
    for name in sorted(set(y[ix])):
        scores = []
        for date in sorted(set(day[ix&(y==name)])):
            match = (y[ix]==name)&(day[ix]==date)
            scores.append(np.average(prob[:,match],weights=1./sz[match],axis=1))
        out.append(np.mean(scores,axis=0))
    return np.unique(y[ix]),np.array(out).T


def pair(ix,features,indices):
    a,d,b,z = y[ix],day[ix],block[ix],features[ix]
    assert len(set(a))==2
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
    return model.predict_proba((x[q[indices]]-mu)/sd)[:,1]


def classify(fitted,gi,di,gx=x,dx=x):
    roster,scores = gallery(fitted,gi,gx)
    groups = defaultdict(list)
    rows = []
    for k,s in enumerate(scores):
        assert len(set(s))==len(s)
        a,b = roster[np.argsort(-s)[:2]]
        names = tuple(sorted((a,b)))
        groups[names].append(k)
        rows.append(dict(clip=clip[q[k]],actual=y[q[k]],top=s.max(),first=a,pair='-'.join(names),
                         base=a if s.max()>=.80 else ''))
    for names,indices in groups.items():
        p = pair(di&np.isin(y,names),dx,indices)
        for k,prob in zip(indices,p):
            d = rows[k]
            assert prob!=.5
            z = names[int(prob>.5)]
            d.update(p_prior=prob,rerank=z,gate=z if z==d['base'] else '')
    return rows


full = fit(past,x)
original = classify(full,past,past)
for r in original:
    s = ref[r['clip']]
    assert all(r[k]==s[k] for k in ('actual','first','pair','rerank','base','gate'))
    assert all(abs(r[k]-float(s[k]))<1e-10 for k in ('p_prior','top'))
assert full[3]==21
summary,decisions = [],[]


def save(kind,c,variant,fitted,out):
    meta = dict(kind=kind,component=c,variant=variant,positives=fitted[3])
    for d in out:
        decisions.append(dict(**meta,**d))
    total = dict(**meta,pair_changes=sum(d['pair']!=o['pair'] for d,o in zip(out,original)))
    for k in ('first','rerank','base','gate'):
        total[k+'_hits']=sum(d[k]==d['actual'] for d in out)
        total[k+'_wrong']=sum(bool(d[k]) and d[k]!=d['actual'] for d in out)
        total[k+'_withheld']=sum(not d[k] for d in out)
        total[k+'_5727']=next(d[k] or '-' for d in out if d['actual']=='5727')
    summary.append(total)


for c in components:
    restricted = past&(block!=c)
    assert set(y[restricted])==set(y[past])
    reduced = fit(restricted,x)
    for f,g,d in product((0,1),repeat=3):
        model = reduced if f else full
        out = classify(model,restricted if g else past,restricted if d else past)
        save('delete',c,f'{f}{g}{d}',model,out)
for mode in ('all','positive','negative'):
    model = fit(past&(block!=161) if mode=='all' else past,x,mode,full[1:3])
    save('fixed',161,mode,model,classify(model,past,past))
for i in np.flatnonzero(past&(y=='5703')&(day=='2005-01-23')):
    z = x.copy()
    z[[i,pos[161]]]=z[[pos[161],i]]
    model = fit(past,z)
    for key,v in [('fit_swap',x),('all_swap',z)]:
        save(key,block[i],str(clip[i]),model,classify(model,past,past,v,v))
write('decisions',decisions)
write('summary',summary)
print('components',components)
print('kind variant pos pairs_changed first_hits rerank_hits base_hits base_wrong gate_hits gate_wrong')
for r in summary:
    if r['component']==161:
        print(*[r[k] for k in ('kind','variant','positives','pair_changes','first_hits','rerank_hits','base_hits','base_wrong','gate_hits','gate_wrong')])
for key in ('delete','fit_swap','all_swap'):
    sub = [d for d in summary if d['kind']==key and d['component']!=161]
    if key=='delete':
        sub = [d for d in sub if d['variant']!='000']
    print(key,len(sub),'alternative components',len(set(d['component'] for d in sub)))
    for k in ('first_hits','rerank_hits','base_hits','base_wrong','gate_hits','gate_wrong'):
        vals = [d[k] for d in sub]
        means = [np.mean([d[k] for d in sub if d['component']==c]) for c in sorted({d['component'] for d in sub})]
        print(k,min(vals),float(np.median(vals)),max(vals),'block mean',round(float(np.mean(means)),3))
