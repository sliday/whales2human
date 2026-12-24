"""Second program for plan.md, written from its text. Shares no code with score.py.

    python3 -I experiments/voice-or-mover/check.py DIR

The files are read by the reader inside ../meerkat-control/review_check.py, which is cut out as text because
that program runs on import. Same agent as score.py, so this checks the program, not the idea.
"""
import bisect
import csv
import math
import pathlib
import statistics
import sys

import numpy as np

DIR = sys.argv[1]
src = (pathlib.Path(__file__).resolve().parent.parent / "meerkat-control" / "review_check.py").read_text()
a = src.index("def unpack(")
space = {}
exec("import gzip, struct, sys\nfrom array import array\n" + src[a:src.index("\n\n\n", a)], space)
unpack = space["unpack"]

rows = {}
with open(DIR + "/all_calls_sync_resolved_2023-09-10_cc_sn_filt_with_oor_anon.csv", encoding="latin1", newline="") as f:
    for r in csv.DictReader(f):
        if r["isCall"] == "1" and r["focalType"] == "F":
            rows[(r["ind"], r["t0GPS_UTC"], r["tendGPS_UTC"])] = r
moves = {}
for r in rows.values():
    if "mo" in r["stn_call_type"].split():
        moves.setdefault(r["date"], []).append((r["ind"], r["t0GPS_UTC"]))
dates_with_calls = {r["date"] for r in rows.values()}


def length(p, q):
    return math.dist(p, q) if p and q else None


def middle(points):
    points = [p for p in points if p]
    return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)) if points else None


def day_table(X, Y, gps, aud, n, lo, hi, codes, clock, called):
    """Every qualifying moment of one date as (caller, step, kind for after, kind for mirror, act, numbers)."""
    M = (hi - lo + 9) // 10
    pos = [[None] * M for _ in range(n)]
    for i in range(n):
        for k in range(M):
            v = [(X[s * n + i], Y[s * n + i]) for s in range(lo + 10 * k - 2, lo + 10 * k + 3) if lo <= s < hi and gps[s * n + i] == 1]
            v = [p for p in v if p[0] == p[0]]
            if len(v) >= 3:
                pos[i][k] = (statistics.median(p[0] for p in v), statistics.median(p[1] for p in v))
    on = [[aud[(lo + 10 * k) * n + i] == 1 for k in range(M)] for i in range(n)]
    when = [[] for _ in range(n)]
    for who, stamp in called:
        when[codes.index(who)].append(clock[stamp[:19]] - lo + float("0" + (stamp[19:] or ".0")))
    begin = [set() for _ in range(n)]
    # step k knows a call if it began less than 2 s after k (the position at k uses two later seconds)
    known = [[] for _ in range(n)]
    for i in range(n):
        when[i].sort()
        for q, s in enumerate(when[i]):
            step = math.floor((s - 2) / 10)
            known[i].append(step + 1)
            if q == 0 or s - when[i][q - 1] > 120:
                begin[i].add(step)

    def lately(i, k):
        q = bisect.bisect_right(known[i], k)
        return q > 0 and k - known[i][q - 1] < 12
    out = []
    for i in range(n):
        for k in range(30, M - 12):
            if not all(on[i][k - 12:k + 2]) or lately(i, k):
                continue
            me, ago60, ago20, in60, in120 = (pos[i][x] for x in (k, k - 6, k - 2, k + 6, k + 12))
            if not (me and ago60 and ago20 and in60 and in120):
                continue
            for j in range(n):
                c = pos[j]
                if j == i or not c[k] or not c[k - 6] or not c[k - 1] or not c[k - 30] or any(c[k + x] is None for x in range(1, 13)):
                    continue
                d = length(me, c[k])
                if length(c[k], c[k - 6]) > 5 or length(c[k], c[k - 1]) > 2 or not 5 <= d <= 50:
                    continue
                o = [x for x in range(n) if x != i and x != j]
                if sum(on[x][k] for x in o) < 2:
                    continue
                u = ((me[0] - c[k][0]) / d, (me[1] - c[k][1]) / d)
                along = lambda p, q: (p[0] - q[0]) * u[0] + (p[1] - q[1]) * u[1]
                walked = [length(pos[x][k], pos[x][k - 6]) for x in o]
                walked = [w for w in walked if w is not None]
                was = [(pos[x][k], pos[x][k - 12]) for x in o if pos[x][k] and pos[x][k - 12]]
                if not walked or not was:
                    continue
                num = [math.sqrt(length(me, ago60)), math.sqrt(length(me, ago20)), along(me, ago60),
                       math.sqrt(length(c[k], c[k - 6])), math.sqrt(length(c[k], c[k - 30])), d,
                       sum(w > 5 for w in walked) / len(walked), along(middle([pos[x][k] for x in o]), c[k]),
                       sum(along(p, q) for p, q in was) / len(was), min(3, sum(lately(x, k) for x in o)), float(lately(j, k)), k / 6,
                       math.sqrt(length(me, in60)), math.sqrt(length(me, in120)), along(in120, me)]
                act = max(along(c[k + x], c[k]) for x in range(1, 13)) >= 10
                still = not any(lately(i, k + x) for x in range(1, 13))
                out.append((i, k, k in begin[i], still and (k + 12) in begin[i], still, float(act), num))
    return out


table = {}
for g in ("HM2017", "HM2019", "L2019"):
    C, Q = unpack(f"{DIR}/{g}_COORDINATES_all_sessions_anon.RData"), unpack(f"{DIR}/{g}_DATAPRESENCE_all_sessions_anon.RData")
    X, Y = C[g + "_allX"][0], C[g + "_allY"][0]
    n = C[g + "_allX"][1]["dim"][0][0]
    clock = {t: k for k, t in enumerate(C[g + "_timeLine"][0])}
    info = C[g + "_indInfo"]
    codes = info[0][info[1]["names"][0].index("code")][0]
    start = [int(x) - 1 for x in C[g + "_dayIdx"][0]]
    for q, date in enumerate(C[g + "_dates"][0]):
        if date in dates_with_calls:
            table[date] = day_table(X, Y, Q[g + "_gpsOn"][0], Q[g + "_audioOn"][0], n, start[q], start[q + 1], codes, clock,
                                    moves.get(date, []))

weight = np.array([2, 2, 2] + [1] * 9 + [2, 2, 2.0])
for name in ("after", "mirror", "after, silent for the whole window too"):
    part = {}
    for date, rows in table.items():
        if name == "mirror":
            rows = [r for r in rows if r[4]]
            hit = np.array([r[3] for r in rows])
        else:
            hit = np.array([r[2] for r in rows])
        ok = np.array([r[4] for r in rows]) if "silent" in name else np.ones(len(rows), bool)
        part[date] = hit, ~hit & ok, np.array([r[6] for r in rows]), np.array([r[5] for r in rows]), np.array([r[0] for r in rows])
    calls = cases = came = expected = 0
    for date, (hit, quiet, z, y, who) in part.items():
        zo = np.concatenate([p[2][p[1]] for d, p in part.items() if d != date])
        yo = np.concatenate([p[3][p[1]] for d, p in part.items() if d != date])
        sd = zo.std(0)
        cm, cs = zo.mean(0), sd
        form = lambda v: np.column_stack([np.ones(len(v)), (v - cm) / cs, ((v - cm) / cs) ** 2])
        A = form(zo)
        b = np.linalg.solve(A.T @ A + 10 * np.eye(A.shape[1]), A.T @ yo)
        f = np.clip(form(z) @ b, 0, 1)
        for c in np.flatnonzero(hit):
            pool = np.flatnonzero(quiet & (who == who[c]))
            if len(pool) < 50:
                continue
            gap = ((((z[pool] - z[c]) / sd) * weight) ** 2).sum(1)
            ten = pool[np.argsort(gap)[:10]]
            expected += min(1, max(0, y[ten].mean() + f[c] - f[ten].mean()))
            came += y[c]
            cases += 1
        calls += len({(r[0], r[1]) for r, h in zip([r for r in table[date] if name != "mirror" or r[4]], hit) if h})
    print(f"{name:40s} calls {calls} cases {cases} came {came:.0f} expected {expected:.1f} ratio {came / expected:.2f}", flush=True)
