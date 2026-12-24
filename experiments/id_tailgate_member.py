"""Member ranks after augmenting each label's enrollment with a query."""
from pathlib import Path
from itertools import combinations
from collections import Counter
import csv
import sys
here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_tailgate import names,cache,first

with cache.open() as f:
    rows = [r for r in csv.DictReader(f) if r['panel']=='all' and r['method']=='profile']
queries = [r for r in rows if r['date']!=first]
rankfile = here/'id-tailgate-member.csv'


def export(folder):
    import numpy as np
    raw = []
    for suffix in ('features','absent'):
        with (folder/f'id-pooledlag-{suffix}.csv').open() as f:
            raw.extend(csv.DictReader(f))
    assert [(r['clip'],r.get('channel','0'),r['label']) for r in raw]==[
        (r['clip'],r['channel'],r['label']) for r in rows]
    lag = np.array([float(r['x39']) for r in raw])
    d = np.log1p(abs(lag[:,None]-lag))
    for prefix,start in [('x',9),('c',0)]:
        v = np.array([[float(r[prefix+str(k)]) for k in range(start,start+30)] for r in raw])
        v -= v.mean(1,keepdims=True)
        length = np.linalg.norm(v,axis=1,keepdims=True)
        u = v/np.where(length>0,length,1)
        d += 1-np.clip(u@u.T,-1,1)
    np.fill_diagonal(d,np.nan)
    with rankfile.open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['clip','channel',*names])
        for i,r in enumerate(rows):
            if r['date']==first:
                continue
            ranks = []
            for label in names:
                idx = [j for j,s in enumerate(rows) if s['date']==first and s['label']==label]+[i]
                cost = np.nanmedian(d[np.ix_(idx,idx)],axis=1)
                assert abs(cost[-1]-float(r[label]))<1e-10
                ranks.append(float((cost>=cost[-1]).mean()))
            writer.writerow([r['clip'],r['channel'],*ranks])


if len(sys.argv)>1:
    export(Path(sys.argv[1]))
with rankfile.open() as f:
    ranks = {(r['clip'],r['channel']):r for r in csv.DictReader(f)}
assert len(ranks)==len(queries)==179


def pick(q,gallery,method):
    choices = sorted((float(q[n]),n) for n in gallery)
    best,name = choices[0]
    if best==choices[1][0]:
        return None
    if method!='member':
        negatives = [min(float(r[n]) for n in gallery) for r in rows
                     if r['date']==first and r['label'] not in gallery]
        if (1+sum(v<=best for v in negatives))/(1+len(negatives))>.10:
            return None
    if method!='original' and float(ranks[q['clip'],q['channel']][name])<=.10:
        return None
    return name


def report(label,data,gallery,method):
    stats = Counter()
    for r in data:
        call = pick(r,gallery,method)
        if r['label'] in gallery:
            stats['known']+=1
            stats['withheld' if call is None else 'hit' if call==r['label'] else 'wrong']+=1
            if len(gallery)==4:
                other = [k for k in gallery if k!=r['label']]
                stats['masked']+=int(pick(r,other,method) is not None)
        else:
            group = 'ch'+r['channel'] if r['channel']!='0' else 'new' if r['label']=='5130' else 'other'
            stats[group]+=1
            stats[group+'Call']+=int(call is not None)
    print(label,method,*[stats[k] for k in fields])


fields = 'known hit wrong withheld masked other otherCall new newCall ch1 ch1Call ch2 ch2Call'.split()
print('gallery method',*fields)
for gallery in combinations(names,2):
    for method in ('original','member','joint'):
        report('/'.join(gallery),queries,gallery,method)
report('full',queries,names,'member')
for key in ('date','label'):
    for value in sorted({r[key] for r in queries}):
        report(value,[r for r in queries if r[key]==value],names,'member')
