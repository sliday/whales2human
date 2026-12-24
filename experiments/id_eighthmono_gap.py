"""Post hoc transfer of source-corpus gap-only models."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


here = Path(__file__).resolve().parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected SHA-256 for {path}')
    with path.open() as f:
        return list(csv.DictReader(f))


def fit(train):
    x = np.array([float(r['gap']) for r in train])
    y = np.array([float(r['complete']) for r in train])
    mu,sd = x.mean(),x.std()
    design = np.column_stack([np.ones(len(x)),(x-mu)/sd])

    def loss(b):
        z = design@b
        return np.logaddexp(0,z).sum()-y@z+.5*b[1]**2,design.T@(expit(z)-y)+[0,b[1]]

    result = minimize(loss,np.zeros(2),method='BFGS',jac=True,tol=1e-10)
    assert abs(result.jac).max()<1e-6
    intercept,slope = result.x
    print('mean, sd, intercept, slope',mu,sd,intercept,slope)
    return lambda r: float(expit(intercept+slope*(float(r['gap'])-mu)/sd))


def save(kind,rows):
    with (here/f'id-eighthmono-gap-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


source = read(Path(sys.argv[1]),'8abe0479ebacd650bde3ce01fa6d8971b8360dcd8298b067c5c771c8a190157e')
controls = read(Path(sys.argv[2]),'0fb6bf0b547ca2dda458560f86b0dc8067c8177c58c3e0571d1f4bbf4c392096')
target = read(here/'id-eighthmono-decisions.csv','303248c3365331fd51d570249b1ac6c46e5603ca2af3222c9eeff535a647b795')
summary = []
for panel in ['Remote','S04']:
    print(panel)
    predict = fit([r for r in source if r['panel']==panel])
    check = max(abs(predict(r)-float(r['gap_only'])) for r in controls if r['panel']!=panel)
    print('max absolute difference',check)
    assert check<1e-6
    data = [r for r in target if r['source']==panel]
    for r in data:
        r['gap_only'] = predict(r)
    for count in ['all','1','2','3']:
        sub = [r for r in data if count=='all' or r['rows']==count]
        splits = [('all','',sub),('equal_day','',sub)]
        for d in sorted({r['day'] for r in data}):
            splits.extend([('day',d,[r for r in sub if r['day']==d]),
                           ('omit',d,[r for r in sub if r['day']!=d])])
        for scope,date,subset in splits:
            out = dict(source=panel,rows=count,scope=scope,date=date,n=len(subset),
                       complete=sum(int(r['complete']) for r in subset))
            for model in ('prior','base','aug','gap_only'):
                y = [(float(r[model])-int(r['complete']))**2 for r in subset]
                w = [1/sum(v['day']==r['day'] for v in subset) if scope=='equal_day' else 1 for r in subset]
                out[model] = float(np.average(y,weights=w)) if subset else ''
            summary.append(out)
save('decisions',target)
save('summary',summary)
