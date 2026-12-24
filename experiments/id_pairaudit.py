"""One hypothetical exchange and a training-only queue for checking pairs."""
from collections import defaultdict, Counter
import csv
from fractions import Fraction
from hashlib import sha256
from math import fsum, sqrt
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def save(name,rows):
    with (here/f'id-pairaudit-{name}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


anchors = read(root/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
edges = read(root/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
rows = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
table = {int(r['clip']):r for r in rows}
clocks = defaultdict(set)
for r in anchors:
    clocks[int(r['component'])].add(int(r['clip']))
blocks = {i:{i} for i in table}
for r in edges:
    union = blocks[int(r['a'])] | blocks[int(r['b'])]
    for i in union:
        blocks[i] = union
common = sorted({tuple(sorted(v)) for v in clocks.values()} & {tuple(sorted(v)) for v in blocks.values()})
pairs = [v for v in common if len(v)==2 and table[v[0]]['label']!=table[v[1]]['label']]
assert len(pairs)==37


def distance(i,j):
    a,b = [[float(table[k][f'x{p}']) for p in range(9,39)] for k in (i,j)]
    scale = sqrt(fsum(v*v for v in a)*fsum(v*v for v in b))
    assert scale>0
    return 1-fsum(u*v for u,v in zip(a,b))/scale


def keep(scores,budget):
    cutoff = sorted(scores,reverse=True)[budget-1]
    frac = (budget-sum(v>cutoff for v in scores))/scores.count(cutoff)
    out = [frac if v==cutoff else float(v>cutoff) for v in scores]
    assert abs(sum(out)-budget)<1e-10
    return out


def schedule(date,omit):
    train = {i:r for i,r in table.items() if r['day']!=date and r['label']!=omit}
    cells = defaultdict(set)
    dates = defaultdict(set)
    for i,r in train.items():
        cells[r['label'],r['day']].add(min(blocks[i]))
        dates[r['label']].add(r['day'])

    def share(i):
        d,a = train[i]['day'],train[i]['label']
        return Fraction(1,len(dates[a])*len(cells[a,d]))

    options = [(i,j) for i,j in pairs if i in train and j in train]
    n = len(options)
    k = (n+3)//4
    mass = [share(i)+share(j) for i,j in options]
    dist = [distance(i,j) for i,j in options]
    assert all(distance(i,j)==distance(j,i) for i,j in options)
    for (i,j),v,u,s,a in zip(options,mass,dist,keep(mass,k),keep(dist,k)):
        yield dict(date=date,omit=omit,swap=i,second=j,options=n,budget=k,
                   share=str(v),distance=u,structural=s,acoustic=a,uniform=k/n)


def queues():
    for d in sorted({r['day'] for r in rows}):
        days = defaultdict(set)
        for r in rows:
            if r['day']!=d:
                days[r['label']].add(r['day'])
        eligible = {r['label'] for r in rows if r['day']==d and len(days[r['label']])>=2}
        if len(eligible)>=2:
            for omit in sorted(eligible):
                yield from schedule(d,omit)


choices = list(queues())
assert len(choices)==302
save('queues',choices)

# No decision table is loaded until all queues are frozen.
index = {(r['date'],r['omit'],r['swap']):r for r in choices}
decisions = read(root/'id-labelswap-decisions.csv','2411b9a25e1e06e58288b7eab4d86591b120ca957ae79924610e00878e187de6')
assert len(decisions)==10592
units = defaultdict(set)
for r in decisions:
    key = r['date'],r['omit'],int(r['swap'])
    q = index[key]
    assert (q['swap'],q['second'],q['options'])==tuple(int(r[k]) for k in ('first','second','options'))
    assert r['label']==table[int(r['clip'])]['label']
    r['q'] = q
    a,b,y = r['base'],r['refit'],r['label']
    status = r['omit']==y
    units[r['block'],status].add((r['clip'],r['omit']))
    r['status'] = status
    r['new_bad'] = bool(b and b!=y and b!=a)
    r['lost'] = a==y and a!=b
    r['gained'] = b==y and a!=b
    r['averted'] = bool(a and a!=y and b in ('',y))
    r['bad'] = bool(b and b!=y)
    r['base_bad'] = bool(a and a!=y)
    r['hit'] = b==y
    r['base_hit'] = a==y
assert len(units)==288 and sum(map(len,units.values()))==583


def summarize(scope,subset,component=False):
    for method in ('uniform','structural','acoustic'):
        totals = defaultdict(list)
        for r in subset:
            q = r['q']
            p = q[method]
            w = 1/q['options']
            if component:
                w /= len(units[r['block'],r['status']])
            if r['new_bad']:
                totals['new_bad'].append(w)
                totals['caught_bad'].append(w*p)
                totals['caught_missing' if r['status'] else 'caught_known'].append(w*p)
            for k in ('lost','gained','averted'):
                if r[k]:
                    totals[k].append(w)
                    totals['caught_'+k].append(w*p)
            if r['bad'] or r['base_bad']:
                totals['false' if r['status'] else 'wrong'].append(w*((1-p)*r['bad']+p*r['base_bad']))
            if r['hit'] or r['base_hit']:
                totals['hits'].append(w*((1-p)*r['hit']+p*r['base_hit']))
        fields = 'new_bad caught_bad caught_missing caught_known lost caught_lost gained caught_gained averted caught_averted false wrong hits'.split()
        yield dict(scope=scope,method=method,**{k:round(fsum(totals[k]),9) for k in fields})


def reports():
    yield from summarize('all',decisions)
    yield from summarize('components',decisions,True)
    # Omit an exchanged block's contributions, keeping selections and weights fixed.
    for field in ('date','block','swap'):
        for value in sorted({r[field] for r in decisions}):
            yield from summarize(f'omit_{field}_{value}',[r for r in decisions if r[field]!=value])
            if field=='date':
                yield from summarize('only_'+value,[r for r in decisions if r[field]==value])


save('summary',list(reports()))
