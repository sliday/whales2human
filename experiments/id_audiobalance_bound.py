"""Upper bounds from rounded dual feasible covers, checked with integer arithmetic."""
from pathlib import Path
import sys
import csv
import numpy as np
from scipy.optimize import linprog

here = Path(__file__).resolve().parent
def read(p):
    with open(p) as f:
        return list(csv.DictReader(f))

meta = {r['clip']:r['component'] for r in read(sys.argv[1])}
rows = read(sys.argv[2])
near = read(here/'id-audiobalance-near.csv')
result = []
for panel in ('original','screen'):
    banned = {r[k] for r in near if r['same_day']=='1' for k in ('a','b')} if panel=='screen' else set()
    pool = [r for r in rows if not banned.intersection((r['query'],r['same'],r['rival']))]
    triples = [tuple(meta[r[k]] for k in ('query','same','rival')) for r in pool]
    coords = sorted(set().union(*triples))
    mat = np.array([[int(c in t) for c in coords] for t in triples])
    for key in ('size','level_min','level_max','shape_min','shape_max'):
        if key=='size':
            w = np.ones(len(pool),dtype=int)
            a,c,bounds = mat,np.ones(len(coords)),(0,None)
        else:
            score,side = key.split('_')
            diff = np.array([float(r['profile'])-float(r[score]) for r in pool])
            assert np.all(diff==np.rint(diff))
            w = diff.astype(int)*(1 if side=='max' else -1)
            a = np.column_stack((mat,np.ones(len(pool),dtype=int)))
            c = np.r_[np.ones(len(coords)),n]
            bounds = [(0,None)]*len(coords)+[(None,None)]
        fit = linprog(c,A_ub=-a,b_ub=-w,bounds=bounds)
        assert fit.success
        z = np.ceil(fit.x*10000).astype(int)
        assert min(z[:len(coords)])>=0 and np.all(a@z>=w*10000)
        bound = int(c.astype(int)@z)//10000
        if key=='size':
            n = bound
        print(panel,key,fit.fun,bound)
        result.append(dict(panel=panel,key=key,upper=bound,offset=z[-1] if key!='size' else 0,
                           cover=' '.join(f'{k}={v}' for k,v in zip(coords,z) if v)))
with (here/'id-audiobalance-bounds.csv').open('w',newline='') as f:
    out = csv.DictWriter(f,fieldnames=result[0],lineterminator='\n')
    out.writeheader()
    out.writerows(result)

packs = read(here/'id-audiobalance-packs.csv')
breakdown = read(here/'id-audiobalance-breakdown.csv')
from statistics import mean
for r in breakdown:
    for k in ('n','profile','level','shape','duration','vs_level','vs_shape','raw_vs_level','raw_vs_shape'):
        if r[k]:
            r[k] = float(r[k])
for r in packs:
    lines = [rows[int(s)-2] for s in r['lines'].split()]
    ids = [v[k] for v in lines for k in ('query','same','rival')]
    assert len(set(meta[i] for i in ids))==len(ids)==57
    if r['panel']=='screen':
        assert not banned.intersection(ids)
    for metric in ('profile','level','shape','duration'):
        cells = {}
        for v in lines:
            cells.setdefault((v['day'],v['name']),[]).append(float(v[metric]))
        dates = {d for d,_ in cells}
        balanced = sum(sum(mean(z) for (a,b),z in cells.items() if d==a)/
                       sum(d==a for a,b in cells) for d in dates)/len(dates)
        assert abs(balanced-float(r[metric]))<1e-10
        assert abs(sum(float(v[metric]) for v in lines)/len(lines)-float(r['raw_'+metric]))<1e-10
    if not r['tag'].startswith('random'):
        score,side = r['tag'].split('_')
        value = sum(int(v['profile'])-int(v[score]) for v in lines)
        bound = next(v['upper'] for v in result if v['panel']==r['panel'] and v['key']==r['tag'])
        print(r['panel'],r['tag'],value,'certificate',bound)
        assert value*(1 if side=='max' else -1)==bound

def write(key,rows):
    with (here/f'id-audiobalance-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

summary = []
for panel in ('original','screen'):
    solutions = [p for p in packs if p['panel']==panel and p['tag'].startswith('random')]
    print(panel,'distinct',len({p['lines'] for p in solutions}))
    for cut,val in sorted({(s['cut'],s['value']) for s in breakdown}):
        group = [s for s in breakdown if s['panel']==panel and s['cut']==cut and s['value']==val and s['n']]
        r = dict(panel=panel,cut=cut,value=val,supported=len(group))
        for key in ('n','profile','level','shape','duration','vs_level','vs_shape','raw_vs_level','raw_vs_shape'):
            scores = [s[key] for s in group]
            r[key+'_min'] = min(scores) if scores else ''
            r[key+'_mean'] = mean(scores) if scores else ''
            r[key+'_max'] = max(scores) if scores else ''
            if key.startswith('vs_'):
                r[key+'_positive'] = sum(s>0 for s in scores)
        summary.append(r)
write('summary',summary)
