"""Specified post-score controls. No new test of a biological signal."""
import sys
from pathlib import Path
import csv
import itertools
import hashlib
from collections import Counter, defaultdict
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run
import tracks
import motion as m
from signal_side import marks


def calibration(root):
    tags = ["sw"+stem[5:] for stem in m.DATES]
    rows = marks(root, tags)
    training = {tag:m.collect(rows[tag],m.load(root,stem))[0]
                for tag,stem in zip(tags,m.DATES)}
    parts = []
    for tag, seq in training.items():
        active = [v for v in seq if abs(v.x[1]) >= 3]
        if active:
            f = m.fit([a for k,b in training.items() if k != tag for a in b])
            parts.append((tag, np.array([v.x[1] for v in active]),
                         np.array([v.y for v in active]), f(active)))
    sizes = [len(row[1]) for row in parts]
    p,y,h = (np.concatenate([v[i] for v in parts]) for i in (1,2,3))
    automatic = h + m.reversal(p)
    flips = np.array(list(itertools.product([-1,1],repeat=len(sizes))))
    rng = np.random.default_rng(20261223)
    out = []
    for rate, err in [*itertools.product([0.,.5,1.],[0.,.2]),("return",0.)]:
        scores = []
        for _ in range(2000):
            side = rng.choice([-1.,1.],len(y))
            u, v = rng.random(len(y)), rng.random(len(y))
            added = (-10*np.sign(p) if rate == "return" else
                     2*m.correction(p,side)*(u<rate))
            z = np.where(v<err,-side,side)*np.clip(m.wrap(y+added-automatic),-15,15)
            scores.append(np.add.reduceat(z,np.r_[0,np.cumsum(sizes)[:-1]])/sizes)
        scores = np.stack(scores)
        vals = scores @ flips.T
        hits = np.mean(vals >= scores.sum(axis=1)[:,None]-1e-10,axis=1)
        out.append(dict(rate=rate,error=err,mean_signed=scores.mean(),
                        successes=int((hits<=.05).sum()),trials=len(hits)))
    return dict(counts={r[0]:len(r[1]) for r in parts},runs=out)


def mean_limits(data):
    if not data:
        return {"dates":0}
    x = np.array([np.mean(v) for _,v in sorted(data.items())])
    b = np.random.default_rng(500).choice(x,(10000,len(x))).mean(axis=1)
    omit = (x.sum()-x)/(len(x)-1) if len(x)>1 else np.array([])
    return dict(dates=len(x), n=sum(len(v) for v in data.values()), mean=x.mean(),
                interval=np.quantile(b,[.025,.975]).tolist(),
                omit=[omit.min(),omit.max()] if len(omit) else [])


def bearing_panel(folder,name):
    values = {}
    with open(folder/(name+"-windows.csv")) as f:
        for r in csv.DictReader(f):
            key = (r["recording"],r["whale"],int(r["window"]))
            assert key not in values
            values[key] = np.degrees(float(r["bearing"]))
    neighbours = defaultdict(list)
    with open(folder/(name+"-pairs.csv")) as f:
        for r in csv.DictReader(f):
            a, b = r["whale_a"], r["whale_b"]
            neighbours[r["recording"],a].append(b)
            neighbours[r["recording"],b].append(a)
    counts = Counter()
    scores = defaultdict(lambda:defaultdict(list))
    records = defaultdict(set)
    admits = defaultdict(Counter)
    for (file,b,j),bj in sorted(values.items()):
        day = file.split(".")[1][:8]
        for a in neighbours[file,b]:
            counts["candidates"] += 1
            try:
                prev = values[file,b,j-1]
                gap0 = m.wrap(values[file,a,j-1]-prev)
                gap1 = m.wrap(values[file,a,j]-bj)
            except KeyError:
                counts["prior_or_A_missing"] += 1
                continue
            if not (15<=abs(gap0)<=165 and 15<=abs(gap1)<=165 and gap0*gap1>0):
                counts["angle"] += 1
                continue
            side = np.sign(gap1)
            def away(e):
                return side*m.wrap(bj+e-prev)<0 and abs(gap1-e)>abs(gap0)
            ok = away(0)
            full = (file,b,j+1) in values and (file,b,j+2) in values
            if not ok:
                counts["not_opening"] += 1
            elif not full:
                counts["later"] += 1
            else:
                counts["used"] += 1
                records["observed"].add(file)
                scores["shared"][day].append(side*m.wrap(values[file,b,j+1]-bj))
                scores["later"][day].append(side*m.wrap(values[file,b,j+2]-values[file,b,j+1]))
            if not full or not (16<=abs(gap0)<=164 and 16<=abs(gap1)<=164):
                continue
            eligible = [e for e in (-.25,.25) if away(e)]
            admits[day][len(eligible)] += 1
            for e in eligible:
                records["simulated"].add(file)
                x = values[file,b,j+1]-bj
                measured = side*m.wrap(x-e)
                fresh = side*(m.wrap(x-.25)+m.wrap(x+.25))/2
                for k,z in (("same_error",measured),("new_error",fresh),
                            ("artifact",measured-fresh)):
                    scores[k][day].append(z)
    rows = []
    for day, c in sorted(admits.items()):
        if c[1]+c[2]:
            size = c[1]+2*c[2]
            expected = .25*c[1]/size
            calc = np.mean(scores["artifact"][day])
            if abs(expected-calc)>1e-9:
                raise ValueError("check wrap discontinuity")
            rows.append(dict(source=name, date=day, neither=c[0], one=c[1], both=c[2],
                             extra=round(float(calc),8)))
    inventory = {str(k):sum(v[k] for v in admits.values()) for k in range(3)}
    paired = {d: np.subtract(a,scores["later"][d]).tolist()
              for d,a in scores["shared"].items()}
    return dict(counts=dict(counts), files={k:len(v) for k,v in records.items()},
                signs=inventory, paired=mean_limits(paired),
                **{k:mean_limits(v) for k,v in scores.items()}),rows


def angles(folder, out):
    for line in (HERE/"bearing.sha256").read_text().splitlines():
        pin, name = line.split()
        if hashlib.sha256((folder/name).read_bytes()).hexdigest()!=pin:
            raise ValueError(name)
    both, daily = {}, []
    for name in ("season","heading"):
        both[name], r = bearing_panel(folder,name)
        daily += r
    run.write(out,"bearing-days.csv",daily)
    return both


def control(root):
    x,_ = tracks.rehearsal(root)
    _,s,a,h,y = x[x[:,2]==1].T
    guard,_ = tracks.rehearsal(root,error=2.)
    return dict(n=len(y),straight=m.loss(y,0.).mean(),steer=m.loss(y,5*s).mean(),
                planted_gain=(m.loss(y+10*s,0.)-m.loss(y+10*s,5*s)).mean(),
                guard_all=len(guard), guard_separating=int(guard[:,2].sum()))


if __name__ == "__main__":
    root,out,folder = map(Path,sys.argv[1:])
    run.verify(root)
    out.mkdir(parents=True,exist_ok=True)
    r = dict(angles=angles(folder,out), bahamas=control(root), calibration=calibration(root))
    run.write(out,"stress.json",r)
    print("separate controls written")
