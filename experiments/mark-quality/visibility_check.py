"""Independent validation of paired-tag motion and annotation concordance.

Run as python visibility_check.py DATA_DIR. DATA_DIR contains retagged.csv
and the S06 folder. Verification uses the published #1063 reader, exact
decimal gap comparisons and rational averages. No new scorer is imported.
"""
from bisect import bisect_left, bisect_right
from collections import defaultdict, Counter
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, pairwise
import json
import math
from pathlib import Path
from statistics import mean
import sys

from scipy.io import loadmat

from two_listeners import load
from recount_quiet import STOP, BREAK, HASHES, verify

D = Decimal
WINDOW = D("0.100")
TOL = D("0.002")
PAIRS = (("119a", "119b"), ("078b", "078c"), ("090a", "090b"), ("091a", "091b"))


def sensor(dirname, tag):
    year = "14" if tag.startswith("119") else "15"
    path = dirname / "S06" / f"sw{year}_{tag}prh10.mat"
    verify(path, HASHES[tag])
    mat = loadmat(path, variable_names=("A", "fs"), squeeze_me=True)
    assert mat["fs"] == 10 and mat["A"].shape[1] == 3
    return mat["A"]


def motion(a, tag, t):
    ix = math.ceil(t * 10)
    lo, hi = ix - 73, ix - 1
    if lo < 0 or hi > min(len(a), 10 * STOP.get(tag, 999999)) - 300:
        return None
    if lo <= 10 * BREAK.get(tag, -1) < hi:
        return None
    data = a[lo:hi].tolist()
    if not all(math.isfinite(x) for r in data for x in r):
        return None

    def rms(start):
        h = data[start:start+20]
        assert len(h) == 20
        return math.sqrt(math.fsum(math.dist(u, v)**2 for u, v in pairwise(h)) / 19)

    return {k: rms(51 + k) for k in (0, -50, -1, 1)}


def full(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(u - v) <= TOL for u, v in zip(a.gaps, b.gaps)
    )


def complete(m):
    return 4 <= len(m.gaps) <= 39 and min(m.gaps) > 0


def project(stream, a, b, sa, sb):
    queries = [m for m in stream[a] if complete(m)]
    clock = [m.onset for m in queries]
    matches = {
        x.line: [y for y in stream[b] if full(x, y)] for x in queries
    }
    for q in queries:
        left = bisect_right(clock, q.onset - 1) - 1
        right = bisect_left(clock, q.onset + 1)
        if left < 0 or right == len(queries):
            continue
        u, v = queries[left], queries[right]
        if q.onset-u.onset > 60 or v.onset-q.onset > 60 or not u.rec == q.rec == v.rec:
            continue
        if not (len(matches[u.line]) == len(matches[v.line]) == 1):
            continue
        x, y = matches[u.line][0], matches[v.line][0]
        if x.rec != y.rec or x.onset >= y.onset:
            continue
        du, dv = x.onset-u.onset, y.onset-v.onset
        if abs(du-dv) > WINDOW:
            continue
        t = q.onset + (du+dv)/2
        if not x.onset < t-WINDOW < t+WINDOW < y.onset:
            continue
        ma, mb = motion(sa,a,q.onset), motion(sb,b,t)
        if ma is None or mb is None or not (q.external or q.wearer):
            continue
        same_rec = [m for m in stream[b] if m.rec == x.rec]
        contenders = [m for m in same_rec if abs(m.onset-t) <= WINDOW]
        good = [m for m in contenders if full(q,m)]
        decoys = [any(full(q,m) and abs(m.onset-t-z)<=WINDOW for m in same_rec)
                  for z in (-5,5)]
        yield dict(key=(q.day,q.rec,x.rec,"external" if q.external else "wearer",
                        len(q.gaps)+1), line=q.line, at=q.onset, bt=t,
                   ma=ma,mb=mb,hit=int(bool(good)),near=int(bool(contenders)),
                   ext=int(any(m.external for m in good)),extra=len(good)>1,
                   decoys=sum(decoys))


def per_day(items, metric="primary"):
    strata = defaultdict(list)
    for row in items:
        strata[row["key"]].append(row)
    summary = []
    used = set()
    outcomes = Counter()
    for members in strata.values():
        def key(r):
            if metric == "source":
                return r["ma"][0]
            idx = {"earlier": -50, "minus": -1, "plus": 1}.get(metric, 0)
            return r["mb"][idx]
        contrasts = []
        claimed = set()
        pairs = sorted(combinations(members,2),
                       key=lambda ij: (abs(ij[0]["at"]-ij[1]["at"]),
                                       *sorted(m["line"] for m in ij)))
        for p,q in pairs:
            if abs(q["at"]-p["at"]) < 2 or abs(q["bt"]-p["bt"]) < 2:
                continue
            if metric == "conditional" and not (p["near"] and q["near"]):
                continue
            if metric == "disjoint" and {p["line"],q["line"]} & claimed:
                continue
            lo,hi = sorted([p,q],key=key)
            if key(lo) == key(hi) or 1.5 * key(lo) > key(hi):
                continue
            measure = metric if metric in ("near","ext") else "hit"
            delta = lo[measure]-hi[measure]
            claimed.update((p["line"],q["line"]))
            contrasts.append(delta)
            outcomes[delta]+=1
        if contrasts:
            used.update(claimed)
            summary.append(Fraction(sum(contrasts),len(contrasts)))
    return dict(queries=len(items), full=sum(r["hit"] for r in items),
                any_start=sum(r["near"] for r in items), external=sum(r["ext"] for r in items),
                ambiguous=sum(r["extra"] for r in items), decoys=sum(r["decoys"] for r in items),
                strata=len(summary), used=len(used), contrasts=outcomes.total(),
                signs=[outcomes[j] for j in (1,0,-1)], gain=mean(summary) if summary else None)


def aggregate(events, role, metric):
    days = defaultdict(list)
    for r in events:
        if role=="all" or r["key"][3]==role:
            days[r["key"][0]].append(r)
    detail = {k:per_day(v,metric) for k,v in sorted(days.items())}
    gains = {k:u["gain"] for k,u in detail.items() if u["gain"] is not None}
    result = {k:sum(r[k] for r in detail.values()) for k in
              ("queries","full","any_start","external","ambiguous","decoys","used","strata","contrasts")}
    result["gain"] = mean(gains.values()) if gains else None
    result["omit"] = {k:mean(v for d,v in gains.items() if d!=k)
                      for k in gains if len(gains)>1}
    result["days"] = detail
    return result


def main(dirname):
    stream = defaultdict(list)
    for m in load(dirname/"retagged.csv"):
        stream[m.tag[2:]].append(m)
    for seq in stream.values():
        seq.sort(key=lambda m:(m.onset,m.line))
    rows = {"forward": [], "reverse": []}
    for l,r in PAIRS:
        sl,sr = sensor(dirname,l), sensor(dirname,r)
        rows["forward"].extend(project(stream,l,r,sl,sr))
        rows["reverse"].extend(project(stream,r,l,sr,sl))
    out = {}
    for direction,events in rows.items():
        out[direction] = {
            metric:aggregate(events,"external",metric)
            for metric in ("primary","source","earlier","minus","plus","conditional","near","ext","disjoint")
        }
        for role in ("wearer","all"):
            out[direction][role] = aggregate(events,role,"primary")
    print(json.dumps(out,default=float,indent=2))


if __name__=="__main__":
    main(Path(sys.argv[1]))
