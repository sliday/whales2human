"""Sensitivity of two high daily scores to historical component loss."""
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
    with (here/f'id-markdays-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


from collections import Counter
from id_runoff import x
from sklearn.linear_model import LogisticRegression

published = read(release/'id-runoffmask-decisions.csv','105fc4e594842144f0b58c7ae23d0625a8ad4fc501deb0ab0f6279a58ce0059d')
folds = defaultdict(list)
for r in published:
    folds[r['date'],r['omit']].append(r)


# Reconstruct #2221 scores, exposing individual day means for #2145.
def daily(train,q):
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
    scores, votes = [], {}
    for k in names:
        by_day = []
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by_day.append(np.average(prob[:,take],weights=1./size[take],axis=1))
        scores.append(np.mean(by_day,axis=0))
        votes[k] = dict(zip(sorted(set(t[a==k])), by_day))
    ranked = np.array(scores).T
    return names,ranked,votes




def evaluate(train,q,batch):
    names = set(y[train])
    valid = len(names)>=2 and any(len(set(day[train&(y==k)]))>=2 for k in names)
    answer = [dict(reason='fit',first='',pair='',rerank='',gate='',threshold=0,top=0,gap=0) for _ in q]
    if not valid:
        return answer
    roster,scores,votes = daily(train,q)
    groups = defaultdict(list)
    for k,(s,r) in enumerate(zip(scores,batch)):
        by_day = votes.get(r["first"],{})
        answer[k].update(days=set(by_day),confirmed={d for d,v in by_day.items() if v[k]>=.80},mean=float(np.mean([v[k] for v in by_day.values()])) if by_day else 0)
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


votes = {(r['omit'],r['clip']):r for r in read(Path(sys.argv[3]),'fe913286a564d9ad633a0714504cf93fe24412b51141c0518ff279a2421d34a7')}
checks = {(r['omit'],r['clip'],r['baseline']):r for r in read(Path(sys.argv[4]),'b4fb781dbd721dc008dbe78c1a880e860aae28982def6f96032ba6628118ffda')}
out,events = [],[]
refits=ties=0
for (date,omit),batch in sorted(folds.items()):
    past=day<date
    train=past&~np.isin(block,block[past&(y==omit)])
    q=np.array([pos[int(r['clip'])] for r in batch])
    original=evaluate(train,q,batch)
    for r,o in zip(batch,original):
        assert all(r[k]==o[k] for k in ('first','pair','rerank','gate'))
        assert abs(float(r['top'])-o['top'])<1e-10
    variants={}
    for b in sorted(set(block[train])):
        variants[b]=evaluate(train&(block!=b),q,batch)
        refits+=1
    for base in ('gate','base'):
        sub=[]
        for j,(r,o) in enumerate(zip(batch,original)):
            key=(omit,r['clip'])
            assert int(votes[key]['variants'])==len(variants)
            assert int(votes[key]['gate_change'])==sum(items[j]['gate']!=r['gate'] for items in variants.values())
            yes=o['confirmed']
            assert len(yes)==int(checks[key+(base,)]['votes'])
            orig=r[base] if len(yes)>=2 else ''
            assert orig==checks[key+(base,)]['daily']
            d={k:r[k] for k in ('date','omit','clip','actual','status','top','gap')}
            findings=[]
            if orig:
                for b,items in variants.items():
                    v=items[j]
                    days=v.get('days',set())
                    retained=yes&days
                    updated=v.get('confirmed',set())
                    failure=dict(dates=len(days)<2,original_dates=len(retained)<2 and len(updated)<2,
                                 ranking=bool(v['reason']) or v['first']!=orig,
                                 daily=len(updated)<2,threshold=v.get('mean',0)<.80,
                                 direct=base=='gate' and v['rerank']!=orig)
                    first=next((k for k,val in failure.items() if val),'')
                    same_call = v["gate"]==orig if base=="gate" else v["first"]==orig and bool(v["threshold"])
                    assert bool(first)==(not same_call or len(updated)<2)
                    lost_score=retained-updated
                    new_day=updated-yes
                    event=dict(**d,baseline=base,component=b,first=first,
                               **{k:int(vv) for k,vv in failure.items()},lost_scores=len(lost_score),
                               newly_confirmed=len(new_day),same_days=int(days==o['days']),
                               surviving=len(retained),recalculated=len(updated),
                               withdrawn=int(len(retained)>=2 and len(updated)<2))
                    events.append(event)
                    findings.append(event)
            failed=[f for f in findings if f['first']]
            d.update(baseline=base,original=orig,stable=orig if not failed else '',
                     except161=orig if all(f['component']==161 for f in failed) else '',
                     failures=len(failed),failure161=sum(f['component']==161 for f in failed),
                     dates=sum(f['dates'] for f in findings),daily=sum(f['withdrawn'] for f in findings))
            sub.append(d)
        m=sum(bool(d['stable']) for d in sub)
        for key,method in [('top','score'),('gap','margin')]:
            order=sorted((d for d in sub if d['original']),key=lambda d:(-float(d[key]),int(d['clip'])))
            ties+=int(0<m<len(order) and float(order[m-1][key])==float(order[m][key]))
            keep={d['clip'] for d in order[:m]}
            for d in sub:
                d[method]=d['original'] if d['clip'] in keep else ''
        out.extend(sub)
write('events',events)
write('queries',out)
print('folds refits cutoff_ties',len(folds),refits,ties)
results=[]
for masked in (0,1):
    for base in ('gate','base'):
        sub=[d for d in out if d['baseline']==base and (d['omit']!='none')==masked]
        e=[d for d in events if d['baseline']==base and (d['omit']!='none')==masked]
        print('masked baseline queries variants first_failures',masked,base,len(sub),len(e),Counter(d['first'] for d in e))
        print('unchanged days but lost daily, newly confirmed, 161 failures',
              sum(d['same_days'] and d['withdrawn'] for d in e),sum(d['newly_confirmed']>0 for d in e),
              sum(d['component']==161 and bool(d['first']) for d in e))
        splits=[('all',sub)]
        for field in ('date','status','actual','omit'):
            for value in sorted({d[field] for d in sub}):
                splits.append((field+'='+value,[d for d in sub if d[field]==value]))
                if field=='date':
                    splits.append(('drop='+value,[d for d in sub if d[field]!=value]))
        for tag,pool in splits:
            for rule in ('original','stable','except161','score','margin'):
                issued=[r for r in pool if r[rule]]
                hits=sum(r[rule]==r['actual'] for r in issued)
                errors=[sum(r['status']==s and r[rule]!=r['actual'] for r in issued) for s in ('known','natural','hidden')]
                assert len(issued)==hits+sum(errors)
                results.append(dict(masked=masked,baseline=base,scope=tag,n=len(pool),rule=rule,
                                    issues=len(issued),hits=hits,wrong=errors[0],natural=errors[1],hidden=errors[2]))
                if tag=='all':
                    print(rule,len(issued),hits,*errors)
write('summary',results)
