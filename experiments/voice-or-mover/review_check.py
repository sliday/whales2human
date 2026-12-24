"""Reviewer's recount of plan.md, written from its text by another agent than score.py. Shares no code with it.

    python3 -I -W ignore experiments/voice-or-mover/review_check.py DIR      (needs numpy, about a minute)

Has its own small reader of the .RData files. Nothing from the download is run.
"""
import csv
import gzip
import random
import struct
import sys

import numpy as np

DIR = sys.argv[1]


def rdata(path):
    """XDR .RData as nested (value, attributes) pairs."""
    b = gzip.open(path).read()
    at = [7]
    refs = []

    def num():
        at[0] += 4
        return struct.unpack(">i", b[at[0] - 4:at[0]])[0]

    def block(kind, width):
        n = num()
        at[0] += n * width
        return np.frombuffer(b, kind, n, at[0] - n * width)

    def attrs(flag):
        d = {}
        while flag & 255 == 2:
            if flag & 512:
                thing()
            tag = thing() if flag & 1024 else None
            d[tag] = thing()
            flag = num()
        assert flag & 255 == 254
        return d

    def thing():
        flag = num()
        t = flag & 255
        if t in (254, 253, 242, 241, 251, 252, 250):
            return None
        if t == 1:
            refs.append(thing())
            return refs[-1]
        if t == 255:
            return refs[(flag >> 8 or num()) - 1]
        if t == 2:
            return attrs(flag)
        if t == 9:
            n = num()
            if n < 0:
                return None
            at[0] += n
            return b[at[0] - n:at[0]].decode("latin1")
        v = (block(">i4", 4) if t in (10, 13) else block(">f8", 8) if t == 14
             else [thing() for _ in range(num())] if t in (16, 19) else 1 / 0)
        return v, (attrs(num()) if flag & 512 else {})
    v = num()
    num(), num()
    if v == 3:
        n = num()
        at[0] += n
    return thing()


calls, marks = {}, set()
with open(DIR + "/all_calls_sync_resolved_2023-09-10_cc_sn_filt_with_oor_anon.csv", encoding="latin1", newline="") as f:
    for r in csv.DictReader(f):
        key = r["ind"], r["t0GPS_UTC"], r["tendGPS_UTC"]
        if r["isCall"] == "1" and r["focalType"] == "F" and key not in marks:
            marks.add(key)
            calls.setdefault(r["date"], []).append((r["ind"], r["t0GPS_UTC"], set(r["stn_call_type"].split())))

days = []
for g in ("HM2017", "HM2019", "L2019"):
    C = rdata(f"{DIR}/{g}_COORDINATES_all_sessions_anon.RData")
    D = rdata(f"{DIR}/{g}_DATAPRESENCE_all_sessions_anon.RData")
    dim = C[g + "_allX"][1]["dim"][0]
    grid = lambda v: np.asarray(v[0], float).reshape(dim[1], dim[0]).T
    X, Y, gps, aud = grid(C[g + "_allX"]), grid(C[g + "_allY"]), grid(D[g + "_gpsOn"]) == 1, grid(D[g + "_audioOn"]) == 1
    X, Y = np.where(gps, X, np.nan), np.where(gps, Y, np.nan)
    second = {t: k for k, t in enumerate(C[g + "_timeLine"][0])}
    info = C[g + "_indInfo"]
    code = info[0][info[1]["names"][0].index("code")][0]
    edge = [int(x) - 1 for x in C[g + "_dayIdx"][0]]
    for k, date in enumerate(C[g + "_dates"][0]):
        if date not in calls:
            continue
        a, b = edge[k], edge[k + 1]
        step = np.arange(a, b, 10)
        near = step[:, None] + np.arange(-2, 3)
        inside = (near >= a) & (near < b)
        near = np.clip(near, a, b - 1)
        P = []
        for M in (X, Y):
            v = np.where(inside, M[:, near], np.nan)
            few = (~np.isnan(v)).sum(2) < 3
            v[few] = 0
            P.append(np.where(few, np.nan, np.nanmedian(v, axis=2)))
        said = [(second[t[:19]] - a + float("0" + (t[19:] or ".0")), code.index(w), ty) for w, t, ty in calls[date]]
        days.append((g, date, P[0] + 1j * P[1], aud[:, step], said))


def rows_of(day):
    """Every moment and pair that qualifies before any call is looked at, with thirteen of the fifteen numbers."""
    g, date, P, A, _ = day
    n, m = P.shape
    out = []
    for i in range(n):
        for j in set(range(n)) - {i}:
            rest = [x for x in range(n) if x not in (i, j)]
            for t in range(30, m - 12):
                if not A[i, t - 12:t + 2].all() or A[rest, t].sum() < 2:
                    continue
                c, d = P[j, t - 30:t + 13], P[i, t]
                gap = d - c[30]
                if not 5 <= abs(gap) <= 50 or not abs(c[30] - c[24]) <= 5 or not abs(c[30] - c[29]) <= 2 or np.isnan(c[30:]).any():
                    continue
                u = gap.conjugate() / abs(gap)
                w = np.abs(P[rest, t] - P[rest, t - 6])
                w = w[~np.isnan(w)]
                now = P[rest, t]
                drift = now - P[rest, t - 12]
                drift, now = drift[~np.isnan(drift)], now[~np.isnan(now)]
                if not len(w) or not len(drift):
                    continue
                z = [abs(d - P[i, t - 6]) ** .5, abs(d - P[i, t - 2]) ** .5, ((d - P[i, t - 6]) * u).real,
                     abs(c[30] - c[24]) ** .5, abs(c[30] - c[0]) ** .5, abs(gap), (w > 5).mean(),
                     ((now.mean() - c[30]) * u).real, (drift.mean() * u).real, 0, 0, t / 6,
                     abs(P[i, t + 6] - d) ** .5, abs(P[i, t + 12] - d) ** .5, ((P[i, t + 12] - d) * u).real]
                if np.isnan(z).any():
                    continue
                out.append([i, j, t, (((c[31:] - c[30]) * u).real >= 10).any(), *z])
    return np.array(out, float)


base = [rows_of(d) for d in days]

skipped = []


def table(kind, mirror=False, silent=False, during=True, detail=False):
    """(date index, call, came, expected) of every case."""
    parts = []
    for (g, date, P, A, said), R in zip(days, base):
        n, m = P.shape
        when = [sorted(s for s, w, ty in said if w == i and kind in ty) for i in range(n)]
        last = np.full((n, m), -1e9)      # start of the newest call that began less than 2 s after each step
        nxt = np.full((n, m), 1e9)        # start of the next one after that
        for i in range(n):
            for t in range(m):
                past = np.searchsorted(when[i], 10 * t + 2)
                if past:
                    last[i, t] = when[i][past - 1]
                if past < len(when[i]):
                    nxt[i, t] = when[i][past]
        T = 10 * np.arange(m) + 2.0
        # "in the last 120 s" on the 10 s grid: the twelve steps from the first step that knows the call
        fresh = (T - last) < 120
        starts = (nxt < T + 10) & (nxt - last > 120)
        i, j, t = R[:, 0].astype(int), R[:, 1].astype(int), R[:, 2].astype(int)
        z = R[:, 4:].copy()
        heard = fresh[:, t].sum(0) - fresh[i, t] * 1 - fresh[j, t] * 1
        z[:, 9], z[:, 10] = np.minimum(3, heard), fresh[j, t]
        ok = ~fresh[i, t]
        calm = ~fresh[i[:, None], t[:, None] + np.arange(1, 13)].any(1)
        if mirror:
            ok &= calm
            hit = ok & starts[i, t + 12]
            free = ok & ~starts[i, t + 12]
        else:
            hit = ok & starts[i, t]
            free = ok & ~starts[i, t] & (calm if silent else True)
        parts.append((hit, free, z if during else z[:, :12], R[:, 3], i, t, nxt))
    w = np.array([2, 2, 2] + [1] * 9 + [2, 2, 2])[:15 if during else 12]
    out, before_same, before_any = [], [], []
    for d, (hit, free, z, y, i, t, nxt) in enumerate(parts):
        zo = np.concatenate([p[2][p[1]] for e, p in enumerate(parts) if e != d])
        yo = np.concatenate([p[3][p[1]] for e, p in enumerate(parts) if e != d])
        mu, sd = zo.mean(0), zo.std(0)
        F = lambda v: np.hstack([np.ones((len(v), 1)), (v - mu) / sd, ((v - mu) / sd) ** 2])
        G = F(zo)
        f = np.clip(F(z) @ np.linalg.solve(G.T @ G + 10 * np.eye(G.shape[1]), G.T @ yo), 0, 1)
        for c in np.flatnonzero(hit):
            pool = np.flatnonzero(free & (i == i[c]))
            if len(pool) < 50:          # not a rule in plan.md: found in score.py, changes no row of move calls
                skipped.append(kind)
                continue
            ten = pool[np.argsort((((z[pool] - z[c]) / sd * w) ** 2).sum(1))[:10]]
            out.append((d, i[c] * 1e5 + t[c], y[c], np.clip(y[ten].mean() + f[c] - f[ten].mean(), 0, 1)))
            s = nxt[i[c], t[c]]
            mine = nxt[i[ten], t[ten]]
            before_any.append((mine - 10 * t[ten] - 2 < 120).mean())
            before_same.append(((mine == s) & (s - 10 * t[ten] - 2 < 120)).mean())
    out = np.array(out)
    return (out, np.mean(before_any), np.mean(before_same)) if detail else out


rng = random.Random(1)


def stats(x):
    s = np.bincount(x[:, 0].astype(int), x[:, 2] - x[:, 3], len(days))
    o, e = (np.bincount(x[:, 0].astype(int), x[:, k], len(days)) for k in (2, 3))
    p = sum(sum(v * rng.choice((-1, 1)) for v in s) >= s.sum() - 1e-9 for _ in range(4000)) / 4000
    r = sorted(o[q].sum() / e[q].sum() for q in ([rng.randrange(len(days)) for _ in days] for _ in range(2000)))
    return s, f"{x[:, 2].sum() / x[:, 3].sum():.2f} ({r[50]:.2f} to {r[1949]:.2f}) p {p:.3f}"


def show(name, x):
    s, t = stats(x)
    print(f"{name:52s} calls {len({tuple(r) for r in x[:, :2]}):4d} cases {len(x):5d} came {x[:, 2].sum():4.0f} expected {x[:, 3].sum():6.1f} ratio {t}", flush=True)
    return s


print("1. The planned rows")
fw, any_, same = table("mo", detail=True)
mi = table("mo", mirror=True)
a, b = show("move calls, after", fw), show("move calls, mirror", mi)
diff = a - b * fw[:, 3].sum() / mi[:, 3].sum()
print(f"after minus scaled mirror: p {sum(sum(v * rng.choice((-1, 1)) for v in diff) >= diff.sum() - 1e-9 for _ in range(4000)) / 4000:.3f}")
show("without L2019", fw[[days[int(d)][0] != "L2019" for d in fw[:, 0]]])
show("walk before the call only", table("mo", during=False))
show("walk before only, mirror", table("mo", mirror=True, during=False))
print("\n2. The compared moments")
print(f"followed by a move call of the caller within 120 s: {any_:.1%}; by the very call they are compared with: {same:.1%}")
show("compared moments silent throughout", table("mo", silent=True))
show("the same, walk before only", table("mo", silent=True, during=False))
print("\n3. Other calls. The planned rows let 'silent' moments run into a call after it but not in the mirror.")
for kind, name in (("al", "alarm"), ("soc", "social"), ("agg", "aggressive"), ("ld", "lead"), ("sn", "short note"), ("cc", "close")):
    show(name + ", after, as planned", table(kind))
    show(name + ", after, silent throughout as in the mirror", table(kind, silent=True))
    show(name + ", mirror", table(kind, mirror=True))
print("cases left out for fewer than 50 compared moments, a number the plan does not give, by kind of call:",
      {k: skipped.count(k) for k in ("mo", "al", "soc", "agg", "ld", "sn", "cc")})
