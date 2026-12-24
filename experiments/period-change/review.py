"""Diagnostics requested in review. Reuse the original case builder and score."""
from collections import defaultdict
from contextlib import redirect_stdout
from itertools import combinations_with_replacement, islice
from math import factorial
from pathlib import Path
from runpy import run_path
import os
import numpy as np

with open(os.devnull,'w') as sink, redirect_stdout(sink):
    env = run_path(str(Path(__file__).with_name('run.py')))
    rows = [r for v in env['main'].values() for r in v]
    results = env['score']('review',rows)

dev = sorted(d for d in results if d.year<2018)
groups = defaultdict(list)
for d in dev:
    groups[tuple(e for e in dev if abs((d-e).days)>1)].append(d)
print('same fits',[[str(d) for d in v] for v in groups.values() if len(v)>1])
for may in [False,True]:
    cues = set()
    extra = total = 0
    intervals = defaultdict(list)
    tags = defaultdict(set)
    for k,block in env['blocks'].items():
        if (k[0].year==2018)!=may:
            continue
        for role,stream in block.items():
            intervals[role].extend(np.diff(sorted(t for t,_ in stream)))
        for d,name,i,*_ in env['main'][k]:
            tags[d].add(name.split('_')[0])
            t = next(s for s,j in block[1] if j==i)
            cues.add((k,tuple(j for s,j in sorted(block[2]) if s<t)[-3:]))
            extra += int(bool(set(block)-{1,2}))
            total += 1
    print('panel',may,total,'distinct',len(cues),'extra',extra,'multiple tags',sum(len(s)>1 for s in tags.values()))
    for role,values in sorted(intervals.items()):
        print('under 1',may,role,sum(x<1 for x in values),len(values))


def bootstrap(loss):
    n = len(loss)
    gain = loss[:,0]-loss[:,1]
    print('units',n,'gain',gain.mean(),'SE',gain.std(ddof=1)/np.sqrt(n))
    draws = combinations_with_replacement(range(n),n)
    facts = np.array([factorial(i) for i in range(n+1)],float)
    batches = []
    while (batch:=list(islice(draws,30000))):
        b = np.array(batch)
        counts = np.column_stack([(b==i).sum(axis=1) for i in range(n)])
        p = (facts[n]/n**n)/facts[counts].prod(axis=1)
        g = gain[b].mean(1)
        batches.append(np.column_stack([p,g/loss[:,0].mean(),g/loss[b,0].mean(1)]))
    v = np.vstack(batches)
    assert np.isclose(v[:,0].sum(),1)
    for j in [1,2]:
        order = np.argsort(v[:,j])
        ix = np.searchsorted(v[order,0].cumsum(),[.025,.975])
        print('percentile',n,j,*v[order[ix],j])


bootstrap(np.array([results[d][0,:2] for d in dev]))
bootstrap(np.array([np.mean([results[d][0,:2] for d in v],axis=0) for v in groups.values()]))
for drop in dev:
    with open(os.devnull,'w') as sink, redirect_stdout(sink):
        refit = env['score']('refit',[r for r in rows if r[0]!=drop])
    m = np.array([a[0] for d,a in refit.items() if d.year<2018])
    delta = m[:,0]-m[:,1]
    print('omit',drop,*m.mean(0),sum(delta>0),min((sum(delta)-delta)/(len(delta)-1)),
          *[a[0,0]-a[0,1] for d,a in sorted(refit.items()) if d.year==2018])
