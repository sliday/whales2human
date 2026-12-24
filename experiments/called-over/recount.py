"""Second count of the planned test, written from plan.md, sharing no code with score.py. Same agent.
python -I experiments/called-over/recount.py DIR      needs xlrd==2.0.2 and numpy"""
import csv, glob, os, re, sys
import numpy as np
import xlrd

D = sys.argv[1]
DAYS = {}                                      # (collection, day) -> list of recordings -> list of click arrays


def put(coll, day, rows):
    DAYS.setdefault((coll, day), []).append(rows)


def clicks(start, gaps):
    g = []
    for x in gaps:
        v = float(x) if x not in ("", None) else 0.0
        if not v > 0:
            break
        g.append(v)
    return float(start) + np.concatenate([[0.0], np.cumsum(g)])


tag = {}
for r in csv.DictReader(open(D + "/S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig")):
    c = clicks(r["TsTo"], [r["ICI%d" % k] for k in range(1, 41)])
    tag.setdefault(r["Tag"], []).append((c, len(c) == round(float(r["nClicks"]))))
day = {}
for t in tag:                                  # the tag with most codas on each day of the year
    if t[2:5] not in day or len(tag[t]) > len(tag[day[t[2:5]]]):
        day[t[2:5]] = t
for t in day.values():
    put("tags 2014-16", t, tag[t])
for p in sorted(glob.glob(D + "/S04/*.xls")):
    n = os.path.basename(p)[:-4]
    if n in ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"):
        continue
    s = xlrd.open_workbook(p).sheet_by_index(0)
    put("tags May 2018", n[:5], [(np.array(sorted(v for v in s.row_values(i)[4:] if v != ""), float), True) for i in range(1, s.nrows)])
num = lambda p: int(re.search(r"-(\d+)", os.path.basename(p))[1])
for p in sorted(glob.glob(D + "/Remote/*.xls"), key=lambda p: (num(p), p)):
    k = num(p)
    block = next((b for b in ((37, 38), (104, 109), (163, 164), (181, 184), (190, 192), (203, 205), (221, 225)) if b[0] <= k <= b[1]), k)
    s = xlrd.open_workbook(p).sheet_by_index(0)
    put("remote 2022-23", str(block), [(np.array(sorted(v for v in s.row_values(i) if v != ""), float), True) for i in range(s.nrows)])
birth = {}
for r in csv.reader(open(D + "/S05/Haifa_annotations.csv", encoding="utf-8-sig")):
    if r[0] != "Recording":
        birth.setdefault(r[0], []).append((clicks(r[3], r[4:]), True))
for k, v in birth.items():
    put("birth 2023", k, v)


def same(a, b):
    if a[0] < b[0]:
        a, b = b, a
    if np.min(np.abs(a[:, None] - b[None, :])) <= .001:
        return True
    s, l = (a, b) if len(a) <= len(b) else (b, a)
    for lag in (l[None, :] - s[:2, None]).ravel():
        near = np.min(np.abs(s[:, None] + lag - l[None, :]), axis=1) <= .003
        if near.sum() >= max(3, len(s) - 1):
            return True
    return False


total = {}
for (coll, d), recs in DAYS.items():
    C = []                                     # recording, start, log gaps, relative times, entry
    for i, rows in enumerate(recs):
        rows = sorted((r for r in rows if len(r[0]) > 1), key=lambda r: tuple(r[0]))
        kept = []
        for c in rows:
            if not any(c[0][0] - k[0][0] <= 2 and same(c[0], k[0]) for k in kept[-40:]):
                kept.append(c)
        A = np.array([c[0][0] for c in kept])
        Z = np.array([c[0][-1] for c in kept])
        for j, (c, whole) in enumerate(kept):
            busy = (Z >= c[0] - .15) & (A <= c[0] + .15)
            busy[j] = False
            if not whole or len(c) < 3 or busy.any():
                continue
            e = A[(A > c[0]) & (A <= c[-1])]
            C.append((i, c[0], np.log(np.diff(c)), c - c[0], e.min() - c[0] if len(e) else np.inf))

    def peers(a, k):
        ok = [c for c in C if c is not a and len(c[3]) >= k and c[4] > c[3][k - 1] and np.all(np.abs(c[2][:k - 1] - a[2][:k - 1]) <= .15)]
        return sorted(ok, key=lambda c: (c[0] != a[0], abs(c[1] - a[1])))[:5]

    def follow(a, k):
        seen = False
        for k in range(k, len(a[3]) + 1):
            m = peers(a, k)
            if len(m) < 3:
                continue
            share, end = np.mean([len(c[3]) == k for c in m]), len(a[3]) == k
            if share >= .8:
                return "as foretold" if end else "ran on"
            if share <= .2 + 1e-12:
                seen = True
                if end:
                    return "early"
        return "as foretold" if seen else None

    s = total.setdefault(coll, np.zeros(6))
    for a in C:
        if not np.isfinite(a[4]):
            continue
        late = np.flatnonzero(a[3][2:] >= a[4] + .15)
        if not len(late):
            continue
        k = late[0] + 3
        m = peers(a, k)
        own_way = follow(a, k) if len(m) >= 3 else None
        ref = [w for w in (follow(c, k) for c in m) if w] if own_way else []
        if not ref:
            s[5] += 1
            continue
        s += [1, own_way == "early", np.mean([w == "early" for w in ref]), own_way == "ran on", np.mean([w == "ran on" for w in ref]), 0]

for coll, s in total.items():
    print("%-15s cases %3d, not comparable %3d, early %2d (expected %4.1f), ran on %2d (expected %4.1f)" % (coll, s[0], s[5], s[1], s[2], s[3], s[4]))
