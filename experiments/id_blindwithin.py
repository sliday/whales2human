"""One paired catalogue diagnostic per day and pair with frozen earlier fits."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import importlib.util
import sys
import numpy as np

here = Path(__file__).parent
source = Path(sys.argv[3])


def check(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-blindwithin-{key}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


script = check(source/'id_blindpadding.py','8aa631085e358c64da88ec5ffd790b963242b887ce8da265f358b8bfa77ce620')
spec = importlib.util.spec_from_file_location('padding',script)
src = importlib.util.module_from_spec(spec)
spec.loader.exec_module(src)
original = src.fit
scores = []


def capture(*args):
    p = original(*args)
    assert np.all(p>0) and np.allclose(p.sum(axis=1),1)
    scores.extend(np.log(p))
    return p


src.fit = capture
groups = defaultdict(lambda:defaultdict(dict))
path = check(source/'id-blindpadding-decisions.csv','1f6f93a029c861864c0c5a2b56a0d117784d19d8c362ac341002781f0eb503f5')
with path.open() as f:
    for old,r in zip(csv.DictReader(f),src.score(),strict=True):
        assert all(old[k]==str(v) for k,v in r.items() if k!='top')
        assert abs(float(old['top'])-r['top'])<1e-5
        names = r['classes'].split()
        # The frequency forecast is identical across the date, so every log
        # contrast is zero. Retain the zero vector after intercept removal.
        lp = np.zeros(len(names)) if r['method']=='frequency' else scores.pop(0)
        if r['panel']=='main' and r['known'] and src.size[r['component']]==1:
            groups[r['day'],r['method']][r['label']][r['component']] = dict(zip(names,lp))
assert not scores


def support():
    for (d,m),group in groups.items():
        if m=='frequency':
            for n,subset in sorted(group.items()):
                yield dict(day=d,label=n,clips=len(subset),components=' '.join(sorted(subset)),rivals=len(group)-1)


def credit(z):
    return np.where(abs(z)<=1e-10,.5,(z>0).astype(float))


def bets():
    for (d,m),group in groups.items():
        for a,b in combinations(sorted(group),2):
            assert not set(group[a])&set(group[b])
            x,y = [np.array([q[a]-q[b] for q in group[n].values()]) for n in (a,b)]
            gap = x.mean()-y.mean()
            expected = credit(x[:,None]-y[None,:]).mean()
            yield dict(day=d,pair=a+'-'+b,method=m,left=len(x),right=len(y),
                       gap=gap,credit=float(credit(gap)),expected=expected)


def summary(rows):
    for method in src.methods:
        sub = [r for r in rows if r['method']==method]
        scopes = [('total','',sub)]
        for field in ('day','pair'):
            for v in sorted({r[field] for r in sub}):
                scopes.append(('omit_'+field,v,[r for r in sub if r[field]!=v]))
                scopes.append((field,v,[r for r in sub if r[field]==v]))
        for scope,v,part in scopes:
            out = {}
            for field in ('day','pair'):
                for measure in ['credit','expected']:
                    cells = defaultdict(list)
                    for r in part:
                        cells[r[field]].append(r[measure])
                    out[measure+'_'+field] = np.mean([np.mean(vals) for vals in cells.values()])
            yield dict(method=method,scope=scope,value=v,n=len(part),sum_credit=sum(r['credit'] for r in part),**out)


write('support',list(support()))
rows = list(bets())
write('contrasts',rows)
write('summary',list(summary(rows)))

# Check the bundle calculation with scalar swapped sums over all draw
# possibilities. Each combination contributes only to this expectation.
for r in rows:
    a,b = r['pair'].split('-')
    bundles = groups[r['day'],r['method']]
    gaps = [p[a]+q[b]-p[b]-q[a] for p in bundles[a].values() for q in bundles[b].values()]
    assert abs(r['gap']-sum(gaps)/len(gaps))<1e-10
    assert abs(r['expected']-sum(.5 if abs(v)<=1e-10 else int(v>0) for v in gaps)/len(gaps))<1e-10
