"""Restrict both the pair verifier and the direct reranker to isolated crops."""
from collections import defaultdict, Counter
import csv
from pathlib import Path
import sys
import numpy as np

here=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
from id_runoffmask import clip,day,y,block,x,root,read,score,predict,direct

anchors=read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
reference=read(root/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
key=lambda r:(r['date'],r['omit'],int(r['clip']))
old={key(r):r for r in reference}
original=list(score())
assert len(original)==len(old)==449
for r in original:
    s=old[key(r)]
    assert all(r[k]==s[k] for k in ('status','actual','first','base','rerank','gate'))
    assert abs(r['p_prior']-float(s['p_prior']))<1e-8
mapping={int(r['clip']):int(r['component']) for r in anchors}
group=np.array([mapping[i] for i in clip])
for g in (block,group):
    assert all(len(set(day[g==b]))==1 for b in set(g))
    print('components',len(set(g)),'singletons',sum(v==1 for v in Counter(g).values()))
isolated=np.array([sum(block==a)==sum(group==b)==1 for a,b in zip(block,group)])
windows=defaultdict(set)
for v in anchors:
    windows[v['window']].add(int(v['clip']))
shared=set().union(*(s for s in windows.values() if len(s)>1))
assert not shared & set(clip[isolated])
print('anchor windows',len(windows),'shared clips',len(shared),
      'feature duplicates',len(clip)-len(set(map(tuple,x))))
print('isolated',isolated.sum(),'on',len(set(day[isolated])),'dates')
for d in sorted(set(day)):
    print(d,'all',dict(Counter(y[day==d].tolist())),'isolated',dict(Counter(y[isolated&(day==d)].tolist())))


def write(name,items):
    with (here/f'id-callerblind-{name}.csv').open('w',newline='') as f:
        out=csv.DictWriter(f, fieldnames=items[0],lineterminator='\n')
        out.writeheader()
        out.writerows(items)


folds=[]
trials=[]
original_keys={(d,o) for d,o,c in old}
for d in sorted({d for d,o in original_keys}):
    past=day<d
    current=day==d
    assert {o for u,o in original_keys if u==d and o!='none'}==set(y[current])&set(y[past])
    test=np.flatnonzero(isolated&current)
    for o in ['none']+sorted(set(y[past])):
        groupname='natural' if o=='none' else 'masked' if (d,o) in original_keys else 'extra'
        train=isolated & past & (y!=o)
        gallery=sorted(set(y[train]))
        supported=len(gallery)>=2 and any(len(set(day[train&(y==k)]))>=2 for k in gallery)
        folds.append(dict(day=d,omit=o,group=groupname,train=train.sum(),queries=len(test),
                          gallery=' '.join(gallery),supported=int(supported)))
        if not len(test):
            continue
        if supported:
            names,scores=predict(train,test)
        cache={}
        for j,i in enumerate(test):
            actual=y[i]
            status='known' if actual in gallery else 'hidden' if actual==o else 'natural'
            first=pair=base=gate=rerank=''
            top=gap=None
            if supported:
                ix=np.argsort(-scores[j],kind='stable')
                assert len(set(scores[j]))==len(ix)
                first=names[ix[0]]
                a,b=sorted(names[ix[:2]])
                pair=a+'-'+b
                top=scores[j,ix[0]]
                gap=top-scores[j,ix[1]]
                if pair not in cache:
                    cache[pair]=direct(train & np.isin(y,[a,b]),test)
                p=cache[pair][j]
                rerank=b if p>.5 else a if p<.5 else first
                base=first if top>=.8 else ''
                gate=base if rerank==first else ''
            ref=old.get((d,o,clip[i]))
            z=dict(date=d,omit=o,group=groupname,clip=clip[i],actual=actual,
                   prior_status=ref['status'] if ref else '',status=status,pair=pair,top=top,gap=gap,
                   first=first,rerank=rerank,base=base,gate=gate)
            for field in ('first','rerank','base','gate'):
                z['old_'+field]=ref[field] if ref else ''
            trials.append(z)
write('folds',folds)
write('decisions',trials)
def summary(groupname,part,what):
    for fit in (['refit'] if groupname=='extra' else ['original','refit']):
        for rule in ('first','rerank','base','gate'):
            def field(r,k):
                return r[k if fit=='refit' else 'prior_status' if k=='status' else 'old_'+k]
            z=dict(group=groupname,subset=what,fit=fit,method=rule)
            for k in ('known','natural','hidden'):
                p=[r for r in part if field(r,'status')==k]
                z[k]=len(p)
                z[k+'_issued']=sum(bool(field(r,rule)) for r in p)
            z['hits']=sum(field(r,rule)==r['actual'] for r in part)
            z['wrong_known']=z['known_issued']-z['hits']
            z['refusals']=sum(not field(r,rule) for r in part)
            if what=='all':
                print(*z.values())
            yield z

out=[]
print('group subset fit method known issued absent issued hidden issued hits wrong_known refusals')
for g in ('natural','masked','extra'):
    a=[r for r in trials if r['group']==g]
    out.extend(summary(g,a,'all'))
    for field in ('date','actual'):
        for val in sorted(set(r[field] for r in a)):
            for opp in (False,True):
                part=[r for r in a if (r[field]==val)!=opp]
                out.extend(summary(g,part,('drop_' if opp else '')+field+'_'+val))
write('summary',out)
