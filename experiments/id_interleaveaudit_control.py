"""Mechanism checks for the six-assignment experiment."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import runpy

import numpy as np

here = Path(__file__).resolve().parent
with redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(here/'id_interleaveaudit.py'))
choices,code = g['choices'],g['code']
captures = []


def capture(row,z):
    edges = np.rint(np.arange(11)*z.shape[1]/10).astype(int)
    rms = []
    normalized = np.zeros_like(z)
    for a,b in zip(edges,edges[1:]):
        level = np.sqrt(np.mean(z[:,a:b]**2,axis=1,keepdims=True))
        normalized[:,a:b] = z[:,a:b]/np.where(level==0,1,level)
        rms.append(level)
    env = np.hstack(rms)
    env /= np.linalg.norm(env,axis=1,keepdims=True)
    level = np.log(np.sqrt(np.mean(z**2,axis=1)))
    row = {k:row[k] for k in ('panel','file','group','row1','row2','truth','order',
                             'reversal','spectrum_exact')}
    row['sign'] = int(np.sign(level[:2].mean()-level[2:4].mean()))
    captures.append((row,g['spectrum'](z),env,g['spectrum'](normalized)))


def exact(row,a,b):
    v = a[:2].mean(0)-a[2:4].mean(0)
    scores = [v@(b[list(p)].mean(0)-b[[j for j in range(4) if j not in p]].mean(0))
              for p in choices]
    winners = [code(p) for p,s in zip(choices,scores) if s==max(scores)]
    return int(row['truth'] in winners)/len(winners)


with redirect_stdout(io.StringIO()):
    for name,source in [('S07',g['s07']()),('S04',g['worksheets'](False)),('Remote',g['worksheets'](True))]:
        list(g['panel'](name,source,capture))

patterns = defaultdict(Counter)
for row,*_ in captures:
    if row['panel']=='S04':
        patterns[row['order']][row['truth']] += 1
for row,z,env,normalized in captures:
    assert exact(row,z,z[4:])==row['spectrum_exact']
    row['env'] = exact(row,env,env[4:])
    row['normalized'] = exact(row,normalized,normalized[4:])
    if row['panel']=='Remote':
        counts = patterns[row['order']]
        best = [code(p) for p in choices if counts[code(p)]==max(counts.values(),default=0)]
        row['order_s04'] = int(row['truth'] in best)/len(best)
    else:
        row['order_s04'] = ''
    for key in ('donor','same_sign'):
        values = [exact(row,w,z[4:]) for r,w,*_ in captures if r is not row
                  and (row['panel'],row['file'])==(r['panel'],r['file'])
                  and (key=='donor' or r['sign']==row['sign'])]
        row[key+'_n'] = len(values)
        row[key] = np.mean(values) if values else ''

results = [row for row,*_ in captures]
with (here/'id-interleaveaudit-control.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(results[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(results)


def summarize(key,sub,fields):
    groups = sorted({r['group'] for r in sub})
    if not groups:
        print(key,'no support')
        return
    mat = np.array([[np.mean([r[f] for r in sub if r['group']==name])
                     for f in fields] for name in groups])
    print(key,len(sub),len(groups),*fields,'equal',np.round(mat.mean(0),5),
          'counts',np.round([sum(r[f] for r in sub) for f in fields],5))
    if len(groups)>1:
        loo = (mat.sum(0)-mat)/(len(groups)-1)
        print('min gain first vs rest omitting group',np.round((loo[:,0,None]-loo[:,1:]).min(0),5))


for name in ('S07','S04','Remote'):
    data = [r for r in results if r['panel']==name]
    fields = ['normalized','env','spectrum_exact']+(['order_s04'] if name=='Remote' else [])
    summarize(name,data,fields)
    summarize(name+' reversal',[r for r in data if r['reversal']],fields)
    for key in ('donor','same_sign'):
        summarize(name+' '+key,[r for r in data if r[key]!=''],['spectrum_exact',key])
