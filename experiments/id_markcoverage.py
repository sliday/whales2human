"""Historical name support after a hypothetical one-block deletion."""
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
    with (here/f'id-markcoverage-{key}.csv').open('w') as f:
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
    scores, votes = [], []
    for k in names:
        by_day = []
        for u in sorted(set(t[a==k])):
            take = (a==k)&(t==u)
            by_day.append(np.average(prob[:,take],weights=1./size[take],axis=1))
        scores.append(np.mean(by_day,axis=0))
        votes.append(np.sum(np.array(by_day)>=.80,axis=0))
    ranked = np.array(scores).T
    return names,ranked,np.array(votes).T




def support(train,name):
    ix = train&(y==name)
    days = set(day[ix])
    dates = len(days)
    blocks = set(block[ix])
    surviving = min((len(set(day[ix&(block!=b)])) for b in blocks),default=0)
    assert (surviving>=2)==(dates>=3 or (dates==2 and all(len(set(block[ix&(day==d)]))>=2 for d in days)))
    return dates,len(blocks),surviving


pure = np.array([len(set(y[block==b]))==1 for b in block])
modes = ['original','two','three','daily','robust','pure','score','margin']
decisions,rosters = [],[]
ties = 0
for (date,omit),batch in sorted(folds.items()):
    past = day<date
    train = past&~np.isin(block,block[past&(y==omit)])
    q = np.array([pos[int(r['clip'])] for r in batch])
    names,scores,votes = daily(train,q)
    info = {}
    for a in sorted(set(y)):
        count,blocks,left = support(train,a)
        n_pure,b_pure,left_pure = support(train&pure,a)
        info[a] = count,left>=2,left_pure>=2
        rosters.append(dict(date=date,omit=omit,name=a,dates=count,blocks=blocks,min_dates=left,
                            pure_dates=n_pure,pure_blocks=b_pure,pure_min=left_pure))
    size = sum(v[1] for v in info.values())
    clean = sum(v[2] for v in info.values())
    for baseline in ('gate','base'):
        pool = []
        for j,r in enumerate(batch):
            s = scores[j]
            i,k = np.argsort(-s)[:2]
            assert names[i]==r['first'] and abs(s[i]-float(r['top']))<1e-10
            assert abs(s[i]-s[k]-float(r['gap']))<1e-10
            assert r['actual']==y[q[j]] and (r['actual'] in names)==(r['status']=='known')
            truth,leader = info[r['actual']],info[r['first']]
            orig = r[baseline]
            assert not orig or orig==r['first']
            row = dict(date=date,omit=omit,clip=r['clip'],baseline=baseline,actual=r['actual'],
                       status=r['status'],leader=r['first'],top=r['top'],gap=r['gap'],
                       eligible=size,eligible_pure=clean,true_days=truth[0],true_robust=int(truth[1]),
                       true_pure=int(truth[2]),leader_days=leader[0],leader_robust=int(leader[1]),
                       leader_pure=int(leader[2]),votes=votes[j,i],original=orig,
                       two=orig if leader[0]>=2 else '',three=orig if leader[0]>=3 else '',
                       daily=orig if votes[j,i]>=2 else '',robust=orig if leader[1] else '',
                       pure=orig if leader[2] else '')
            pool.append(row)
        quota = sum(bool(d['robust']) for d in pool)
        for key,method in [('top','score'),('gap','margin')]:
            order = sorted((d for d in pool if d['original']),key=lambda d:(-float(d[key]),int(d['clip'])))
            ties += int(0<quota<len(order) and float(order[quota-1][key])==float(order[quota][key]))
            keep = {d['clip'] for d in order[:quota]}
            for d in pool:
                d[method]=d['original'] if d['clip'] in keep else ''
        decisions.extend(pool)
write('rosters',rosters)
write('queries',decisions)
print('folds, boundary ties',len(folds),ties)
out = []
for masked in (0,1):
    for base in ('gate','base'):
        rows = [r for r in decisions if (r['omit']!='none')==masked and r['baseline']==base]
        groups = [('all',rows)]
        for field in ('date','omit','actual','status'):
            for v in sorted(set(r[field] for r in rows)):
                groups.append((field+'='+v,[r for r in rows if r[field]==v]))
                if field=='date':
                    groups.append(('drop='+v,[r for r in rows if r[field]!=v]))
        print('masked baseline n true robust pure leader robust pure options pure_options',masked,base,len(rows),
              *[sum(r[k] for r in rows) for k in ('true_robust','true_pure','leader_robust','leader_pure')],
              *[sorted(Counter(r[k] for r in rows).items()) for k in ('eligible','eligible_pure')])
        print('rule issued hits known_error natural hidden abstain')
        for tag,sub in groups:
            for rule in modes:
                issued = [r for r in sub if r[rule]]
                hits = sum(r['actual']==r[rule] for r in issued)
                errors = [sum(r['actual']!=r[rule] and r['status']==s for r in issued) for s in ('known','natural','hidden')]
                assert len(issued)==hits+sum(errors)
                out.append(dict(masked=masked,baseline=base,scope=tag,n=len(sub),rule=rule,
                    true_robust=sum(r['true_robust'] for r in sub),true_pure=sum(r['true_pure'] for r in sub),
                    leader_robust=sum(r['leader_robust'] for r in sub),leader_pure=sum(r['leader_pure'] for r in sub),
                    options0=sum(r['eligible']==0 for r in sub),options1=sum(r['eligible']==1 for r in sub),
                    issued=len(issued),hits=hits,wrong=errors[0],natural=errors[1],hidden=errors[2],
                    abstain=len(sub)-len(issued)))
                if tag=='all':
                    print(rule,len(issued),hits,*errors,len(sub)-len(issued))
write('summary',out)
