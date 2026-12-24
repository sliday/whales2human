"""Tries to explain the extra near ends away. Written after the score, without a vote. See the end of plan.md.

    python3 checks.py DATA SITE [SITE ...]      DATA also holds minutes-SITE.csv.gz and heard-SITE.csv of #2560"""
import csv
import gzip
import sys
from collections import defaultdict

import numpy as np

import joint_silence as js


def extra(data, sites):
    """(first, last, sine) of a track to its level and its intervals by time"""
    L, M = {}, {}
    for s in sites:
        key = {q["whale"]: (float(q["first"]), float(q["last"]), float(q["sine"])) for q in csv.DictReader(open(f"{data}/whales-{s}.csv"))}
        for q in csv.DictReader(open(f"{data}/heard-{s}.csv")):
            L[key[q["whale"]]] = float(q["level"])
        m = defaultdict(dict)
        for q in csv.DictReader(gzip.open(f"{data}/minutes-{s}.csv.gz", "rt")):
            if float(q["interval"]) > 0.2:
                m[q["whale"]][float(q["time"])] = np.log(float(q["interval"]))
        for k, v in m.items():
            M[key[k]] = v
    return L, M


def twins(F, M):
    """pairs with the same intervals: the shorter track goes"""
    out, n = [], 0
    for day, x, y, z in F:
        keep = np.ones(len(x), bool)
        for i in range(len(x)):
            for j in range(i + 1, len(x)):
                a, b = M.get((x[i], y[i], z[i]), {}), M.get((x[j], y[j], z[j]), {})
                t = sorted(set(a) & set(b))
                if len(t) >= 8 and np.median([abs(a[q] - b[q]) for q in t]) < 0.01:
                    keep[i if y[i] - x[i] < y[j] - x[j] else j] = False
                    n += 1
        if keep.sum() > 1:
            out.append((day, x[keep], y[keep], z[keep]))
    return out, n


def closest(F, M):
    """middle difference of the paces of each scored pair with 8 shared steps or more, and whether it ends together"""
    o = []
    for _, x, y, z in F:
        for i, j in zip(*np.triu_indices(len(x), 1)):
            if abs(z[i] - z[j]) >= js.APART and min(y[i], y[j]) - max(x[i], x[j]) >= js.SHARED:
                a, b = M[x[i], y[i], z[i]], M[x[j], y[j], z[j]]
                t = set(a) & set(b)
                if len(t) >= 8:
                    o.append((np.median([abs(a[q] - b[q]) for q in t]), abs(y[i] - y[j]) <= js.NEAR))
    return np.array(o)


def ratio(F):
    e = [f[2] for f in F]
    v = [js.tables(F, e, near=w)[1:] for w in (300.0, 600.0)]
    o = [a[:, 1].sum() for a, _ in v]
    d = [b[:, 1].sum(0) for _, b in v]
    r = d[0] / np.maximum(d[1] - d[0], 1)
    s = o[0] / (o[1] - o[0])
    return s, np.median(r), (1 + (r >= s).sum()) / (1 + len(r)), o


def main(data, sites):
    F, _ = js.load(data, sites)
    L, M = extra(data, sites)
    go = lambda name, F: print(name + ":", js.text(js.result(*js.tables(F, [f[2] for f in F])[1:])))
    G, n = twins(F, M)
    go(f"1. without {n} pairs of the same intervals", G)
    c = closest(F, M)
    print(f"   {len(c)} pairs can be compared. Paces within 1%, 3%, 5%: " + ", ".join(f"{(c[:, 0] < v).sum()} pairs, {c[c[:, 0] < v, 1].sum():.0f} with near ends" for v in (.01, .03, .05)))
    level = [[L.get(k, np.nan) for k in zip(*f[1:])] for f in F]
    mid = np.nanmedian(np.concatenate(level))
    for name, sign in (("loud", 1), ("faint", -1)):
        H = []
        for (day, x, y, z), v in zip(F, level):
            k = sign * (np.array(v) - mid) >= 0
            if k.sum() > 1:
                H.append((day, x[k], y[k], z[k]))
        go(f"2. both {name}, {'from' if sign > 0 else 'to'} {mid:.1f} dB", H)
    s, m, p, o = ratio(F)
    print(f"3. ends 0 to 5 minutes apart to ends 5 to 10 minutes apart: {o[0]:.0f} to {o[1] - o[0]:.0f}, ratio {s:.2f}, dealt {m:.2f}, p {p:.3f}")
    days, O, D = js.tables(F, [f[2] for f in F])
    R = {d: js.result(np.delete(O, q, 0), np.delete(D, q, 0)) for q, d in enumerate(days) if O[q, 0]}
    lo, hi = min(R, key=lambda d: R[d][0]), max(R, key=lambda d: R[d][0])
    print(f"4. one day left out: {R[lo][0]:+.1f} without {lo} to {R[hi][0]:+.1f} without {hi}, largest p {max(r[3] for r in R.values()):.3f}, lower end above 0 in {sum(r[1] > 0 for r in R.values())} of {len(R)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
