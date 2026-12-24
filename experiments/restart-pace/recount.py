"""Rebuild nominal cases from S429C. Compare with score.py --cases output."""
import hashlib
import math
import sys
from bisect import bisect_right
from collections import defaultdict
from itertools import pairwise
from statistics import median, fmean

# Local end and offset for each tag. A zero end means use the full list.
limits = {
    "sw14_119a": (33410,0), "sw14_119b": (31550,1870.17),
    "sw15_061b": (26770,0), "sw15_061c": (21830,3833.84),
    "sw15_078a": (35540,0), "sw15_078b": (0,1224.22),
    "sw15_090a": (0,0), "sw15_090b": (32450,1449.72),
    "sw18_140a": (0,0), "sw18_140b": (0,2093.46),
    "sw21_215a": (0,0), "sw21_215b": (0,13570.05),
}


def load(path):
    data = defaultdict(list)
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for index, line in enumerate(f):
            digest.update(line)
            if index:
                _, s, key, z = line.split()
                tag = key[1:-1].decode()
                if tag in limits:
                    stop, offset = limits[tag]
                    if not stop or float(s) < stop:
                        data[tag].append((float(s)+offset, index, float(z) if z != b"NA" else math.nan))
    if digest.hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("Wrong input")
    for tag, values in data.items():
        seen = set()
        data[tag] = []
        for v in sorted(values):
            if v[0] not in seen:
                data[tag].append(v)
                seen.add(v[0])
    return data


def close(xs, ys):
    gaps = sorted(y-x for x in xs for y in ys if -3 <= y-x <= 3)
    start = 0
    for end, g in enumerate(gaps):
        while g-gaps[start] > .004:
            start += 1
        if end-start+1 >= max(4, min(len(xs),len(ys))*.2):
            return True
    return False


def rebuild(a, b):
    at, bt = [list(zip(*v))[0] for v in (a,b)]
    for i in range(11,len(b)-5):
        p, t = bt[i-1:i+1]
        if not 6 <= t-p <= 60:
            continue
        j, k = bisect_right(at,p), bisect_right(at,t-2)
        if j < 11 or at[j-1] < p-1.5 or at[k-1] < t-3.5 or at[k-6] <= p:
            continue
        u,v,w,r = (item[2] for item in (a[j-1],a[k-1],b[i-1],b[i]))
        if not all(100 <= d < math.inf for d in (u,v,w,r)):
            continue
        blocks = [bt[i-11:i], bt[i:i+6], at[j-11:j], at[k-6:k]]
        steps = [[q-s for s,q in pairwise(block)] for block in blocks]
        if any(min(g) < .25 or max(g) > 1.5 for g in steps):
            continue
        if close(at[bisect_right(at,p-20):j],bt[bisect_right(bt,p-20):i]):
            continue
        if close(*([s for s in times[bisect_right(times,t-4):bisect_right(times,t+10.5)]
                    if s >= t-3] for times in (at,bt))):
            continue
        b0,b1,target,a0,a1,a2 = [median(g[start:start+5]) for g in steps
                                 for start in range(0,len(g),5)]
        features = [math.log(b0),math.log(b1),math.log(t-p),r,r-w,
                    math.log(a0),math.log(a1),v,v-u]
        yield b[i][1], features, math.log(a2/a1), math.log(target/b1)


def check(day, data, printed, size):
    # Coordinate descent with a variance penalty on unscaled slopes.
    train = [x[:size]+[y] for (tag,row),(x,c,y) in data.items() if tag[:-1] != day]
    means = list(map(fmean,zip(*train)))
    cols = [[v-m for v in col] for m,col in zip(means,zip(*train))]
    residual = cols.pop()
    weights = [0.]*size
    for _ in range(5000):
        changes = []
        for j, col in enumerate(cols):
            ss = sum(v*v for v in col)
            step = (sum(v*e for v,e in zip(col,residual))-weights[j]*10*ss/len(col))
            step = step/(ss*(1+10/len(col))) if ss else 0
            weights[j] += step
            residual = [e-step*v for v,e in zip(col,residual)]
            changes.append(abs(step)*math.sqrt(ss))
        if max(changes) < 1e-11:
            break
    else:
        raise ArithmeticError("No convergence")
    losses = []
    for key,(x,c,y) in data.items():
        if key[0][:-1] == day:
            e = means[-1]+sum(w*(v-m) for w,v,m in zip(weights,x,means))-y
            fixed = e+c/10
            cue, target, own, shared, update = printed[key]
            reference = (own, own+.1*cue) if size == 5 else (shared, update)
            if max(abs(c-cue), abs(y-target), abs(e-reference[0]), abs(fixed-reference[1])) > 1e-8:
                raise ValueError(key)
            losses.append((e*e,fixed*fixed))
    print(day,"B" if size == 5 else "shared",len(losses),*(f"{fmean(v):.9f}" for v in zip(*losses)))


raw = load(sys.argv[1])
data = {}
for b in limits:
    a, = [k for k in limits if k != b and k[:-1] == b[:-1]]
    for row, x, cue, y in rebuild(raw[a],raw[b]):
        data[b,row] = (x,cue,y)
printed = {}
with open(sys.argv[2]) as output:
    for line in output:
        if line.startswith("case sw"):
            f = line.split()
            key = f[1], int(f[2])
            if key in printed:
                raise ValueError(f"Duplicate case {key}")
            printed[key] = [float(f[i]) for i in (3,4,6,7,8)]
if not any(round(v[3], 9) != v[3] for v in printed.values()):
    raise ValueError("Regenerate the case file at full precision with score.py --cases")
if data.keys() != printed.keys() or not data:
    raise ValueError("Different case lists")
for day in sorted({tag[:-1] for tag in limits}):
    for size in (5,9):
        check(day,data,printed,size)

# Post hoc. Inspect the only date that improved, keeping forecasts fixed.
gains = {key: e*e-fixed*fixed for key,(_,_,_,e,fixed) in printed.items()}
print("better, tied, worse", sum(g>0 for g in gains.values()),
      sum(g==0 for g in gains.values()), sum(g<0 for g in gains.values()))
for b in ("sw21_215a", "sw21_215b"):
    values = [g for (tag,row),g in gains.items() if tag == b]
    print(b, len(values), "better", sum(g>0 for g in values),
          "worse", sum(g<0 for g in values), "total gain", round(sum(values),8))
ranked = sorted(((g,row) for (tag,row),g in gains.items() if tag.startswith("sw21_215")),
                reverse=True)
for drop in range(1,5):
    print("drop through rank",drop,"row",ranked[drop-1][1],
          "remaining mean gain",round(fmean(g for g,row in ranked[drop:]),9))
