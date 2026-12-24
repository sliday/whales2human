"""Recompute #2111 static decisions and remove one exemplar at a time."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
names = ('5560','5561','5703','5727')
rows = []
for stem,digest in [
    ('features','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'),
    ('absent','20a76be7b42c95bc7fc8cb2b72a889f48ed39b9dfca383833669ca99114e8741')]:
    path = here/f'id-pooledlag-{stem}.csv'
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        rows.extend(csv.DictReader(f))


def distance(prefix,start):
    x = np.array([[float(r[prefix+str(j)]) for j in range(start,start+30)] for r in rows])
    x -= x.mean(1,keepdims=True)
    norms = np.linalg.norm(x,axis=1,keepdims=True)
    x /= np.where(norms==0,1,norms)
    return 1-np.clip(x@x.T,-1,1)


lag = np.array([float(r['x39']) for r in rows])
cost = np.log1p(abs(lag[:,None]-lag))+distance('x',9)+distance('c',0)


def decisions(refs,queries,full=None,mode="joint"):
    labels = np.array(sorted(refs))
    scores,limits = [],[]
    for k in labels:
        score_group = full[k] if mode=="radius" else refs[k]
        scores.append(np.median(cost[np.ix_(queries,score_group)],axis=1))
        g = full[k] if mode=="scores" else refs[k]
        within = cost[np.ix_(g,g)]
        np.fill_diagonal(within,np.nan)
        limits.append(np.quantile(np.nanmedian(within,axis=1),.90,method='inverted_cdf'))
    a = np.array(scores).T
    i = a.argmin(1)
    best,second = np.sort(a,axis=1)[:,:2].T
    slack = np.minimum(np.array(limits)[i]-best,second-best-.25)
    return np.where(slack>=0,labels[i],''),slack


def panel(clean,omit,mode="joint"):
    selected = [i for i,r in enumerate(rows) if not clean or r.get('clean','1')=='1']
    refs = {k:[i for i in selected if rows[i].get('day')=='2005-01-23'
               and rows[i]['label']==k] for k in names if k!=omit}
    queries = [i for i in selected if rows[i].get('day')!='2005-01-23']
    assigned,slack = decisions(refs,queries)
    missed = np.zeros(len(assigned),dtype=int)
    for k,group in refs.items():
        for j in group:
            variant = dict(refs)
            variant[k] = [i for i in group if i!=j]
            other,_ = decisions(variant,queries,refs,mode)
            missed += (assigned!='') & (assigned!=other)
    groups = defaultdict(list)
    for ix,i in enumerate(queries):
        r = rows[i]
        groups[r.get('day','2007-02-15'),r.get('channel','0')].append(ix)
    for (date,ch),indices in groups.items():
        ok = [j for j in indices if assigned[j]]
        n = len([j for j in ok if missed[j]==0])
        cut = sorted((slack[j] for j in ok),reverse=True)[n-1] if n else np.inf
        tie = (n-sum(slack[j]>cut for j in ok))/max(1,sum(slack[j]==cut for j in ok))
        control = [float(slack[j]>cut or 0) + tie*(slack[j]==cut) for j in indices]
        assert abs(sum(control)-n)<1e-10
        for j,weight in zip(indices,control):
            q = rows[queries[j]]
            yield dict(panel='clean' if clean else 'all',omit=omit,date=date,channel=ch,
                       clip=q['clip'],label=q['label'],issued=assigned[j],slack=slack[j],
                       unstable=int(missed[j]),kept=int(bool(assigned[j]) and not missed[j]),
                       control=weight)


def display(group):
    def counts(condition):
        subset = [r for r in group if condition(r)]
        return [len(subset),sum(bool(r['issued']) for r in subset),
                sum(r['kept'] for r in subset),sum(r['control'] for r in subset)]
    masked = counts(lambda r:r['label']==r['omit'])
    known = counts(lambda r:r['label'] in names and r['label']!=r['omit'])
    hits = counts(lambda r:r['issued']==r['label'])
    unseen = counts(lambda r:r['label'] not in names)
    print(*(f'{v:g}' for v in masked+known+hits[1:]+unseen))


if __name__=='__main__':
    data = [r for c in (False,True) for o in ('none',*names) for r in panel(c,o)]
    with (here/'id-rejectpair-decisions.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
    print('panel roster date/ch masked(n issued kept control) known(n issued kept control)',
          'correct(issued kept control) unseen(n issued kept control)')
    for p in ('all','clean'):
        for omit in ('none',*names,'masked'):
            sub = [r for r in data if r['panel']==p and
                   (r['omit']==omit or (omit=='masked' and r['omit']==r['label']))]
            early = [r for r in sub if r['channel']=='0']
            print(p,omit,'2005',end=' ')
            display(early)
            if omit in ('none','masked'):
                for d,ch in sorted({(r['date'],r['channel']) for r in sub}):
                    print(p,omit,d+'/'+ch,end=' ')
                    display([r for r in sub if r['date']==d and r['channel']==ch])
            if omit=='masked':
                print('omit-day control minus kept')
                for d in sorted({r['date'] for r in early}):
                    print(d,sum(r['control']-r['kept'] for r in early if r['date']!=d))
