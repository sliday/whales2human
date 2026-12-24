"""Enumerate the 12 by 6 5130 selection grid with fixed other labels."""
from collections import Counter
from contextlib import redirect_stdout
import csv
import io
from itertools import combinations
from pathlib import Path
import runpy

import numpy as np

here = Path(__file__).resolve().parent
with redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(here/'id_pcmfolds.py'))
y,day,block,folds,clip = (g[k] for k in ('y','day','block','folds','clip'))
hidden = np.isin(y,['5560','5561'])
linked = np.isin(block,block[hidden])
target = y=='5130'
assert not any(d in folds for d in day[target])
first,second = [np.flatnonzero(target&(day==d)) for d in sorted(set(day[target]))]
pairs = list(combinations(second,2))
assert (len(first),len(pairs))==(12,6)
q = np.concatenate(list(folds.values()))
m = hidden[q]
count = Counter(zip(block[q],m))
w = np.array([1/count[k] for k in zip(block[q],m)])
assert np.allclose([w[m].sum(),w[~m].sum()],[84,68])


def rates(outputs,take):
    miss = take&m
    known = take&~m
    issued = outputs!=''
    hits = outputs==y[q]
    def ratio(cases,base):
        den = w[base].sum()
        return w[cases&base].sum()/den if den else np.nan
    return np.array([ratio(issued,miss),ratio(hits,known),ratio(hits,known&issued)])


def grid(background):
    base = ~hidden&~target
    if background=='purged':
        base &= ~linked
    out = []
    for i in first:
        for j,k in pairs:
            use = base.copy()
            use[[i,j,k]] = True
            pred = np.concatenate([g['predict'](use&(day!=d),idx,True)
                                   for d,idx in folds.items()])
            out.append((dict(background=background,feb1=clip[i],feb2a=clip[j],feb2b=clip[k],
                             linked1=int(linked[i]),linked2=int(linked[[j,k]].sum())),pred))
    return out


def describe(title,a,idx):
    # Round only for threshold and equality comparisons.
    a = a.round(12)
    false,cov,prec = a.T
    z = false.reshape(12,6)
    v = z.var()
    shares = [z.mean(axis=k).var()/v if v else np.nan for k in (1,0)]
    better = (false<=false[idx])&(cov>=cov[idx])
    passed = (false<=.10)&(cov>=.25)&(prec>=.90)
    print(title,'dominates',better.sum(),'passes',passed.sum(),
          'variance(feb1 feb2 interaction)',np.round([*shares,1-sum(shares)],4))
    print('min max reference',np.round(np.array([a.min(0),a.max(0),a[idx]]).ravel(),4))


with (here/'id-pcmfolds-5130.csv').open('w') as f:
    writer = None
    for background in ('purged','all'):
        print(background,'rates in order false coverage precision')
        data = grid(background)
        links = np.array([[r['linked1'],r['linked2']] for r,_ in data])
        idx, = np.flatnonzero(links.sum(1)==0)
        for d in ['total',*folds]:
            inc = (day[q]==d) if d!='total' else np.ones(len(q),dtype=bool)
            by_day = np.array([rates(pred,inc) for _,pred in data])
            for (r,_),(a,b,c) in zip(data,by_day):
                line = dict(**r,date=d,false=a,coverage=b,precision=c)
                if writer is None:
                    writer = csv.DictWriter(f,fieldnames=list(line),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(line)
            if d=='total':
                describe(d,by_day,idx)
                for key,z in [('linked',links.sum(1)),('feb1',links[:,0]),('feb2',links[:,1])]:
                    for value in sorted(set(z)):
                        sub = by_day[z==value]
                        print(key,int(value),len(sub),np.round(sub.mean(0),4))
            else:
                print(d,'false min max',by_day[:,0].min(),by_day[:,0].max())
                describe('without '+d,np.array([rates(pred,~inc) for _,pred in data]),idx)
