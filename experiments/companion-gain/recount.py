"""Reviewer's recount, written from the rules of plan.md. Imports nothing from companion_gain.py or check.py.

    python -I recount.py INPUTS

Each whale is one row of whole minutes on the common clock (UTC, or the clock of the first tag off Dominica).
States are 1 down, 0 not down, -1 unknown. NumPy, and SciPy only to read the .mat files."""
import csv
import io
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timezone

import numpy as np
from scipy.io import loadmat

IN = sys.argv[1]
utc = lambda s, f="%Y-%m-%d %H:%M:%S": datetime.strptime(s, f).replace(tzinfo=timezone.utc).timestamp()
WHALES = []      # dict: name, team, m0 (first minute), s (state), began (minutes in state, nan unknown), z, up (m/s), xy, done0, done1


def finish(name, team, m0, spells, n, z=None, vz=None, xy=None):
    """spells: (start, end, state, start seen, end seen), minutes on the common clock"""
    s, began = np.full(n, -1), np.full(n, np.nan)
    done = {0: [], 1: []}
    for a, b, st, seen, over in spells:
        i, j = max(int(np.ceil(a)) - m0, 0), min(int(np.ceil(b)) - m0, n)
        s[i:j] = st
        if seen:
            began[i:j] = m0 + np.arange(i, j) - a
            if over:
                done[st].append((b, b - a))
    WHALES.append(dict(name=name, team=team, m0=m0, s=s, began=began, z=z, vz=vz, xy=xy, done=done))


def depth_whale(name, team, t, p, fixes=None):
    t = np.rint(t).astype(int)
    grid = np.arange(t[0], t[-1] + 1)
    k = np.searchsorted(t, grid, side="right") - 1
    d = np.where(grid - t[k] > 600, np.nan, p[k])
    first = (-t[0]) % 60
    grid, d = grid[first:], d[first:]
    n, m0 = len(grid) // 60, int(grid[0] // 60)
    wet = np.where(np.isnan(d), False, d >= 10)
    turn = np.flatnonzero(np.diff(wet.astype(int))) + 1
    edge = np.concatenate([[0], turn, [len(d)]])
    spells, last, known = [], grid[0] / 60, False
    for a, b in zip(edge[:-1], edge[1:]):
        if wet[a] and np.nanmax(d[a:b]) >= 200:
            A, B = grid[a] / 60, (grid[b - 1] + 1) / 60
            spells += [(last, A, 0, known, True), (A, B, 1, a > 0, b < len(d))]
            last, known = B, True
    spells.append((last, m0 + n, 0, known, False))
    at = np.arange(n) * 60
    z = d[at]
    vz = np.concatenate([[0.0], (z[1:] - z[:-1]) / 60])
    xy = None
    if fixes is not None:
        f = np.array(sorted(fixes))
        T = (m0 + np.arange(n)) * 60.0
        r = np.searchsorted(f[:, 0], T, side="left")
        good = (r > 0) & (r < len(f))
        rr = np.clip(r, 1, len(f) - 1)
        good &= f[rr, 0] - f[rr - 1, 0] <= 4 * 3600
        xy = np.stack([np.where(good, np.interp(T, f[:, 0], f[:, c]), np.nan) for c in (1, 2)], 1)
    finish(name, team, m0, spells, n, z, vz, xy)


# Dominica: second tag offsets and seconds on the whale (plan rule 2, from deployments.csv, T-1229, T-2023)
TAGS = """14_106a 0 9925 30598|14_106b 12898 0 32117|14_114a 0 3050 27988|14_114b 4286 0 23339|14_119a 0 697 33363|14_119b 1870.17 0 31572
15_078a 0 0 35538|15_078b 1224.22 642 18930|15_078c 2466.84 0 16346|15_090a 0 0 36851|15_090b 1449.72 0 32423|15_091a 0 0 31504
15_091b 2011.47 5373 29500|15_100a 0 0 20510|15_100b 2751 0 33917""".replace("\n", "|").split("|")
for row in TAGS:
    tag, off, on, end = row.split()
    M = loadmat(f"{IN}/S06-depth/sw{tag}prh10.mat", variable_names=["p", "fs"])
    p, fs = M["p"].ravel().astype(float), float(M["fs"].item())
    sec = np.arange(int(on), min(int(end), int((len(p) - 1) / fs)))
    clock = sec + float(off) + np.where((tag == "15_091a") & (sec > 6432), 11.23, 0.0)
    depth_whale(tag, "dominica " + tag[:6], clock, p[np.rint(sec * fs).astype(int)])

gps = defaultdict(list)
for r in csv.DictReader(open(f"{IN}/irvine-goc-gps/gps.csv", newline="")):
    if r["manually-marked-outlier"].lower() != "true" and r["location-lat"] and float(r["gps:satellite-count"] or 0) >= 5:
        gps[r["individual-local-identifier"]].append((utc(r["timestamp"][:19]), float(r["location-long"]) * 98.6, float(r["location-lat"]) * 111.195))
box = zipfile.ZipFile(f"{IN}/irvine-goc/accessory.csv.zip")
inner = [n for n in box.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n][0]
trace, midnight = defaultdict(list), {}
for r in csv.DictReader(io.TextIOWrapper(box.open(inner), "utf-8")):
    s, v = r["timestamp"], r["bar:barometric-depth"]
    if v and s.startswith("2007"):
        d = s[:10]
        if d not in midnight:
            midnight[d] = utc(d, "%Y-%m-%d")
        trace[r["individual-local-identifier"]].append((midnight[d] + 3600 * int(s[11:13]) + 60 * int(s[14:16]) + float(s[17:]), -float(v)))
for k in sorted(trace):
    a = np.array(sorted(trace[k]))
    top = a[a[:, 1] < 6, 1]
    val, cnt = np.unique(top, return_counts=True)
    depth_whale(k, "gulf", a[:, 0], a[:, 1] - val[cnt.argmax()], gps[k])

rows = defaultdict(list)
for r in csv.DictReader(open(f"{IN}/joyce-bahamas-4989990/BEHAV.csv", newline="")):
    if r["Ptt"] in ("111665", "111666", "111671", "111673"):
        rows[r["Ptt"]].append((utc(r["Start"], "%m/%d/%Y %H:%M") / 60, utc(r["End"], "%m/%d/%Y %H:%M") / 60, r["What"], r["DepthMin"]))
for k in sorted(rows):
    heard = []
    for a, b, what, _ in sorted(rows[k]):
        if what == "Message":
            if heard and a - heard[-1][1] <= 2:
                heard[-1][1] = max(heard[-1][1], b)
            else:
                heard.append([a, b])
    deep = sorted((a, b) for a, b, what, z in rows[k] if what == "Dive" and z not in ("", "NA") and float(z) >= 200)
    m0, m1 = int(min(h[0] for h in heard)), int(max(h[1] for h in heard))
    spells = []
    for lo, hi in heard:
        last, known = lo, False
        for a, b in deep:
            if a >= lo - 1 and b <= hi + 1:
                if a > last:
                    spells.append((last, a, 0, known, True))
                spells.append((a, b, 1, True, True))
                last, known = b, True
        spells.append((last, hi, 0, known, False))
    finish(k, "bahamas " + ("2012" if k < "111670" else "2013"), m0, spells, m1 - m0 + 1)

TEAM = defaultdict(list)
for i, w in enumerate(WHALES):
    TEAM[w["team"]].append(i)

# usual dive and rest of all whales (each whale counts the same)
PRIOR = [np.mean([np.mean([min(x, 30) for _, x in w["done"][0]]) for w in WHALES if w["done"][0]]), np.mean([np.mean([x for _, x in w["done"][1]]) for w in WHALES if w["done"][1]])]


def features(w):
    n = len(w["s"])
    use, last = np.zeros((2, n)), np.zeros((2, n))
    for st, cap in ((0, 30.0), (1, 120.0)):
        use[st], last[st] = PRIOR[st], PRIOR[st]
        tot, k = 2 * PRIOR[st], 2
        for end, length in sorted(w["done"][st]):
            tot, k = tot + min(length, cap), k + 1
            i = max(int(np.ceil(end)) - w["m0"], 0)
            use[st, i:], last[st, i:] = tot / k, min(length, cap)
    e = np.nan_to_num(w["began"])
    has = w["z"] is not None
    z, v = (np.nan_to_num(w["z"]), np.nan_to_num(w["vz"])) if has else (np.zeros(n), np.zeros(n))
    rise, sink, one = (v < -.5) * 1.0, (v > .5) * 1.0, np.full(n, float(has))
    x, y = e / use[1], e / use[0]
    down = [x] + [np.clip(x - k, 0, None) for k in (.5, .7, .85, 1, 1.2)] + [last[1] / use[1], one, rise, sink, z / 500, rise * z / 500]
    not_ = [y] + [np.clip(y - k, 0, None) for k in (.5, 1, 1.5, 2.5, 4)] + [last[0] / use[0], last[1] / use[1], last[1] / 40, one, one * (z > 10), sink]
    return np.array(not_).T, np.array(down).T


def close(i, j, minute):
    a, b = WHALES[i], WHALES[j]
    if a["xy"] is None:
        return True
    q, r = minute - a["m0"], minute - b["m0"]
    if not (0 <= q < len(a["s"]) and 0 <= r < len(b["s"])):
        return False
    return bool(np.hypot(*(a["xy"][q] - b["xy"][r])) <= 10)


def date(w, minute):
    return w["team"] if w["team"].startswith("dominica") else f"{w['team']} {minute // 1440}"


# every minute that can be forecast
key, X, Y, S, D = {}, ([], []), ([], []), [], ([], [])
for i, w in enumerate(WHALES):
    F = features(w)
    n = len(w["s"])
    for q in range(n - 10):
        st = w["s"][q]
        if st < 0 or np.isnan(w["began"][q]):
            continue
        minute = w["m0"] + q
        ok = False
        for j in TEAM[w["team"]]:
            b = WHALES[j]
            r = minute - b["m0"]
            if j != i and 0 <= r < len(b["s"]) and not np.isnan(b["began"][r]) and close(i, j, minute):
                ok = True
                break
        if not ok:
            continue
        ahead = w["s"][q + 1:q + 11]
        hit = np.flatnonzero(ahead == 1 - st)
        hole = np.flatnonzero(ahead == -1)
        if len(hole) and (not len(hit) or hole[0] < hit[0]):
            continue
        key[i, minute] = (st, len(Y[st]))
        X[st].append(F[st][q]); Y[st].append(float(len(hit) > 0)); D[st].append(date(w, minute))
X = [np.array(x) for x in X]; Y = [np.array(y) for y in Y]; D = [np.array(d) for d in D]
ALL = np.unique(np.concatenate(D))
sig = lambda x: 1 / (1 + np.exp(-x))


def newton(A, y, pen, off=0.0):
    b = np.zeros(A.shape[1])
    for _ in range(40):
        p = sig(A @ b + off)
        step = np.linalg.solve(A.T @ (A * (p * (1 - p))[:, None]) + np.diag(pen), A.T @ (y - p) - pen * b)
        b += step
        if abs(step).max() < 1e-7:
            break
    return b


ODDS = ([], [])         # [state][date index] -> log odds of every row from a fit without that date
for st in (0, 1):
    for g in ALL:
        tr = D[st] != g
        mu, sd = X[st][tr].mean(0), X[st][tr].std(0)
        A = np.c_[np.ones(len(X[st])), (X[st] - mu) / np.where(sd > 0, sd, 1)]
        ODDS[st].append(np.clip(A @ newton(A[tr], Y[st][tr], np.r_[1e-9, np.full(A.shape[1] - 1, 3.0)]), -8, 8))
CODE = [np.searchsorted(ALL, d) for d in D]


def find(shift):
    """cases: (state the companion left, row, whale, minute of forecast)"""
    out = []
    for i, w in enumerate(WHALES):
        for j in TEAM[w["team"]]:
            if i == j:
                continue
            s = WHALES[j]["s"]
            e = np.flatnonzero((s[1:] == 1 - s[:-1]) & (s[1:] >= 0) & (s[:-1] >= 0)) + 1
            for q in e:
                minute = int(q) + WHALES[j]["m0"] - shift[j]
                k = key.get((i, minute))
                if k and k[0] == s[q - 1] and close(i, j, minute):
                    out.append((k[0], k[1], i, minute))
    return out


def score(C):
    """by date and kind: own squared error, told squared error, own wrong, told wrong, cases"""
    out = np.zeros((2, len(ALL), 5))
    for st in (0, 1):
        r = np.array([c[1] for c in C if c[0] == st], int)
        g, y = CODE[st][r], Y[st][r]
        for d in np.unique(g):
            te, L = g == d, ODDS[st][d][r]
            b = newton(np.ones(((~te).sum(), 1)), y[~te], np.array([2.0]), L[~te])[0]
            p, q, t = sig(L[te]), sig(L[te] + b), y[te]
            out[st, d] = ((p - t) ** 2).sum(), ((q - t) ** 2).sum(), ((p >= .5) != (t > .5)).sum(), ((q >= .5) != (t > .5)).sum(), te.sum()
    return out


rng = np.random.default_rng(7)
still = [0] * len(WHALES)
C = find(still)
real = score(C)
N = 499
moved = np.array([score(find((rng.integers(30, 121, len(WHALES)) * rng.choice([-1, 1], len(WHALES))).tolist())) for _ in range(N)])
encounter = np.array([("gulf March" if int(a.split()[1]) < 13605 else "gulf April") if a.startswith("gulf") else " ".join(a.split()[:2]) for a in ALL])


def report(name, kinds, dates=None):
    k = np.ones(len(ALL), bool) if dates is None else dates
    A, B = real[kinds].sum(0)[k], moved[:, kinds].sum(1)[:, k]
    gain = lambda S: 100 * (1 - S[..., 1].sum(-1) / S[..., 0].sum(-1))
    bad = lambda S: 100 * (S[..., 2].sum(-1) - S[..., 3].sum(-1)) / S[..., 4].sum(-1)
    null, m = gain(B), B.mean(0)
    def spread(unit, f):
        u = np.unique(unit)
        a, b = (np.array([M[unit == q].sum(0) for q in u]) for M in (A, m))
        pick = rng.integers(0, len(u), (10000, len(u)))
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.nanpercentile(f(a[pick]) - f(b[pick]), [2.5, 97.5])
    d, e, h = spread(np.arange(k.sum()), gain), spread(encounter[k], gain), spread(np.arange(k.sum()), bad)
    print(f"{name:24s} {int(A[:, 4].sum()):5d} cases {int((A[:, 4] > 0).sum()):3d} dates  own wrong {100 * A[:, 2].sum() / A[:, 4].sum():4.1f}  gain {gain(A) - null.mean():+5.2f}%"
          f"  dates redrawn {d[0]:+.1f} to {d[1]:+.1f}  encounters redrawn {e[0]:+.1f} to {e[1]:+.1f}  p {(1 + (null >= gain(A)).sum()) / (N + 1):.3f}"
          f"  wrong fewer per 100 {bad(A) - bad(B).mean():+.2f} ({h[0]:+.2f} to {h[1]:+.2f})")


print(f"{len(WHALES)} whales, {sum(map(len, Y))} minutes that can be forecast; {N} moved copies; common clock")
report("ALL", [0, 1])
report("companion came up", [1])
report("companion went down", [0])
for sea in ("gulf", "dominica", "bahamas"):
    report("  " + sea, [0, 1], np.char.startswith(ALL.astype(str), sea))
report("  outside the gulf", [0, 1], ~np.char.startswith(ALL.astype(str), "gulf"))
report("  gulf March, went down", [0], encounter == "gulf March")
report("  gulf April, went down", [0], encounter == "gulf April")

print("\nHow much of it is separate")
print(f"  {len(C)} cases are {len({(c[2], c[3]) for c in C})} different moments of {len({c[2] for c in C})} whales")
ends = defaultdict(int)
for st, r, i, minute in C:
    w = WHALES[i]
    q = minute - w["m0"]
    if Y[st][r]:
        q += 1 + int(np.flatnonzero(w["s"][q + 1:q + 11] == 1 - st)[0])
        ends[st, i, q] += 1
print(f"  {sum(ends.values())} cases that followed are {len(ends)} different moves of the whale; the largest number of cases on one move is {max(ends.values())}")

print("\nWhole minutes from the forecast to the whale's own move, cases against the mean of moved companions (rate times cases)")


def lags(C, st):
    v = []
    for s, r, i, minute in C:
        if s == st:
            w = WHALES[i]
            q = minute - w["m0"]
            h = np.flatnonzero(w["s"][q + 1:q + 11] == 1 - st)
            v.append(h[0] + 1 if len(h) else 99)
    return np.bincount(np.minimum(v, 11), minlength=12)[1:11], len(v)


draws = [find((rng.integers(30, 121, len(WHALES)) * rng.choice([-1, 1], len(WHALES))).tolist()) for _ in range(199)]
for st, name in ((0, "went down"), (1, "came up")):
    a, n = lags(C, st)
    b = np.array([x / k * n for x, k in (lags(c, st) for c in draws)])
    for lo, hi in ((1, 1), (2, 2), (3, 5), (6, 10)):
        v = b[:, lo - 1:hi].sum(1)
        print(f"  {name:10s} minute {lo:2d} to {hi:2d} after the forecast: {a[lo - 1:hi].sum():3d}  moved {v.mean():5.1f} ({np.percentile(v, 2.5):.0f} to {np.percentile(v, 97.5):.0f})")
