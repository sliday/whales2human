"""Cross-check full-clip retrieval with two disjoint votes per query."""
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
names = ('5560','5561','5703','5727')
base = here/'id-pooledlag-features.csv'
assert sha256(base.read_bytes()).hexdigest()=='3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
with base.open() as f:
    rows = list(csv.DictReader(f))
with (here/'id-crosswindow-costs.csv').open() as f:
    views = {(r['panel'],r['clip'],r['view']):r for r in csv.DictReader(f)}


def distance(prefix,start):
    x = np.array([[float(r[prefix+str(j)]) for j in range(start,start+30)] for r in rows])
    x -= x.mean(1,keepdims=True)
    norms = np.linalg.norm(x,axis=1,keepdims=True)
    x /= np.where(norms==0,1,norms)
    return 1-np.clip(x@x.T,-1,1)


lag = np.array([float(r['x39']) for r in rows])
cost = np.log1p(abs(lag[:,None]-lag))+distance('x',9)+distance('c',0)


def match(group,flag,control):
    issued = [r for r in group if r['issued']]
    n = sum(r[flag] for r in group)
    cut = sorted((r['slack'] for r in issued),reverse=True)[n-1] if n else np.inf
    ties = sum(r['slack']==cut for r in issued)
    weight = (n-sum(r['slack']>cut for r in issued))/max(1,ties)
    for r in group:
        r[control] = weight if r['slack']==cut else float(r['slack']>cut)
    assert abs(sum(r[control] for r in group)-n)<1e-10


def score(panel,omit):
    selected = [i for i,r in enumerate(rows) if panel=='all' or r['clean']=='1']
    refs = {k:[i for i in selected if rows[i]['day']=='2005-01-23'
               and rows[i]['label']==k] for k in names if k!=omit}
    limits = {}
    for k,g in refs.items():
        within = cost[np.ix_(g,g)]
        np.fill_diagonal(within,np.nan)
        limits[k] = np.quantile(np.nanmedian(within,axis=1),.90,method='inverted_cdf')
    data = []
    for i in selected:
        r = rows[i]
        if r['day']=='2005-01-23':
            continue
        (a,name),(b,_) = sorted((np.median(cost[i,g]),k) for k,g in refs.items())[:2]
        slack = min(limits[name]-a,b-a-.25)
        issued = name if slack>=0 else ''
        row = dict(panel=panel,omit=omit,date=r['day'],clip=r['clip'],label=r['label'],
                   issued=issued,slack=slack)
        for view in ('first','last','odd','even'):
            scores = views[panel,r['clip'],view]
            (u,vote),(v,_) = sorted((float(scores[k]),k) for k in refs)[:2]
            row[view] = vote if u<v else ''
        row.update(kept=int(bool(issued) and issued==row['first']==row['last']),
                   control=0,alternate=int(bool(issued) and issued==row['odd']==row['even']),
                   alt_control=0)
        data.append(row)
    for d in sorted({r['date'] for r in data}):
        day = [r for r in data if r['date']==d]
        match(day,'kept','control')
        match(day,'alternate','alt_control')
    return data


def totals(title,group):
    counts = [len(group),sum(bool(r['issued']) for r in group)]
    counts.extend(sum(r[key] for r in group) for key in ('kept','control','alternate','alt_control'))
    print(title,*(f'{n:g}' for n in counts))


data = [r for p in ('all','clean') for o in ('none',*names) for r in score(p,o)]
with (here/'id-crosswindow-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)
for p in ('all','clean'):
    print(p,'n issued kept control alternate alt_control')
    full = [r for r in data if r['panel']==p and r['omit']=='none']
    masked = [r for r in data if r['panel']==p and r['omit']==r['label']]
    for d in ['total']+sorted({r['date'] for r in full}):
        q = [r for r in full if d=='total' or r['date']==d]
        totals(d+' known',[r for r in q if r['label'] in names])
        totals(d+' hit',[r for r in q if r['label']==r['issued']])
        totals(d+' 5130',[r for r in q if r['label']=='5130'])
        totals(d+' masked',[r for r in masked if d=='total' or r['date']==d])
        if d!='total':
            totals('without '+d+' masked',[r for r in masked if r['date']!=d])
    for name in names:
        totals(name+' masked',[r for r in masked if r['label']==name])
