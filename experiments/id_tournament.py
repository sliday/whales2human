"""T-2224. Chronological strict all-pairs wins."""
from collections import Counter, defaultdict
import csv
from itertools import combinations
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
def write(key,rows):
    with (here/f'id-tournament-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def direct(train,query):
    a,d,b,z = y[train],day[train],block[train],x[train]
    classes = len(set(a))
    assert classes>=2
    groups = defaultdict(list)
    for i,k in enumerate(zip(a,d,b)):
        groups[k].append(i)
    w = np.empty(len(a))
    for (name,date,_),ix in groups.items():
        w[ix] = len(a)/(classes*len(set(d[a==name]))*len(set(b[(a==name)&(d==date)]))*len(ix))
    assert np.isclose(w.sum(),len(a))
    assert all(np.isclose(w[a==k].sum(),len(a)/classes) for k in set(a))
    mu = np.average(z,axis=0,weights=w)
    sd = np.sqrt(np.average((z-mu)**2,axis=0,weights=w))
    sd[np.ptp(z,axis=0)==0] = 1
    model = LogisticRegression(solver='lbfgs',C=1,max_iter=2000,tol=1e-9)
    model.fit((z-mu)/sd,a,sample_weight=w)
    return model.predict_proba((x[query]-mu)/sd)


def score():
    folds = defaultdict(list)
    for r in reference:
        folds[r['date'],r['omit']].append(r)
    for (date,omit),batch in sorted(folds.items()):
        past = day<date
        train = past&~np.isin(block,block[past&(y==omit)])
        q = np.array([pos[int(r['clip'])] for r in batch])
        names = sorted(set(y[train]))
        assert 3<=len(names)<=5 and omit not in names
        multi = direct(train,q)
        probs = {(a,b):direct(train&np.isin(y,[a,b]),q)[:,1] for a,b in combinations(names,2)}
        for i,r in enumerate(batch):
            p = {pair:v[i] for pair,v in probs.items()}
            a,b = r['pair'].split('-')
            assert abs(float(r['p_prior'])-p[a,b])<1e-12
            assert y[q[i]]==r['actual'] and r['first'] in (a,b)
            def chance(a,b):
                return p[b,a] if a>b else 1-p[a,b]
            floor = {a:min(chance(a,b) for b in names if b!=a) for a in names}
            winners = [a for a in names if floor[a]>.5]
            assert len(winners)<=1
            cycles = 0
            for u,v,w in combinations(names,3):
                loop = [chance(u,v),chance(v,w),chance(w,u)]
                cycles += int(min(loop)>.5 or max(loop)<.5)
            yield dict(date=date,omit=omit,clip=int(r['clip']),actual=r['actual'],status=r['status'],
                       pair=r['pair'],names=' '.join(names),prob=' '.join(map(str,p.values())),
                       softmax=' '.join(map(str,multi[i])),cycles=cycles,
                       ties=sum(int(v==.5) for v in p.values()),
                       class_tie=int(sum(multi[i]==multi[i].max())>1),
                       tournament=winners[0] if winners else '',minimum=max(floor.values()),
                       multi=names[multi[i].argmax()],peak=max(multi[i]),first=r['first'],
                       rerank=r['rerank'],top=float(r['top']),issue=int(bool(r['base'])))


def match(rows):
    for subset in ('all','outside','absent_pair'):
        folds = defaultdict(list)
        for r in rows:
            if subset=='outside' and r['pair']=='5560-5561':
                continue
            if subset=='absent_pair' and {'5560','5561'}<=set(r['names'].split()):
                continue
            folds[r['date'],r['omit']].append(r)
        for group in folds.values():
            n = sum(bool(r['tournament']) for r in group)
            for budget,num in [('wins',n),('low',min(n,sum(r['issue'] for r in group)))]:
                calls = {}
                ties = 0
                for rule,key in [('tournament','minimum'),('multi','peak'),('first','top'),('rerank','top')]:
                    order = sorted((r for r in group if r[rule]),key=lambda r:(-r[key],r['clip']))
                    ties += int(0<num<len(order) and order[num-1][key]==order[num][key])
                    calls[rule] = {r['clip']:r[rule] for r in order[:num]}
                for r in group:
                    out = {k:v.get(r['clip'],'') for k,v in calls.items()}
                    yield dict(subset=subset,budget=budget,**{k:r[k] for k in
                               ('date','omit','clip','actual','status','pair')},ties=ties,**out)


def summarize(data):
    groups = defaultdict(list)
    for r in data:
        groups[r['subset'],r['budget'],int(r['omit']!='none')].append(r)
    for (subset,budget,mask),rows in groups.items():
        splits = [('total',rows)]
        for date in sorted(set(r['date'] for r in rows)):
            splits.append((date,[r for r in rows if r['date']==date]))
            splits.append(('drop'+date,[r for r in rows if r['date']!=date]))
        for split,batch in splits:
            for rule in ('tournament','multi','first','rerank'):
                s = Counter()
                for r in batch:
                    ans = r[rule]
                    truth = r['actual']
                    hit = ans==truth
                    ref = r['rerank']==truth
                    k,h,a = [r['status']==z for z in ('known','hidden','natural')]
                    for key,v in dict(known=k,hidden=h,natural=a,hits=hit,wrong=k and bool(ans) and not hit,
                                      hidden_calls=h and bool(ans),natural_calls=a and bool(ans),
                                      withheld=not ans,gained=hit and not ref,lost=ref and not hit,
                                      outside=k and truth not in r['pair'].split('-'),
                                      returned=hit and truth not in r['pair'].split('-'),
                                      changed=ans!=r['rerank']).items():
                        s[key] += int(v)
                s['coverage'] = s['hits']/s['known'] if s['known'] else ''
                if split=='total' and (subset=='all' or budget=='wins'):
                    print(subset,budget,mask,rule,*list(s.values())[:-1])
                yield dict(subset=subset,budget=budget,mask=mask,split=split,rule=rule,**s)


if __name__=='__main__':
    rows = list(score())
    assert len(rows)==449
    for masked in (False,True):
        pool = [r for r in rows if (r['omit']!='none')==masked]
        print('masked',masked,'sizes',sorted(Counter(len(r['names'].split()) for r in pool).items()),
              'trials with cycle',sum(r['cycles']>0 for r in pool),'triples',sum(r['cycles'] for r in pool),
              'no winner',sum(not r['tournament'] for r in pool),'ties',sum(r['ties']+r['class_tie'] for r in pool))
    decisions = list(match(rows))
    print('cutoff ties present',any(r['ties'] for r in decisions))
    write('scores',rows)
    write('decisions',decisions)
    print('subset budget mask rule known hidden natural hits wrong hidden_calls natural_calls withheld gained lost outside returned changed')
    write('summary',list(summarize(decisions)))
