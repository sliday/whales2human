"""Interval contributions and cross-pair projections on S24G U 5R1."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
from itertools import product
from math import hypot, isclose
from pathlib import Path
import runpy
from statistics import mean
import sys
import tempfile

here = Path(__file__).resolve().parent
script = Path(sys.argv[2])
assert sha256(script.read_bytes()).hexdigest()=='b08f65a20c095df54b48f0fe62c1418ecd4dd7318a049138811d4b7e0cd8d835'
sys.path.insert(0,str(here))
with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
    replay = Path(tmp)/script.name
    replay.write_bytes(script.read_bytes())
    g = runpy.run_path(str(replay))
calls = g['catalog'][8,'5R1',5]
cells = [r for r in g['cells'] if (r['unit'],r['kind'],r['n'])==(8,'5R1',5)]
center,credit = g['center'],g['credit']
assert len(cells)==8


def write(label,rows):
    with (here/f'id-pairaxis-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def bundles(pair,d):
    return [[v[0] for v in calls[w][d]] for w in pair.split('_')]


def direction(pair,d):
    a,b = map(center,bundles(pair,d))
    return tuple(x-y for x,y in zip(a,b))


def unit(v):
    assert hypot(*v)>0
    return tuple(x/hypot(*v) for x in v)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def reclose(v,j):
    rest = v[:j]+v[j+1:]
    return tuple(x/sum(rest) for x in rest)


def cols(name,v):
    return {f'{name}{j}':round(z,10) for j,z in enumerate(v,1)}


dates = defaultdict(set)
for r in cells:
    dates[r['pair']].update([r['early'],r['late']])
write('directions',[dict(pair=p,day=d,**cols('difference',direction(p,d)),
                         **cols('axis',unit(direction(p,d)))) for p in dates for d in sorted(dates[p])])
records, contributions, transfer = [],[],[]
for r in cells:
    pair,d,e = r['pair'],r['early'],r['late']
    keys = dict(pair=pair,early=d,late=e)
    A,B = bundles(pair,d)
    X,Y = bundles(pair,e)
    a,b = center(A),center(B)
    v,w = direction(pair,d),direction(pair,e)

    def evaluate(transform):
        p,q = center(list(map(transform,A))),center(list(map(transform,B)))
        return mean(credit(p,q,transform(x),transform(y)) for x,y in product(X,Y))

    full = evaluate(lambda x:x)
    assert full==r['shape']
    records.append(dict(**keys,shape=full,duration=r['duration'],
                        **cols('only',[evaluate(lambda x:(x[j],)) for j in range(4)]),
                        **cols('drop',[evaluate(lambda x:reclose(x,j)) for j in range(4)])))
    costs = []
    for j in range(4):
        correct = mean((a[j]-x[j])**2+(b[j]-y[j])**2 for x,y in product(X,Y))
        swapped = mean((b[j]-x[j])**2+(a[j]-y[j])**2 for x,y in product(X,Y))
        assert isclose(swapped-correct,2*v[j]*w[j],abs_tol=1e-14)
        costs.append((correct,swapped,swapped-correct))
    contributions.append(dict(**keys,cosine=dot(unit(v),unit(w)),
                              **{k:x for label,vec in zip(('correct','swapped','delta'),zip(*costs))
                                 for k,x in cols(label,vec).items()}))
    for donor in sorted(set(dates)-{pair}):
        days = sorted(t for t in dates[donor] if t<d)
        if not days:
            continue
        axis = unit(center([direction(donor,t) for t in days]))
        result = evaluate(lambda x:(dot(axis,x),))
        assert result==evaluate(lambda x:(-dot(axis,x),))
        transfer.append(dict(**keys,donor=donor,donor_days=len(days),latest=max(days),
                             shared=len(set(pair.split('_')) & set(donor.split('_'))),
                             projection=result,shape=full,duration=r['duration'],
                             ref_cosine=dot(axis,unit(v)),target_cosine=dot(axis,unit(w)),
                             **cols('donor_axis',axis)))
write('cells',records)
write('costs',contributions)
write('transfer',transfer)
summary = []
for panel in ['all','others',*dates]:
    sub = [r for r in records if panel=='all' or panel==r['pair'] or
           (panel=='others' and r['pair']!='5562_6058')]
    summary.append(dict(panel=panel,days=len({r['late'] for r in sub}),cells=len(sub),
                        **{k:g['avg'](sub,'late',k) for k in records[0] if k not in keys}))
write('summary',summary)
