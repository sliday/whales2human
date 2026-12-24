"""Post hoc controls for T-2255. Keep original held-out predictions unchanged."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit

here = Path(__file__).parent.resolve()
table = Path(sys.argv[1])
if sha256(table.read_bytes()).hexdigest()!='7867614aa0a6d5525cefd87dff5c42ede25255d78aba85e30448d6c9c63aa98b':
    raise ValueError(table)


def key(r):
    return r['panel'],r['file'],r['start']


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-eighthpeak-controls-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def predict(x,y,train):
    # Newton iterations on the same L2-penalized summed loss.
    mu,sd = x[train].mean(0),x[train].std(0)
    z = np.column_stack((np.ones(len(x)),(x-mu)/np.where(sd==0,1,sd)))
    fit = z[train]
    b = np.zeros(z.shape[1])
    penalty = np.eye(len(b))
    penalty[0,0] = 0
    for _ in range(50):
        p = expit(fit@b)
        grad = fit.T@(p-y[train])+penalty@b
        hessian = fit.T@((p*(1-p))[:,None]*fit)+penalty
        b -= np.linalg.solve(hessian,grad)
        if max(abs(grad))<1e-10:
            break
    assert max(abs(grad))<1e-10
    return expit(z[~train]@b)


def evaluate(rows):
    for method in ('confidence',*models):
        scores = np.array([r['confidence']*(1 if method=='confidence' else r[method]) for r in rows])
        y = np.array([r['complete'] for r in rows])
        error = '' if method=='confidence' else float(np.mean([(r[method]-r['complete'])**2 for r in rows]))
        w = np.zeros(len(rows))
        issued = [i for i,r in enumerate(rows) if r['issued']]
        for i in issued:
            ranks = scores[[j for j in issued if rows[j]['day']==rows[i]['day']]]
            w[i] = np.clip((len(ranks)/2-np.sum(ranks>scores[i]))/np.sum(ranks==scores[i]),0,1)
        n = w.sum()
        assert n==len(issued)/2
        hit = float(w@np.array([r['exact'] for r in rows]))
        incomplete = float(w@(1-y))
        yield dict(model=method,n=len(rows),small=int(len(rows)<20),brier=error,kept=n,exact=hit,
                   exact_share=hit/n if n else '',incomplete=incomplete,other=n-hit-incomplete)


models = dict(base=['ratio'],aug=['ratio','gap'],gap_only=['gap'],duration_only=['duration'],
              duration_base=['duration','ratio'],duration_aug=['duration','ratio','gap'])
extras = {key(r):r for r in load(table)}
data = load(here/'id-eighthpeak-decisions.csv')
assert len(extras)==len(data)==537 and set(extras)==set(map(key,data))
rows = []
for r in data:
    c = extras[key(r)]
    assert int(c['incomplete'])==1-int(r['complete']) and c['day']==r['day']
    item = {k:r[k] for k in ('panel','file','day','start')}
    item.update({k:float(r[k]) for k in ('ratio','gap','confidence','base','aug')})
    item.update({k:int(r[k]) for k in ('issued','complete','exact')})
    fs = 96000 if r['panel']=='Remote' else 60000
    item.update(clean=int(c['extra_count']=='0'),duration=(int(r['hi'])-int(r['lo'])+1)/fs)
    rows.append(item)

summary = []
for panel in ('Remote','S04'):
    train = np.array([r['panel']!=panel for r in rows])
    test = [r for r in rows if r['panel']==panel]
    for name,cols in models.items():
        p = predict(np.array([[r[k] for k in cols] for r in rows]),np.array([r['complete'] for r in rows]),train)
        for r,v in zip(test,p,strict=True):
            if name in r:
                assert abs(v-r[name])<1e-7
            else:
                r[name] = v
    for subset in ('all','clean'):
        batch = [r for r in test if subset=='all' or r['clean']]
        for skip in ['none',*sorted(set(r['day'] for r in batch))]:
            use = [r for r in batch if r['day']!=skip]
            for t in evaluate(use):
                if skip=='none':
                    print(panel,subset,*t.values())
                summary.append(dict(panel=panel,subset=subset,omitted=skip,**t))
write('decisions',rows)
write('summary',summary)
