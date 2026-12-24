"""Exploratory equal-offset peak-to-flank comparison on frozen pairs."""
from collections import defaultdict
from pathlib import Path
import sys
import csv
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import id_pulsebackground as primary

WINDOWS = ('center','before','after')
METRICS = ('rank','near','swap')


def compare(q,c,t):
    n = len(t)
    dt = abs(t[:,None]-t)
    np.fill_diagonal(dt,dt.max()+1)
    neighbor = dt.argmin(1)
    distance = np.linalg.norm(q[:,None]-c[None,:],axis=2)
    ref = distance.diagonal()[:,None]
    credit = (distance>ref).astype(float)+.5*(distance==ref)
    dot = ((q[:,None]-q[None,:])*(c[:,None]-c[None,:])).sum(2)
    total = distance**2
    exact = total+total.T-total.diagonal()[:,None]-total.diagonal()[None,:]
    if not np.allclose(exact,2*dot,atol=1e-8):
        raise ValueError('Assignment costs and contrast disagree')
    swap = (dot>1e-9).astype(float)+.5*(abs(dot)<=1e-9)
    return np.column_stack(((credit.sum(1)-.5)/(n-1),credit[np.arange(n),neighbor],
                            (swap.sum(1)-.5)/(n-1)))


def scores(root,cache):
    for rows,jobs in primary.files(root,cache):
        (oa,xa),(ob,xb)=map(primary.extract,jobs)
        blocks=defaultdict(list)
        for h,r in enumerate(rows):
            blocks[r['block']].append(h)
        for ix in blocks.values():
            for source,x,y,target in [('A',xa,xb,'b'),('B',xb,xa,'a')]:
                t=np.array([int(rows[i][target]) for i in ix])
                assert (np.diff(t)>0).all()
                values=[compare(x[ix,0],y[ix,k],t) for k in range(3)]
                for h,i in enumerate(ix):
                    r=rows[i]
                    if source=='A':
                        assert values[0][h,0]==float(r['rank'])
                        assert values[0][h,1]==float(r['near'])
                    yield dict(split=r['split'],stamp=r['stamp'],block=r['block'],
                               a=r['a'],b=r['b'],query=source,
                               flagged=int(oa[i].any() or ob[i].any()),
                               **{w+'_'+m:z for w,v in zip(WINDOWS,values)
                                  for m,z in zip(METRICS,v[h])})


def summaries(rows):
    names=[w+'_'+m for w in WINDOWS for m in METRICS]
    for split in ('transfer','interior'):
        for query in ('A','B'):
            panel=[r for r in rows if r['split']==split and r['query']==query]
            dates=sorted({r['stamp'][:8] for r in panel})
            for clean in (0,1):
                subset=[r for r in panel if not clean or not int(r['flagged'])]
                for scope in ['all',*dates,*['-'+d for d in dates]]:
                    data=defaultdict(list)
                    for r in subset:
                        day=r['stamp'][:8]
                        if scope in ('all',day) or (scope.startswith('-') and scope[1:]!=day):
                            data[day,r['stamp'],r['block']].append([float(r[k]) for k in names])
                    out=dict(split=split,query=query,unflagged_only=clean,scope=scope,
                             queries=sum(map(len,data.values())))
                    for field in ('blocks','files','dates'):
                        out[field]=len(data)
                        above=defaultdict(list)
                        for k,v in data.items():
                            above[k[:-1]].append(np.mean(v,axis=0))
                        data=above
                    out.update(zip(names,np.mean(data[()],axis=0)))
                    yield out


if __name__=='__main__':
    if sys.argv[1:] == ['--replay']:
        with (HERE/'id-pulsebackground-cross-scores.csv').open() as f:
            rows=list(csv.DictReader(f))
    else:
        rows=list(scores(*map(Path,sys.argv[1:3])))
        primary.save('cross-scores',rows)
    primary.save('cross-results',list(summaries(rows)))
