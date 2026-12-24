"""Chronological crop-margin leakage audit on mapped catalogue clips."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax,log_softmax

here = Path(__file__).parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-blindpadding-{key}.csv').open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def fit(x,y,w,test):
    mu = np.average(x,axis=0,weights=w)
    sd = np.sqrt(np.average((x-mu)**2,axis=0,weights=w))
    use = np.ptp(x,axis=0)>0
    def transform(v):
        return np.column_stack([np.ones(len(v)),(v[:,use]-mu[use])/sd[use]])
    design = transform(x)
    n = design.shape[1]
    truth = np.eye(y.max()+1)[y]
    def objective(b):
        beta = b.reshape(n,-1)
        logs = log_softmax(design@beta,axis=1)
        gradient = design.T@((np.exp(logs)-truth)*w[:,None])
        gradient[1:] += beta[1:]
        return .5*np.sum(beta[1:]**2)-np.sum(logs*truth*w[:,None]),gradient.ravel()
    result = minimize(objective,np.zeros(n*truth.shape[1]),method='L-BFGS-B',jac=True,
                      options=dict(ftol=1e-14,gtol=1e-9,maxiter=3000))
    assert result.success and np.max(abs(result.jac))<1e-4
    return softmax(transform(test)@result.x.reshape(n,-1),axis=1)


clips = read(Path(sys.argv[1]),'c4e5529886e06ecc5d2e9e3eba63c919559077742224004da3b206db6434dee8')
anchors = read(Path(sys.argv[2]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
freq = Counter(r['window'] for r in anchors)
drop = {r['clip'] for r in anchors if freq[r['window']]>1}
indices = defaultdict(list)
for r in anchors:
    indices[r['clip']].append(int(r['local']))
size = Counter(r['component'] for r in clips)
assert len({(r['component'],r['day']) for r in clips})==len(size)
data = [r for r in clips if r['clip'] not in drop]
assert len(data)==201
for r in data:
    t = indices[r['clip']]
    r['count'] = len(t)
    r['duration'] = max(t)-min(t)
    assert int(r['before'])+int(r['after'])+r['duration']+1==int(r['length'])
    for j in range(9,40):
        r[f'x{j}'] = meta[r['clip']][f'x{j}']
columns = ['length','count','duration','before','after']
margins = ['before','after']
acoustic = [f'x{j}' for j in range(9,40)]
methods = dict(frequency=[],**{k:[k] for k in columns},margins=margins,base=['count','duration'],
               geometry=['count','duration']+margins,acoustic=acoustic,augmented=acoustic+margins)


def score():
    for panel in ['main','single']:
        sub = [r for r in data if panel=='main' or size[r['component']]==1]
        for date in sorted({r['day'] for r in sub}):
            train = [r for r in sub if r['day']<date]
            test = [r for r in sub if r['day']==date]
            labels = sorted({r['label'] for r in train})
            if len(labels)<2:
                print(panel,date,'unsupported',len(test))
                continue
            sizes = Counter(r['component'] for r in train)
            w = np.array([1/sizes[r['component']] for r in train])
            y = np.array([labels.index(r['label']) for r in train])
            for method,cols in methods.items():
                def matrix(rows):
                    return np.array([[float(r[k]) for k in cols] for r in rows])
                if cols:
                    probs = fit(matrix(train),y,w,matrix(test))
                else:
                    probs = np.tile(np.bincount(y,weights=w)/w.sum(),(len(test),1))
                for r,p in zip(test,probs):
                    win = labels[int(np.argmax(p))]
                    yield dict(panel=panel,day=date,method=method,component=r['component'],clip=r['clip'],
                               training=len(train),classes=' '.join(labels),label=r['label'],
                               known=int(r['label'] in labels),winner=win,hit=int(win==r['label']),
                               tied=int(sum(p==p.max())>1),top=p.max(),issue=int(p.max()>=.8))


def summary(rows):
    for panel in ('main','single'):
        for method in methods:
            sub = [r for r in rows if r['method']==method and r['panel']==panel]
            scopes = [('total','',sub)]
            for d in sorted({r['day'] for r in sub}):
                scopes += [('day',d,[r for r in sub if r['day']==d]),('omit',d,[r for r in sub if r['day']!=d])]
            for scope,v,part in scopes:
                for known in [1,0]:
                    group = [r for r in part if r['known']==known]
                    if not group:
                        continue
                    def balanced(key):
                        cells = defaultdict(list)
                        for r in group:
                            cells[r[key]].append(r['hit'])
                        return np.mean([np.mean(vals) for vals in cells.values()])
                    yield dict(panel=panel,method=method,scope=scope,value=v,known=known,n=len(group),
                               hits=sum(r['hit'] for r in group),wrong=sum(1-r['hit'] for r in group),
                               ties=sum(r['tied'] for r in group),equal_day=balanced('day'),equal_component=balanced('component'),
                               issued_correct=sum(r['hit']*r['issue'] for r in group),
                               issued_wrong=sum((1-r['hit'])*r['issue'] for r in group),
                               withheld=sum(1-r['issue'] for r in group))


if __name__=='__main__':
    rows = list(score())
    write('decisions',rows)
    write('summary',list(summary(rows)))
