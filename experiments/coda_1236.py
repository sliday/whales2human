"""T-1236. Test early energy decay on original S04 audio."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
import sys

import numpy as np


def level(x):
    return 10*np.log10(1+np.var(x, axis=-1))


def features(x, t, extra=None):
    def bins(k):
        u = x[t+k:t+k+900]
        if extra is not None:
            u = u+extra[k-240:k-240+900]
        return level(u.reshape(5,180))
    early = bins(240)
    return (level(x[t-2940:t-2040]), early.mean(),
            early@[2,1,0,-1,-2]/10, bins(2040).mean())


def extract(key, x, times, count, rng, require_onset=False):
    times = np.sort(times)
    grid = []
    controls = []
    for t in range(3000, len(x)-2939, 6000):
        if np.any(abs(times-t)<=3600) or abs(x[t-2940:t+1140]).max()>=32735:
            continue
        if require_onset and level(x[t-60:t+180]) < level(x[t-2940:t-2040])+12:
            continue
        grid.append(t)
        controls.append(features(x,t))
    count["grid"] += len(grid)
    pe = np.asarray(controls).reshape(-1,4)[:,:2].copy()
    for t in times:
        count["marks"] += 1
        if t<2940 or t+2940>len(x):
            count["edge"] += 1
            continue
        if np.sum((times>=t-3600)&(times<=t)) != 1:
            count["near"] += 1
            continue
        if abs(x[t-2940:t+1140]).max()>=32735:
            count["rail"] += 1
            continue
        marked = features(x,t)
        if level(x[t-60:t+180]) < marked[0]+12:
            count["weak"] += 1
            continue
        later = np.any((times>t)&(times<t+2940))
        count["kept"] += 1
        count["later mark"] += int(later)
        count["later rail"] += int(abs(x[t+1140:t+2940]).max()>=32735)
        yield "all", (t,*marked)
        yield "later" if later else "alone", (t,*marked)
        delta = pe-marked[:2]
        good = np.flatnonzero(np.max(abs(delta),axis=1)<=3)
        if not len(good):
            continue
        j = good[np.argmin(np.sum(delta[good]**2, axis=1))]
        pe[j] = np.inf
        count["paired"] += 1
        yield "matched", (t,*marked)
        yield "control", (grid[j],*controls[j])
        q = grid[j]
        if level(x[q-60:q+180]) >= controls[j][0]+12:
            yield "onset", (q,*controls[j])
        if require_onset:
            continue
        # Added only after real measurements and pairing.
        tau = rng.choice([8,32,128])
        extra = (10*10**(controls[j][0]/20)*rng.standard_normal(2700)
                 * np.exp(-np.arange(2700)/(60*tau)))
        yield "injected", (grid[j],*features(x,grid[j],extra))


def design(z):
    _,p,e,d,y = z.T
    return np.column_stack([np.ones(len(z)), e-p, d]), y-p


def fit(files):
    all_rows = []
    for group in files.values():
        z = np.array(group)
        a, b = design(z)
        all_rows.append(np.column_stack([a,b])/np.sqrt(len(z)))
    data = np.vstack(all_rows)
    return [np.linalg.lstsq(data[:,:k],data[:,3],rcond=None)[0] for k in (2,3)]


def losses(test, models):
    errors = {}
    worst = None
    for name, group in test.items():
        z = np.array(group)
        a,b = design(z)
        pred = np.stack([a@models[1],a[:,:2]@models[0],np.zeros(len(b)),
                         a[:,1],a[:,1]-10*a[:,2]],axis=1)
        residual = (pred-b[:,None])**2
        errors[name] = residual.mean(0)
        for i, loss in enumerate(residual[:,0]-residual[:,1]):
            if worst is None or loss>worst[0]:
                worst = (float(loss),name,int(z[i,0]),*(pred[i,:2]+z[i,1]),z[i,4])
    return np.array(list(errors.values())), worst


def amended(splits, transient):
    # Separate from the original scores. Apply the same file minimum to both dates.
    for label, panel in (("ordinary",splits), ("transient",transient)):
        keep = {}
        supported = True
        for d, rows in panel.items():
            names = sorted(splits[d]["all"])
            def median(which):
                values = [e-p for group in rows[which].values() for _,p,e,*_ in group]
                return round(float(np.median(values)),4) if values else None
            n = {k:len(rows["matched"].get(k,[])) for k in names}
            keep[d] = [k for k in names if n[k]>=5]
            size = sum(n[k] for k in keep[d])
            supported &= len(keep[d])>=4 and size>=40
            print(label,d,"matched per file",n)
            print("onset",sum(map(len,rows["onset"].values())),"of",sum(n.values()),
                  "E-P all/matched",median("all"),median("matched"),
                  "survive",size,"files",len(keep[d]))
        if not supported:
            print(label,"insufficient matched coverage, no refit")
            continue
        for d, test in panel.items():
            other = next(k for k in panel if k!=d)
            models = fit(splits[other]["all"])
            controls = fit({k:panel[other]["control"][k] for k in keep[other]})
            gains = []
            for subset,rule in (("matched",models),("control",controls)):
                err,_ = losses({k:test[subset][k] for k in keep[d]},rule)
                a,b = err.mean(0)[:2]
                gains.append(1-a/b)
            print(label,d,"specificity",gains[0]-gains[1])


def main(path, directory):
    source = run_path(str(directory/"coda_1220.py"))["source"]
    splits = {d:defaultdict(lambda:defaultdict(list)) for d in ("sw140","sw143")}
    transient = {d:defaultdict(lambda:defaultdict(list)) for d in splits}
    counts = {d:Counter() for d in splits}
    rng = np.random.default_rng(1236)
    for key,x,times in source(path,directory):
        d = key[:5]
        for name,row in extract(key,x,times,counts[d],rng):
            splits[d][name][key].append(row)
        for name,row in extract(key,x,times,Counter(),None,True):
            transient[d][name][key].append(row)
    for d,test in splits.items():
        print(d, dict(counts[d]))
        other = next(v for k,v in splits.items() if k!=d)
        gains = {}
        for subset in ("all","alone","later","matched","control","injected"):
            fit_on = subset if subset in ("control","injected") else "all"
            if not test[subset] or not other[fit_on]:
                print(subset,"unavailable")
                continue
            model = fit(other[fit_on])
            errors, example = losses(test[subset], model)
            n = sum(map(len,test[subset].values()))
            mean = errors.mean(0)
            gain = 1-mean[0]/mean[1:]
            gains[subset] = gain[0]
            print(subset,n,len(errors),"MSE",mean.round(6),"gains",gain.round(6))
            if subset=="all":
                print("training coefficients",*[b.round(6) for b in model])
                omit = errors.sum(0)-errors
                g = 1-omit[:,0]/omit[:,1]
                print("omit range",g.min(),g.max())
                print("counterexample",*example)
        if "matched" in gains and "control" in gains:
            print("specificity",gains["matched"]-gains["control"])
    amended(splits,transient)


if __name__=="__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent)
