"""Full historical component deletion stability after #2221."""
import csv
from collections import defaultdict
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
    with (here/f'id-markvote-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


published = read(release/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
folds = defaultdict(list)
for r in published:
    folds[r['date'],r['omit']].append(r)


def evaluate(train,q,batch):
    names = set(y[train])
    valid = len(names)>=2 and any(len(set(day[train&(y==k)]))>=2 for k in names)
    answer = [dict(reason='fit',first='',pair='',rerank='',gate='',threshold=0,top=0,gap=0) for _ in q]
    if not valid:
        return answer
    roster,scores = predict(train,q)
    groups = defaultdict(list)
    for k,(s,r) in enumerate(zip(scores,batch)):
        if not set(r['pair'].split('-'))<=names:
            answer[k]['reason']='name'
            continue
        ix = np.argsort(-s,kind='stable')
        if s[ix[0]]==s[ix[1]] or (len(ix)>2 and s[ix[1]]==s[ix[2]]):
            answer[k]['reason']='rank'
            continue
        first,second = roster[ix[:2]]
        pair = tuple(sorted((first,second)))
        groups[pair].append(k)
        top = s[ix[0]]
        answer[k].update(first=first,pair='-'.join(pair),threshold=int(top>=.80),top=top,gap=top-s[ix[1]])
    for pair,indices in groups.items():
        p = direct(train&np.isin(y,pair),q[indices])
        for k,v in zip(indices,p):
            if v==.5:
                answer[k]['reason']='direct'
                continue
            d = answer[k]
            winner = pair[int(v>.5)]
            d.update(reason='',rerank=winner,gate=winner if winner==d['first'] and d['threshold'] else '')
    return answer


def tally(batch):
    result = []
    for field in ('gate','veto','score','margin'):
        kept = [d for d in batch if d[field]]
        hit = sum(d[field]==d['actual'] for d in kept)
        errors = [sum(d['status']==s and d[field]!=d['actual'] for d in kept) for s in ('known','natural','hidden')]
        assert hit+sum(errors)==len(kept)
        result.append(dict(rule=field,issued=len(kept),hits=hit,wrong=errors[0],natural=errors[1],hidden=errors[2]))
    return result


details,trace,results = [],[],[]
ties = 0
for (date,omit),batch in sorted(folds.items()):
    past = day<date
    train = past&~np.isin(block,block[past&(y==omit)])
    q = np.array([pos[int(r['clip'])] for r in batch])
    assert not set(block[train])&set(block[q])
    original = evaluate(train,q,batch)
    for r,o in zip(batch,original):
        assert not o['reason'] and all(r[k]==o[k] for k in ('first','pair','rerank','gate'))
        assert abs(float(r['top'])-o['top'])<1e-10 and abs(float(r['gap'])-o['gap'])<1e-10
    unique = sorted(set(block[train]))
    stats = [defaultdict(int) for _ in batch]
    for b in unique:
        removed = train&(block==b)
        tr = train&~removed
        lost = set(zip(y[train],day[train]))-set(zip(y[tr],day[tr]))
        variants = evaluate(tr,q,batch)
        counter = defaultdict(int)
        for k,(o,v) in enumerate(zip(original,variants)):
            diff = defaultdict(int)
            if v['reason']:
                diff['unsupported']=diff[v['reason']]=1
            else:
                for key in ('first','pair','rerank','threshold'):
                    diff[key+'_change']=int(o[key]!=v[key])
            diff['gate_change']=int(o['gate']!=v['gate'])
            diff['issue_lost']=int(bool(o['gate']) and not v['gate'])
            diff['issue_flipped']=int(bool(o['gate']) and bool(v['gate']) and v['gate']!=o['gate'])
            for key,val in diff.items():
                stats[k][key]+=val
                counter[key]+=val
        trace.append(dict(date=date,omit=omit,component=b,day=day[removed][0],lost_cells=len(lost),
                          lost_names=len(set(y[train])-set(y[tr])),n=len(q),
                          **{k:counter[k] for k in ('unsupported','fit','name','rank','direct','first_change',
                              'pair_change','rerank_change','threshold_change','gate_change','issue_lost','issue_flipped')}))
    pool = []
    for r,o,s in zip(batch,original,stats):
        d = {k:r[k] for k in ('date','omit','clip','actual','status','first','pair','rerank','gate','top','gap')}
        d.update(variants=len(unique),veto=o['gate'] if not s['gate_change'] else '')
        for key in ('unsupported','fit','name','rank','direct','first_change','pair_change','rerank_change',
                    'threshold_change','gate_change','issue_lost','issue_flipped'):
            d[key]=s[key]
        pool.append(d)
    m = sum(bool(d['veto']) for d in pool)
    for key,method in [('top','score'),('gap','margin')]:
        ordered = sorted((d for d in pool if d['gate']),key=lambda d:(-float(d[key]),int(d['clip'])))
        ties += int(0<m<len(ordered) and float(ordered[m-1][key])==float(ordered[m][key]))
        keep = {r['clip'] for r in ordered[:m]}
        for d in pool:
            d[method]=d['gate'] if d['clip'] in keep else ''
    details.extend(pool)
write('trace',trace)
write('queries',details)
print('folds, refits, lost cell, lost name, boundary ties',len(folds),len(trace),
      sum(r['lost_cells']>0 for r in trace),sum(r['lost_names']>0 for r in trace),ties)
for mask in (0,1):
    sub = [d for d in details if int(d['omit']!='none')==mask]
    print('mask',mask,len(sub),'variants',sum(r['variants'] for r in sub))
    for k in ('unsupported','fit','name','rank','direct','first_change','pair_change','rerank_change',
              'threshold_change','gate_change','issue_lost','issue_flipped'):
        print(k,sum(r[k]>0 for r in sub),sum(r[k] for r in sub))
    for r in tally(sub):
        print(*r.values())
    splits = [('all',sub)]
    for key in ('date','actual','status','omit'):
        for value in sorted({d[key] for d in sub}):
            splits.append((key+'='+value,[d for d in sub if d[key]==value]))
            if key=='date':
                splits.append(('drop='+value,[d for d in sub if d[key]!=value]))
    for scope,part in splits:
        for record in tally(part):
            results.append(dict(mask=mask,scope=scope,n=len(part),**record))
write('summary',results)
