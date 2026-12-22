"""T-1236. Recompute levels, matches, date fits and errors separately."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np


def db(y):
    v = y-y.mean(-1,keepdims=True)
    return 10*np.log10(1+(v*v).mean(-1))


def row(x,t,addition=None):
    bins = x[t+240:t+2940].reshape(15,180)
    if addition is not None:
        bins = bins+addition.reshape(15,180)
    levels = db(bins)
    slope = ((levels[1]-levels[3])+2*(levels[0]-levels[4]))/10
    return (db(x[t-2940:t-2040]),levels[:5].mean(),slope,levels[-5:].mean())


def file_rows(x,events,rng,strict=False):
    grid = {}
    ts = sorted(events)
    def valid(t):
        return (2940<=t<=len(x)-2940 and
                np.max(abs(x[t-2940:t+1140]))<32735)
    for t in range(3000,len(x),6000):
        if bisect_left(ts,t-3600)==bisect_right(ts,t+3600) and valid(t):
            r = row(x,t)
            if not strict or db(x[t-60:t+180]) >= r[0]+12:
                grid[t] = r
    for t in ts:
        if bisect_right(ts,t)-bisect_left(ts,t-3600)!=1 or not valid(t):
            continue
        marked = row(x,t)
        p,e = marked[:2]
        if db(x[t-60:t+180])-p<12:
            continue
        yield "all",marked
        j = bisect_right(ts,t)
        yield "alone" if j==len(ts) or ts[j]>=t+2940 else "later",marked
        candidates = (((p-u)**2+(e-v)**2,q) for q,(u,v,*_) in grid.items()
                      if abs(p-u)<=3 and abs(e-v)<=3)
        now = min(candidates,default=None)
        if now is not None:
            q = now[1]
            matched = grid.pop(q)
            yield "matched",marked
            yield "control",matched
            if db(x[q-60:q+180]) >= matched[0]+12:
                yield "onset",matched
            if strict:
                continue
            tau = int(rng.choice([8,32,128]))
            probe = 10**(1+matched[0]/20)*rng.normal(size=2700)*np.exp(-np.arange(2700)/(60*tau))
            yield "injected",row(x,q,probe)


def fit(blocks):
    # Center X and y using per-file averages. Solve the two slope equations.
    v = [np.column_stack((a[:,1]-a[:,0],a[:,2],a[:,3]-a[:,0]))
         for a in map(np.asarray,blocks.values())]
    mu = np.mean([z.mean(0) for z in v],axis=0)
    g = sum((z-mu).T@(z-mu)/len(z) for z in v)
    return mu,np.linalg.solve(g[:2,:2],g[:2,2]),g[0,2]/g[0,0]


def errors(rows,model):
    mu,weights,simple = model
    p,e,d,y = np.asarray(rows).T
    u = e-p-mu[0]
    y0 = p+mu[-1]
    prediction = np.stack([y0+weights[0]*u+weights[1]*(d-mu[1]),
                           y0+simple*u,p,e,e-10*d])
    return np.mean((prediction-y)**2,axis=1)


def run(path,directory):
    source = runpy.run_path(str(directory/"coda_1220.py"))["source"]
    data = {day:defaultdict(lambda:defaultdict(list)) for day in ("sw140","sw143")}
    extra = {day:defaultdict(lambda:defaultdict(list)) for day in data}
    rng = np.random.default_rng(1236)
    for name,x,marks in source(path,directory):
        for cohort,r in file_rows(x,marks,rng):
            data[name[:5]][cohort][name].append(r)
        for cohort,r in file_rows(x,marks,None,True):
            extra[name[:5]][cohort][name].append(r)
    for day,train in (("sw140","sw143"),("sw143","sw140")):
        print(day)
        for cohort,groups in data[day].items():
            if cohort=="onset":
                continue
            which = cohort if cohort in ("control","injected") else "all"
            model = fit(data[train][which])
            values = np.stack([errors(rows,model) for rows in groups.values()])
            print(cohort,sum(map(len,groups.values())),len(groups),"MSE",values.mean(0).round(6))
            if cohort=="all":
                dropped = [np.delete(values,i,axis=0).mean(0) for i in range(len(values))]
                gains = [1-r[0]/r[1] for r in dropped]
                print("omit range",min(gains),max(gains))
    for label,panel in (("ordinary",data),("transient",extra)):
        for day,groups in panel.items():
            sizes = [len(groups["matched"].get(f,())) for f in sorted(groups["all"])]
            retained = [n for n in sizes if n>=5]
            print(label,day,"counts",sizes)
            def change(cohort):
                matrix = np.vstack(list(groups[cohort].values()))
                return np.median(matrix[:,1]-matrix[:,0])
            print("onset",sum(len(s) for s in groups["onset"].values()),"of",sum(sizes),
                  "E-P all/matched",round(change("all"),4),round(change("matched"),4),
                  "survive",sum(retained),"files",len(retained))


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent)
