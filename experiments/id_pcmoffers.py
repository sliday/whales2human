"""Sensitivity to gallery-only deletions at fixed #2221 fits."""
import csv
from collections import defaultdict
from itertools import product,combinations
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

here=Path(__file__).resolve().parent
clock,sets,edges,runoff=map(Path,sys.argv[1:])


def read(path,key):
    if sha256(path.read_bytes()).hexdigest()!=key:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,records):
    with (here/f'id-pcmoffers-{key}.csv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(records)


rows=read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
label={int(r['clip']):r['label'] for r in rows}
day={int(r['clip']):r['day'] for r in rows}
block={i:i for i in label}
for r in read(edges,'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b=block[int(r['a'])],block[int(r['b'])]
    block={k:min(a,b) if v in (a,b) else v for k,v in block.items()}
assert all(len({day[i] for i in block if block[i]==b})==1 for b in set(block.values()))
queries=set()
for r in read(runoff,'d7a42fa3acda17d6bb94c976885cb2fb005925cf87b3cc3b47866630e8abd775'):
    if r['clean']=='0':
        i=int(r['clip'])
        assert (day[i],label[i],block[i])==(r['date'],r['actual'],int(r['block']))
        queries.add(i)
assert len(queries)==144
groups=defaultdict(set)
offset={}
options=defaultdict(list)
for r in read(clock,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'):
    i=int(r['clip'])
    groups[int(r['component'])].add(i)
    offset[i]=int(r['offset'])
for r in read(sets,'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da'):
    i=int(r['clip'])
    options[i].append({offset[i]+v for v in map(int,r['samples'].split('|'))})
assert options.keys()==label.keys()
deletions=[]
for group in groups.values():
    ids=sorted(group)
    for k in range(len(ids)+1):
        possible=[]
        for drop in combinations(ids,k):
            kept=[i for i in ids if i not in drop]
            pairs=[(u,v) for u,v in combinations(range(len(kept)),2) if label[kept[u]]!=label[kept[v]]]
            if any(all(not sol[u]&sol[v] for u,v in pairs) for sol in product(*(options[i] for i in kept))):
                possible.append(drop)
        if possible:
            if k:
                deletions.append(possible)
            break
rosters=[set()]+[set().union(*v) for v in product(*deletions)]
assert len(set(map(frozenset,rosters)))==len(rosters)==8193
assert all(len(r)==13 for r in rosters[1:])
live={i:np.array([i not in r for r in rosters],dtype=int) for i in label}

from collections import Counter
import warnings
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

warnings.simplefilter('error', ConvergenceWarning)
published=read(runoff.with_name('id-runoffmask-decisions.csv'),'105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
reference={int(r['clip']):r for r in published if r['omit']=='none'}
assert queries==reference.keys()
x=np.array([[float(r[f'x{j}']) for j in range(40)] for r in rows])
clips=np.array(list(label))
names=np.array(list(label.values()),int)
dates=np.array([day[i] for i in clips])
blocks=np.array([block[i] for i in clips])


def fitted(z,target,w):
    mu=np.average(z,axis=0,weights=w)
    sd=np.sqrt(np.average((z-mu)**2,axis=0,weights=w))
    sd[np.ptp(z,axis=0)==0]=1
    model=LogisticRegression(C=1,max_iter=2000,tol=1e-9)
    model.fit((z-mu)/sd,target,sample_weight=w)
    return lambda v:model.predict_proba((v-mu)/sd)[:,1]


def affinities(train,q):
    a,d,b,z=names[train],dates[train],blocks[train],x[train]
    i,j=np.triu_indices(len(z),1)
    keep=d[i]!=d[j]
    i,j=i[keep],j[keep]
    same=a[i]==a[j]
    counts=Counter(zip(a,b))
    size=np.array([counts[k] for k in zip(a,b)])
    raw=1./(size[i]*size[j])
    code=np.unique(a,return_inverse=True)[1]
    cell=np.minimum(code[i],code[j])*len(z)+np.maximum(code[i],code[j])
    w=raw/np.bincount(cell,weights=raw)[cell]
    for s in (True,False):
        w[same==s]*=len(z)/(2*w[same==s].sum())
    predict=fitted(abs(z[i]-z[j]),same,w)
    return predict(abs(x[q,None,:]-z).reshape(-1,40)).reshape(len(q),len(z))


def direct(train,q):
    a,d,b,z=names[train],dates[train],blocks[train],x[train]
    cell=Counter(zip(a,b))
    w=np.array([len(z)/(2*len(set(d[a==k]))*len(set(b[(a==k)&(d==t)]))*cell[k,g])
                for k,t,g in zip(a,d,b)])
    return fitted(z,a,w)(x[q])


predictions=[]
checks=[]
for date in sorted({day[i] for i in queries}):
    train=dates<date
    q=np.flatnonzero((dates==date)&np.isin(clips,list(queries)))
    prob=affinities(train,q)
    gallery,inverse=np.unique(np.stack([live[i] for i in clips[train]],axis=1),axis=0,return_inverse=True)
    inverse=inverse.ravel()
    checks.append(dict(day=date,queries=len(q),histories=len(gallery)-1))
    candidates=np.unique(names[train])
    scores=[]
    for a in candidates:
        by_day=[]
        for t in sorted(set(dates[train&(names==a)])):
            mask=(names[train]==a)&(dates[train]==t)
            ids=blocks[train][mask]
            w=gallery[:,mask].astype(float)
            for g in set(ids):
                count=w[:,ids==g].sum(axis=1)
                w[:,ids==g]/=np.maximum(count,1)[:,None]
            assert np.all(w.sum(axis=1)>0)
            by_day.append((w@prob[:,mask].T)/w.sum(axis=1)[:,None])
        scores.append(np.mean(by_day,axis=0))
    ranked=np.stack(scores,axis=2)
    order=np.argsort(-ranked,axis=2,kind='stable')
    first,second=(candidates[order[:,:,j]] for j in [0,1])
    top=ranked.max(axis=2)
    gap=top-np.sort(ranked,axis=2)[:,:,-2]
    assert gap.min()>0
    prob2=np.full_like(top,np.nan)
    for a,b in combinations(candidates,2):
        take=(np.minimum(first,second)==a)&(np.maximum(first,second)==b)
        p=direct(train&np.isin(names,[a,b]),q)
        prob2[take]=np.broadcast_to(p,top.shape)[take]
    assert np.isfinite(prob2).all()
    rerank=np.where(prob2>.5,np.maximum(first,second),np.where(prob2<.5,np.minimum(first,second),first))
    raw=np.where(top>=.80,first,0)
    gate=np.where(first==rerank,raw,0)
    for k,j in enumerate(q):
        i=clips[j]
        r=reference[i]
        for field,v in [('top',top),('gap',gap),('p_prior',prob2)]:
            assert abs(float(r[field])-v[inverse[0],k])<1e-12
        for field,v in [('first',first),('base',raw),('gate',gate),('rerank',rerank)]:
            assert int(r[field] or 0)==v[inverse[0],k]
        predictions.append((i,first[inverse,k],raw[inverse,k],gate[inverse,k]))
write('history',checks)
cases=[]
summary=[]
for method,col in [('leader',1),('raw',2),('gate',3)]:
    ids=np.array([r[0] for r in predictions])
    truth=np.array([int(label[i]) for i in ids])
    t=np.array([day[i] for i in ids])
    pred=np.stack([r[col] for r in predictions],axis=1)
    ref=pred[0]
    for filtered in (0,1):
        keep=np.stack([live[i] for i in ids],axis=1).astype(bool) if filtered else np.ones_like(pred,bool)
        keep[0]=False
        for j,i in enumerate(ids):
            available=pred[keep[:,j],j]
            cases.append(dict(method=method,filtered=filtered,clip=i,day=t[j],actual=truth[j],
                              original=ref[j],possible='|'.join(map(str,np.unique(available))),
                              retained=len(available),changes=int((available!=ref[j]).sum())))
        groups=[('all',np.ones(len(ids),bool)),('others',truth!=5130)]
        groups.extend([(u,t==u) for u in sorted(set(t))]+[(str(u),truth==u) for u in sorted(set(truth))])
        good=pred==truth
        bad=(pred!=0)&~good
        for group,mask in groups:
            row=dict(method=method,filtered=filtered,group=group)
            for key,metric in dict(n=True,base_hit=good[0],base_err=bad[0],issued=pred!=0,
                                   hit=good,err=bad,changes=pred!=ref,
                                   lost=good[0]&~good,gained=~good[0]&good,
                                   new_error=~bad[0]&bad,cleared=bad[0]&~bad).items():
                a=(keep&metric)[:,mask].sum(axis=1)[1:]
                row[key]=str(a.min()) if a.min()==a.max() else f'{a.min()}..{a.max()}'
            summary.append(row)
write('cases',cases)
write('summary',summary)
