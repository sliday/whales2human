"""Nested support decomposition for paired F measurements."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import tempfile

import numpy as np

here = Path(__file__).resolve().parent
script = Path(sys.argv[4])
assert sha256(script.read_bytes()).hexdigest()=='6afb7d42550d5b805a98c1d20fcac0c4064641f41798e7c4ba4154fef6f36762'
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder/script.name).write_bytes(script.read_bytes())
    for name in ('id-pooledlag-features.csv','s07-join-audit/clip-rows.csv'):
        p = folder/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes((here/name).read_bytes())
    source = runpy.run_path(str(folder/script.name))
g = source['g']
keep = source['keep']
mixed,block = g['mixed'],g['block']
metrics = ('shape','acf','anchor','duration','length')
cells = []


def write(label,rows):
    with (here/f'id-pairmix-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def side(d,u,v,policy):
    (i,j),w,_ = g['draws'](d,u,v,0)
    any_mixed = mixed[i]|mixed[j]
    mask = {'all':np.ones_like(any_mixed),'mixed':any_mixed,'clean':~any_mixed}[policy]
    if not mask.any():
        return i[mask],j[mask],w[mask],0
    a,b = i[mask],j[mask]
    pairs = list(zip(block[a],block[b]))
    counts = Counter(pairs)
    weights = np.array([1/(len(counts)*counts[p]) for p in pairs])
    np.testing.assert_allclose(weights,w[mask]/w[mask].sum(),atol=1e-14,rtol=0)
    eligible = keep[a]&keep[b]
    return a[eligible],b[eligible],weights[eligible],w[mask][eligible].sum()


for old in source['cells']:
    if old['pure']:
        continue
    a,b = old['dates'].split('/')
    u,v = old['pair'].split('/')
    states = {}
    for early in ('all','clean','mixed'):
        for late in ('all','clean','mixed'):
            i,j,w,p = side(a,u,v,early)
            k,l,z,q = side(b,u,v,late)
            row = dict(dates=old['dates'],pair=old['pair'],early=early,late=late,
                       left=len(i),right=len(k),quartets=len(i)*len(k),
                       left_components=len(set(zip(block[i],block[j]))),
                       right_components=len(set(zip(block[k],block[l]))))
            if (early,late)==('all','all'):
                mass = p*q
            row.update(mass=p*q/mass,**{f:'' for f in (*metrics,'gap')})
            if row['quartets']:
                weights = np.outer(w,z)
                weights /= weights.sum()
                for f in metrics:
                    s = source['scores'][f]
                    delta = (s[np.ix_(i,k)]+s[np.ix_(j,l)])-(s[np.ix_(i,l)]+s[np.ix_(j,k)])
                    row[f] = float(np.sum(weights*((delta>1e-10)+.5*(abs(delta)<=1e-10))))
                row['gap'] = row['acf']-row['shape']
                if early==late and early!='mixed':
                    match, = [r for r in source['cells'] if r['dates']==row['dates'] and
                              r['pair']==row['pair'] and r['pure']==int(early=='clean')]
                    assert match['retained']==row['quartets']
                    assert all(abs(match[f]-row[f])<1e-10 for f in metrics)
            states[early,late] = row
            cells.append(row)
    pieces = [r for (h,t),r in states.items() if 'all' not in (h,t) and r['quartets']]
    assert sum(r['quartets'] for r in pieces)==old['retained']
    assert abs(sum(r['mass'] for r in pieces)-1)<1e-12
    for f in metrics:
        assert abs(sum(r['mass']*r[f] for r in pieces)-old[f])<1e-10
write('cells',cells)
common = {(r['dates'],r['pair']) for r in cells if r['early']==r['late']=='clean' and r['quartets']}
dates = {d for d,p in common}
steps = [('start','all','all'),('dates','all','all'),('names','all','all'),
         ('early','clean','all'),('both','clean','clean'),('late_only','all','clean')]
summary = []
for by in ('dates','pair'):
    values = {}
    for step,h,t in steps:
        pool = [r for r in cells if r['early']==h and r['late']==t and r['quartets'] and
                (step=='start' or r['dates'] in dates) and
                (step in ('start','dates') or (r['dates'],r['pair']) in common)]
        m = {f:g['macro'](pool,f,by) for f in (*metrics,'gap')}
        gap = m['gap']
        prev = values.get('names',gap) if step=='late_only' else next(reversed(values.values()),gap)
        values[step] = gap
        summary.append(dict(weight=by,step=step,cells=len(pool),dates=len({r['dates'] for r in pool}),
                            pairs=len({r['pair'] for r in pool}),quartets=sum(r['quartets'] for r in pool),
                            **m,change=gap-prev))
    selected = [r for r in summary if r['weight']==by and r['step']!='late_only']
    assert abs(sum(r['change'] for r in selected)-values['both']+values['start'])<1e-12
    print(by,'interaction',values['both']-values['early']-values['late_only']+values['names'])
write('summary',summary)
