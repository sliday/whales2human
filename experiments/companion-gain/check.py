"""The planned score again, written from the words of plan.md. Shares no code with companion_gain.py.    python -I check.py INPUTS

Every whale is a list of dives in seconds on a common clock. States are looked up in that list, not in arrays of minutes."""
import bisect
import csv
import io
import random
import sys
import zipfile
from datetime import datetime, timezone

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize

IN = sys.argv[1]
MIN = 60
unix = lambda s, f: datetime.strptime(s, f).replace(tzinfo=timezone.utc).timestamp()


class Animal:
    def __init__(s, name, team, spans, dives, depth=None, fixes=None):
        s.name, s.team, s.spans, s.dives, s.depth, s.fixes = name, team, spans, sorted(dives), depth, fixes
        s.a, s.b = [d[0] for d in s.dives], [d[1] for d in s.dives]

    def span(s, t):
        return next((q for q in s.spans if q[0] <= t < q[1]), None)

    def state(s, t):
        """(down?, begun at or None) or None when unknown"""
        q = s.span(t)
        if q is None:
            return None
        i = bisect.bisect_right(s.a, t) - 1
        if i >= 0 and s.b[i] > t:
            return True, s.a[i] if s.a[i] > q[0] or s.depth is None else None
        return False, s.b[i] if i >= 0 and s.b[i] >= q[0] else None

    def past(s, t):
        """lengths in minutes of complete dives and rests that are over"""
        D = [(b - a) / MIN for a, b in s.dives if b <= t and s.span(a) and a > s.span(a)[0] - 61 * (s.depth is None)]
        R = [(a2 - b1) / MIN for (_, b1), (a2, _) in zip(s.dives, s.dives[1:]) if a2 <= t and s.span(b1) is not None and s.span(b1) == s.span(a2 - 1)]
        return D, R

    def z(s, t):
        i = int(t - s.depth[0])
        return s.depth[1][i] if 0 <= i < len(s.depth[1]) else np.nan

    def where(s, t):
        f = s.fixes
        i = bisect.bisect_left(f, (t,))
        if i == 0 or i == len(f) or f[i][0] - f[i - 1][0] > 4 * 3600:
            return None
        w = (t - f[i - 1][0]) / (f[i][0] - f[i - 1][0])
        return tuple(f[i - 1][k] * (1 - w) + f[i][k] * w for k in (1, 2))


def record(name, team, t, z, fixes=None):
    t = np.round(t).astype(int)
    full = np.full(t[-1] - t[0] + 1, np.nan)
    full[t - t[0]] = z
    last = np.where(np.isnan(full), 0, np.arange(len(full)))
    np.maximum.accumulate(last, out=last)
    full = full[last]
    skip = -t[0] % 60
    full, t0 = full[skip:], t[0] + skip
    wet, dives, i = full >= 10, [], 0
    edge = [0] + (np.flatnonzero(wet[1:] != wet[:-1]) + 1).tolist() + [len(full)]
    for a, b in zip(edge, edge[1:]):
        if wet[a] and full[a:b].max() >= 200:
            dives.append((t0 + a, t0 + b))
    return Animal(name, team, [(t0, t0 + len(full) // 60 * 60)], dives, (t0, full), fixes)


herd = []
CLOCK = {"14_106a": (0, 9925, 30598), "14_106b": (12898, 0, 32117), "14_114a": (0, 3050, 27988), "14_114b": (4286, 0, 23339), "14_119a": (0, 697, 33363),
         "14_119b": (1870.17, 0, 31572), "15_078a": (0, 0, 35538), "15_078b": (1224.22, 642, 18930), "15_078c": (2466.84, 0, 16346), "15_090a": (0, 0, 36851),
         "15_090b": (1449.72, 0, 32423), "15_091a": (0, 0, 31504), "15_091b": (2011.47, 5373, 29500), "15_100a": (0, 0, 20510), "15_100b": (2751, 0, 33917)}
for tag, (add, on, off) in CLOCK.items():
    m = loadmat(f"{IN}/S06-depth/sw{tag}prh10.mat", variable_names=["p", "fs"])
    p, fs = m["p"].ravel(), m["fs"].item()
    sec = np.arange(on, min(off, int((len(p) - 1) / fs)))
    herd.append(record(tag, "D" + tag[:6], sec + add + (11.23 * (sec > 6432) if tag == "15_091a" else 0), p[np.round(sec * fs).astype(int)].astype(float)))
fixes = {}
for r in csv.DictReader(open(f"{IN}/irvine-goc-gps/gps.csv")):
    if r["manually-marked-outlier"] != "true" and r["location-lat"] and int(float(r["gps:satellite-count"] or 0)) >= 5:
        fixes.setdefault(r["individual-local-identifier"], []).append((unix(r["timestamp"][:19], "%Y-%m-%d %H:%M:%S"), float(r["location-long"]) * 98.6, float(r["location-lat"]) * 111.195))
z = zipfile.ZipFile(f"{IN}/irvine-goc/accessory.csv.zip")
raw, base = {}, {}
for r in csv.reader(io.TextIOWrapper(z.open([n for n in z.namelist() if "MACOSX" not in n and n.endswith("csv")][0]))):
    if r[2][:4] == "2007" and r[3]:
        d = base.get(r[2][:10]) or base.setdefault(r[2][:10], unix(r[2][:10], "%Y-%m-%d"))
        raw.setdefault(r[6] if r[6].isdigit() else r[7], []).append((d + int(r[2][11:13]) * 3600 + int(r[2][14:16]) * 60 + int(r[2][17:19]), -float(r[3])))
for k, v in raw.items():
    v = np.array(sorted(v))
    near0 = np.round(v[v[:, 1] < 6, 1]).astype(int)
    zero = np.bincount(near0 - near0.min()).argmax() + near0.min()
    herd.append(record(k, "G", v[:, 0], v[:, 1] - zero, sorted(fixes[k])))
log = {}
for r in csv.DictReader(open(f"{IN}/joyce-bahamas-4989990/BEHAV.csv")):
    if r["Ptt"] in ("111665", "111666", "111671", "111673"):
        log.setdefault(r["Ptt"], []).append((unix(r["Start"], "%m/%d/%Y %H:%M"), unix(r["End"], "%m/%d/%Y %H:%M"), r["What"], float(r["DepthMin"]) if r["DepthMin"] not in ("NA", "") else 0))
for k, v in log.items():
    spans = []
    for a, b, w, _ in sorted(v):
        if w == "Message":
            if spans and a - spans[-1][1] <= 120:
                spans[-1] = (spans[-1][0], max(b, spans[-1][1]))
            else:
                spans.append((a, b))
    herd.append(Animal(k, "B12" if k < "111670" else "B13", spans, [(a, b) for a, b, w, q in v if w == "Dive" and q >= 200]))

mates = {w: [m for m in herd if m is not w and m.team == w.team] for w in herd}
usual_dive = np.mean([np.mean(w.past(9e18)[0]) for w in herd if w.past(9e18)[0]])
usual_rest = np.mean([np.mean(np.minimum(w.past(9e18)[1], 30)) for w in herd if w.past(9e18)[1]])


def near(w, m, t):
    if w.fixes is None:
        return True
    a, b = w.where(t), m.where(t)
    return a is not None and b is not None and np.hypot(a[0] - b[0], a[1] - b[1]) <= 10


def columns(w, t, down, since):
    e = (t - since) / MIN
    D, R = w.past(t)
    D, R = np.minimum(D, 120), np.minimum(R, 30)
    d, r = (2 * usual_dive + sum(D)) / (2 + len(D)), (2 * usual_rest + sum(R)) / (2 + len(R))
    d1, r1 = D[-1] if len(D) else usual_dive, R[-1] if len(R) else usual_rest
    known = w.depth is not None
    q = w.z(t) if known else 0.0
    v = (q - w.z(t - 60)) / 60 if known else 0.0
    v = 0.0 if np.isnan(v) else v
    if down:
        x = e / d
        return [x] + [max(x - k, 0) for k in (.5, .7, .85, 1, 1.2)] + [d1 / d - 1, known, known * (v < -.5), known * (v > .5), known * q / 500, known * (v < -.5) * q / 500]
    x = e / r
    return [x] + [max(x - k, 0) for k in (.5, 1, 1.5, 2.5, 4)] + [r1 / r - 1, d1 / d - 1, d1 / 40, known, known * (q > 10), known * (v > .5)]


def outcome(w, t, down):
    """does it change within ten whole minutes; None when that is not on record"""
    for k in range(1, 11):
        s = w.state(t + k * MIN)
        if s is None:
            return None
        if s[0] != down:
            return 1.0
    return 0.0


rows, index = {True: [], False: []}, {}
for w in herd:
    for a, b in w.spans:
        for t in np.arange(np.ceil(a / 60) * 60, b, 60):
            s = w.state(t)
            if s is None or s[1] is None or not any(near(w, m, t) and (m.state(t) or (0, None))[1] is not None for m in mates[w]):
                continue
            y = outcome(w, t, s[0])
            if y is not None:
                date = w.team if w.team[0] == "D" else f"{w.team} {int(t // 86400)}"
                index[w.name, t] = s[0], len(rows[s[0]])
                rows[s[0]].append((columns(w, t, *s), y, date))
print("rows", len(rows[True]), "down,", len(rows[False]), "not")


def ridge(X, y, o, pen):
    f = lambda b: (np.logaddexp(0, X @ b + o) - y * (X @ b + o)).sum() + (pen * b * b).sum() / 2
    g = lambda b: X.T @ (1 / (1 + np.exp(-(X @ b + o))) - y) + pen * b
    return minimize(f, np.zeros(X.shape[1]), jac=g, method="BFGS", options={"gtol": 1e-3}).x


odds, truth, dates = {}, {}, {}
for down in (True, False):
    X, y, d = np.array([r[0] for r in rows[down]], float), np.array([r[1] for r in rows[down]]), np.array([r[2] for r in rows[down]])
    truth[down], dates[down], odds[down] = y, d, {}
    for left in sorted(set(d) | set(np.unique([r[2] for r in rows[not down]]))):
        k = d != left
        mu, sd = X[k].mean(0), X[k].std(0) + 1e-9
        Z = np.c_[np.ones(len(X)), (X - mu) / sd]
        b = ridge(Z[k], y[k], 0, np.r_[0, np.full(X.shape[1], 3.0)])
        odds[down][left] = np.clip(Z @ b, -8, 8)


def gain(move):
    """move: minutes for each companion. Returns the gain in % and wrong forecasts fewer per 100"""
    found = {True: [], False: []}
    for w in herd:
        for m in mates[w]:
            for came_up, times in ((True, m.b), (False, m.a)):
                for e in times:
                    q = m.span(e - 1)
                    if q is None or m.span(e) != q or e <= q[0]:
                        continue
                    t = np.ceil(e / 60) * 60 - move.get(m.name, 0) * 60
                    if (w.name, t) in index and near(w, m, t):
                        down, i = index[w.name, t]
                        if down == came_up and m.span(t) is not None:
                            found[came_up].append(i)
    own = told = base = 0
    wrong, n = 0, 0
    for down, ii in found.items():
        ii = np.array(ii)
        for left in set(dates[down][ii]):
            k = dates[down][ii] == left
            L, y = odds[down][left][ii], truth[down][ii]
            if (~k).sum() < 5:
                continue
            b = ridge(np.ones(((~k).sum(), 1)), y[~k], L[~k], np.array([2.0]))[0]
            p, q = 1 / (1 + np.exp(-L[k])), 1 / (1 + np.exp(-L[k] - b))
            base += ((p - y[k]) ** 2).sum(); told += ((q - y[k]) ** 2).sum(); n += k.sum()
            wrong += ((p >= .5) != (y[k] > .5)).sum() - ((q >= .5) != (y[k] > .5)).sum(); own += ((p >= .5) != (y[k] > .5)).sum()
    return 100 * (1 - told / base), 100 * wrong / n, len(found[True]), len(found[False]), 100 * own / n


real = gain({})
random.seed(3)
null = np.array([gain({w.name: random.choice((-1, 1)) * random.randint(30, 120) for w in herd})[:2] for _ in range(int(sys.argv[2]) if len(sys.argv) > 2 else 99)])
print(f"cases {real[2]} after came up, {real[3]} after went down; own forecast wrong in {real[4]:.1f} of 100")
print(f"gain {real[0]:+.2f}% , moved companions {null[:, 0].mean():+.2f}%, difference {real[0] - null[:, 0].mean():+.2f}%; p {(1 + (null[:, 0] >= real[0]).sum()) / (len(null) + 1):.3f}")
print(f"wrong forecasts fewer per 100: {real[1] - null[:, 1].mean():+.2f}")
