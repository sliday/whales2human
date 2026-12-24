"""Recount primary decisions and predictions without importing the scorer."""
import argparse
import csv
import hashlib
import math
import runpy
from collections import Counter, defaultdict
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
DEV = ("106a", "114b", "119b", "061b", "078a", "085a", "090b")
TAGS = (*DEV, "097a", "100b", "103a", "115b", "134a")
SHARED = ({"078a", "085a", "090b"}, {"119b", "097a"})


def read(path, sha):
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == sha, path.name
    return path


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def present(value):
    return all(math.isfinite(f) for f in value)


def arc(x, y):
    return math.remainder(math.degrees(y-x), 360)


def movement(root, tag, interval):
    checks = dict(line.split()[::-1] for line in (EXP / "translator" / "sensors.sha256").read_text().splitlines())
    filename, = (f for f in checks if f"_{tag}prh" in f)
    d = loadmat(read(root / filename, checks[filename]), squeeze_me=True)
    if tag in ("114b", "119b"):
        runpy.run_path(str(EXP / "compass-repair" / "repair.py"))["repair"](d, "mag")
    fs = D(str(d["fs"]))
    samples = tuple(d[key] for key in ("p", "head", "pitch", "roll"))
    assert fs in (D(10), D("12.5"))
    begin, end = interval

    def native(k):
        return int(k*fs/2)

    def at(k):
        return tuple(float(channel[native(k)]) for channel in samples)

    @lru_cache(maxsize=None)
    def bin_at(k):
        lo, hi = native(k), native(k+1)
        if k < begin or k+1 >= end or hi >= len(samples[0]):
            return "missing", 0
        points = tuple(zip(*(channel[lo:hi+1] for channel in samples)))
        if not all(present(v) for v in points):
            return "missing", 0
        angles = [v[1] for v in points]
        if any(abs(arc(x,y)) > 15 for x,y in zip(angles, angles[1:])):
            return "missing", 0
        if any(p < 2 or abs(math.degrees(pitch)) > 45 for p, _, pitch, _ in points):
            return "exit", 0
        rate = 2*arc(angles[0], angles[-1])
        if abs(rate) >= 2:
            return "left" if rate < 0 else "right", rate
        return ("quiet" if abs(rate) <= 1 else "middle"), rate

    def qualify(t, q):
        if q-20 < begin or q >= end or native(q) >= len(samples[0]):
            return "history", ()
        if not all(present(at(k)) for k in (q, q-8)):
            return "history", ()
        p = math.floor(2*t)
        direction = bin_at(q-1)[0]
        if direction not in ("left", "right"):
            return "sweep", ()
        if any(bin_at(k)[0] != direction for k in range(p-6, q)):
            return "sweep", ()
        start = p-6
        while bin_at(start-1)[0] == direction:
            start -= 1
        capped = max(q-20,start)
        change = sum(abs(bin_at(k)[1])/2 for k in range(capped,q))
        sign = -1 if direction == "left" else 1
        rates = []
        for end_time in (q, p):
            hi = sum(bin_at(k)[1]*sign for k in range(end_time-2,end_time))/2
            lo = sum(bin_at(k)[1]*sign for k in range(end_time-6,end_time-2))/4
            rates.extend((hi,lo,hi-lo))
        depth, _, pitch, roll = at(q)
        x = [(q-capped)/2, change, sign, *rates, depth, math.degrees(pitch),
             math.sin(roll), math.cos(roll), depth-at(q-8)[0]]
        return "", (start, direction, x)

    def outcome(q, direction):
        bins = [bin_at(k)[0] for k in range(q,q+18)]
        if "missing" in bins:
            return "unknown", ""
        exit_at = bins.index("exit") if "exit" in bins else 18
        opposite = "left" if direction == "right" else "right"
        candidates = [(exit_at, "exit")] if exit_at < 18 else []
        for i in range(min(exit_at,13)):
            available = bins[i:exit_at]
            if available[:6] == ["quiet"]*6:
                candidates.append((i,"dwell"))
            if available[:3] == [opposite]*3:
                candidates.append((i,"reversal"))
            if i>0 and available[:6] == [direction]*6 and bins[i-1] in ("quiet","middle"):
                candidates.append((i,"new_sweep"))
        if candidates:
            delay, label = min(candidates)
            return label, delay/2
        return "none", ""

    return qualify, outcome


def ledger(root):
    table = read(root / "retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    wear = read(EXP / "behaviour-labels" / "deployments.csv",
                "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    intervals = {r["tag"][-4:]: (max(120,int(r["on_whale_s"])+30)*2,
                                 (int(r["off_whale_s"])-30)*2) for r in rows(wear)}
    for tag, release in zip(DEV, (30655,23390,31620,26830,35600,34260,32485)):
        a,b = intervals[tag]
        intervals[tag] = a,min(b,2*(release-30))
    marks = defaultdict(list)
    for number, row in enumerate(rows(table),2):
        tag = row["Tag"][2:]
        if tag not in TAGS:
            continue
        t = D(row["TsTo"])
        arrivals = [t]
        for k in range(1,41):
            step = D(row[f"ICI{k}"] or 0)
            if step <= 0:
                break
            arrivals.append(arrivals[-1]+step)
        good = (len(arrivals)>=3 and int(row["nClicks"])>=3 and arrivals[2]<=t+1
                and all(y-x>=D(".015") for x,y in zip(arrivals[:2],arrivals[1:3])))
        marks[tag].append((t,number,row["REC"],int(D(row["Focal"])),int(row["Whale"]),arrivals,good))
    return marks, intervals


def recount(root):
    marks, intervals = ledger(root)
    output = {}
    for tag in TAGS:
        qualify, endpoint = movement(root,tag,intervals[tag])
        items = sorted(marks[tag])
        all_clicks = [(click, line) for _,line,_,_,_,times,_ in items for click in times]
        seen, last = set(), -math.inf
        counts = Counter()
        for t,line,rec,focal,whale,clicks,good in items:
            q = math.ceil(2*(t+1))
            if focal != 0 or whale < 2:
                counts["role"] += 1
                continue
            if not good:
                counts["prefix"] += 1
                continue
            if any(other != line and t-D(".1") <= click <= D(q)/2 for click,other in all_clicks):
                counts["competition"] += 1
                continue
            reason, history = qualify(t,q)
            if reason:
                counts[reason] += 1
                continue
            start, direction, x = history
            if start in seen:
                counts["bout"] += 1
                continue
            if q-last < 18:
                counts["spacing"] += 1
                continue
            seen.add(start)
            last = q
            for code in (1,0):
                times = [u for u,_,_,f,w,_,_ in items if t-10<=u<t and f==code and w>0 and f==int(w==1)]
                x.extend((len(times),float(t-max(times)) if times else 10))
            earlier = [u for u,_,name,_,_,_,_ in items if name==rec and u<t]
            x.append(float(min(120,t-min(earlier))) if earlier else 0)
            previous = [math.log(float(a[2]-u)) for u,_,name,f,w,a,ok in items
                        if name==rec and w==whale and f==0 and ok and t-60<=u<t and a[2]<t]
            x.extend((len(previous),sum(previous)/len(previous) if previous else math.log(.35)))
            label, delay = endpoint(q,direction)
            span = clicks[2]-t
            counts[label] += 1
            output[line] = (tag,q/2,start/2,int(span<=D(".35")),label,delay,
                            x,math.log(float(span)))
        print(tag,len(items),dict(counts))
    return output


def prediction(train, row, cue):
    x = np.array([r[-2]+([r[-1]] if cue else []) for r in train])
    y = np.array([int(r[4]=="dwell") for r in train])
    test = row[-2]+([row[-1]] if cue else [])
    mean, sd = np.mean(x,axis=0),np.std(x,axis=0)
    sd[sd==0] = 1
    x = (x-mean)/sd
    columns = np.column_stack([np.ones(len(y)),x])
    penalty = np.column_stack([np.zeros(x.shape[1]),np.sqrt(10)*np.eye(x.shape[1])])
    coefficient = np.linalg.lstsq(np.vstack([columns,penalty]),np.r_[y,np.zeros(x.shape[1])],rcond=None)[0]
    guess = coefficient @ np.r_[1,(test-mean)/sd]
    return min(.99,max(.01,guess))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path,required=True)
    parser.add_argument("--rows",type=Path,required=True)
    args = parser.parse_args()
    replay = recount(args.inputs)
    checks = {int(r["line"]):r for r in rows(args.rows)}
    assert set(replay) == set(checks),(set(replay)-set(checks),set(checks)-set(replay))
    by_date = defaultdict(list)
    for number, value in replay.items():
        tag,q,start,compact,label,delay,x,span = value
        r = checks[number]
        assert (tag,q,start,compact,label) == (r["tag"],float(r["q"]),float(r["bout_start"]),int(r["compact"]),r["endpoint"]), number
        assert delay == (float(r["delay"]) if r["delay"] else ""), number
        assert np.allclose(x,[float(r[f"x{i}"]) for i in range(21)],rtol=0,atol=1e-10), number
        assert abs(span-float(r["log_span"])) < 1e-10, number
        if label == "unknown":
            continue
        family = next((g for g in SHARED if tag in g),{tag})
        train = [v for v in replay.values() if v[0] in DEV and v[0] not in family and v[4]!="unknown"]
        if not train:
            assert not r["history"], number
            continue
        h,s = [prediction(train,value,cue) for cue in (False,True)]
        c = np.clip(sum(v[4]=="dwell" for v in train)/len(train),.01,.99)
        y = int(label=="dwell")
        delta = (h-y)**2-(s-y)**2
        assert np.allclose([h,s,c,delta],[float(r[key]) for key in ("history","sound","constant","gain")],
                           rtol=0,atol=1e-10), number
        by_date[tag].append([(h-y)**2,(s-y)**2])
    for group in (DEV,TAGS[len(DEV):]):
        print("Independent date-mean history and sound Brier",*(np.mean(
            [np.mean(by_date[tag],axis=0) for tag in group if tag in by_date],axis=0)))
    print("Verified",len(replay),"scheduled bouts, raw endpoint states, features and all losses")


if __name__ == "__main__":
    main()
