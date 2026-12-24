"""Exact within-cell allocation with abstentions mobile on all S01 queries."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import comb, factorial, prod
from fractions import Fraction
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest()=='c4859878e435ef8f389be4e15e67be034dc8e43b22db98334488d73ffdf1ed39'
with path.open() as stream:
    queries = list(csv.DictReader(stream))
assert len(queries)==2676 and sum(int(r['stable']) for r in queries)==73


def write(label,records):
    with (here/f'id-offerslots-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def distribution(rows):
    counts = Counter(v['output'] for v in rows)
    labels = sorted(counts)
    n = len(rows)
    issued = n-counts['']
    unknown = sum(v['known']=='0' for v in rows)
    @lru_cache(None)
    def walk(left):
        if not any(left):
            return Counter({0:1})
        r = rows[-sum(left)]
        out = Counter()
        for idx,c in enumerate(left):
            if c:
                delta = int(labels[idx]==r['name'])
                for hits,num in walk(left[:idx]+(c-1,)+left[idx+1:]).items():
                    out[hits+delta]+=num
        return out
    hits = walk(tuple(counts[i] for i in labels)) if issued else Counter({0:1})
    factor = factorial(issued)//prod(factorial(c) for i,c in counts.items() if i)
    errors = Counter({k:factor*comb(unknown,k)*comb(n-unknown,issued-k)
                      for k in range(max(0,issued+unknown-n),min(issued,unknown)+1)})
    assert hits.total()==errors.total()==factor*comb(n,issued)
    assert sum(k*v for k,v in hits.items())*n==sum(counts[v['name']] for v in rows)*hits.total()
    assert sum(k*v for k,v in errors.items())*n==unknown*issued*errors.total()
    return hits,errors


def convolution(values):
    out = Counter({0:1})
    for dist in values:
        result = Counter()
        for a,p in out.items():
            for b,q in dist.items():
                result[a+b]+=p*q
        out = result
    return out


def describe(items):
    result = dict(queries=sum(r['queries'] for r in items),cells=len(items),
                  active=sum(r['issues']>0 for r in items),issues=sum(r['issues'] for r in items),
                  dates=len({r['day'] for r in items}),active_days=len({r['day'] for r in items if r['issues']}),
                  fixed_slot_expectation=sum(r['fixed'] for r in items))
    for label in ('hit','open'):
        key = label+'_dist'
        dist = convolution(r[key] for r in items)
        obs = sum(r[label] for r in items)
        tail = sum(v for k,v in dist.items() if (k>=obs if label=='hit' else k<=obs))
        result[label] = obs
        result[label+'_expected'] = sum(k*v for k,v in dist.items())/dist.total()
        result[label+'_min'] = min(dist)
        result[label+'_max'] = max(dist)
        result[label+'_cells'] = sum(len(r[key])>1 for r in items)
        result[label+'_dates'] = len({r['day'] for r in items if len(r[key])>1})
        result[label+'_tail'] = tail/dist.total()
        result[label+'_fraction'] = str(Fraction(tail,dist.total()))
    return result


summary,cells,contrib = [],[],[]
for panel in ('all','without_id','without_offer'):
    groups = defaultdict(list)
    for r in queries:
        if panel=='without_id' and r['name']=='5562':
            continue
        label = r['winner'] if int(r['stable']) else ''
        if panel=='without_offer' and label=='5562':
            label = ''
        groups[r['day'],r['unit'],r['kind'],r['n']].append(dict(r,output=label))
    parts = []
    effects = defaultdict(Counter)
    for (d,u,t,n),sub in sorted(groups.items()):
        selected = [r for r in sub if r['output']]
        frequencies = Counter(r['output'] for r in selected)
        k = len(selected)
        hits,errors = distribution(sub)
        block = dict(day=d,queries=len(sub),issues=k,hit_dist=hits,open_dist=errors,
                     hit=sum(r['name']==r['output'] for r in selected),
                     open=sum(r['known']=='0' for r in selected),
                     fixed=sum(frequencies[r['name']] for r in selected)/k if k else 0)
        parts.append(block)
        cells.append(dict(panel=panel,day=d,unit=u,kind=t,n=n,**describe([block])))
        for r in sub:
            observed = bool(r['output'])
            unknown = r['known']=='0'
            effects['truth',r['name']].update(issued=int(observed),expected=k/len(sub),
                hit=int(r['name']==r['output']),expected_hit=frequencies[r['name']]/len(sub),
                open=int(observed and unknown),expected_open=unknown*k/len(sub))
        for label,count in frequencies.items():
            effects['winner',label].update(issued=count,expected=count,
                hit=sum(r['name']==label==r['output'] for r in sub),
                expected_hit=count*sum(r['name']==label for r in sub)/len(sub),
                open=sum(r['output']==label and r['known']=='0' for r in sub),
                expected_open=count*sum(r['known']=='0' for r in sub)/len(sub))
    for (scope,name),v in sorted(effects.items()):
        contrib.append(dict(panel=panel,scope=scope,name=name,**v))
    summary.append(dict(panel=panel,scope='all',date='',**describe(parts)))
    summary.append(dict(panel=panel,scope='variable',date='',**describe(
        [r for r in parts if len(r['hit_dist'])>1 or len(r['open_dist'])>1])))
    for d in sorted({v['day'] for v in parts}):
        for scope in ('day','omit'):
            summary.append(dict(panel=panel,scope=scope,date=d,**describe(
                [r for r in parts if (r['day']==d)==(scope=='day')])))
write('summary',summary)
write('cells',cells)
write('contributions',contrib)
