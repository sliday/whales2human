"""Checks added after the score. See plan.md, last section.

python3 -I posthoc.py DominicaCodas.csv Results.xlsx
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools
from collections import defaultdict
import numpy as np
import run

p1, p2 = sys.argv[1:]
rows = run.dedupe(run.load(p1))
rec = run.recordings(p2)
rows = [r for r in rows if r["idn"] not in ("0", "9999")]
cells = run.cells_of(rows)
rng = np.random.default_rng(run.SEED + 1)
mean = lambda d: float(np.mean(list(d.values())))

# 1. D2 again, with labels shuffled only inside a recording
by = defaultdict(list)
for r in rows:
    k = (r["unit"], r["idn"], r["date"])
    if k in cells and run.early(k):
        by[(r["date"], r["unit"])].append((r["idn"], rec[r["key"]], r["g"]))


def shuffle_test(blocks, n=4000):
    dates = defaultdict(list)
    for date, w, b, g in blocks:
        names = sorted(set(w))
        lab = np.array([names.index(x) for x in w])
        L = [lab]
        for _ in range(n):
            x = lab.copy()
            for q in sorted(set(b)):
                i = np.flatnonzero(np.array(b) == q)
                x[i] = x[rng.permutation(i)]
            L.append(x)
        L = np.repeat(np.array(L), 4, 1)
        flat = np.array(g).ravel()
        o = np.argsort(flat, kind="stable")
        s = flat[o]
        end = np.append(s[1:] != s[:-1], True)
        L = L[:, o]
        for i, j in itertools.combinations(range(len(names)), 2):
            v = (L == i) / (4 * (lab == i).sum()) - (L == j) / (4 * (lab == j).sum())
            dates[date].append(np.abs(np.cumsum(v, 1)[:, end]).max(1))
    v = np.mean([np.mean(x, 0) for x in dates.values()], 0)
    return len(dates), round(float(v[0]), 4), round(float(v[1:].mean()), 4), (1 + (v[1:] >= v[0] - 1e-12).sum()) / (n + 1)


blocks = []
for (date, unit), v in sorted(by.items()):
    if len({x[0] for x in v}) > 1:
        blocks.append((date, [x[0] for x in v], [x[1] for x in v], [x[2] for x in v]))
print("shuffled over the date       dates, D, shuffled D, p", *shuffle_test([(d, w, [0] * len(w), g) for d, w, _, g in blocks]))
print("shuffled inside a recording  dates, D, shuffled D, p", *shuffle_test(blocks))
for d, w, b, g in blocks:
    print("  ", d, "recordings", len(set(b)), "with two whales", sum(len({x for x, y in zip(w, b) if y == q}) > 1 for q in set(b)),
          "p", f"{shuffle_test([(d, w, b, g)], 2000)[3]:.4f}")

# 2. One recording only: two whales with at least ten codas each
one = defaultdict(list)
for r in rows:
    one[(r["date"], r["unit"], rec[r["key"]], r["idn"])].append(r["g"])
one = {k: np.array(v) for k, v in sorted(one.items()) if len(v) >= 10}

# 3. Same whales, three ways: halves of a day (H), two recordings of a day (R), two days (A)
R = defaultdict(list)
for p, q in itertools.combinations(one, 2):
    if p[3] == q[3] and p[0] == q[0]:
        R[(p[3], p[0])].append(run.draws_between(one[p], one[q], rng).mean())
R = run.group_mean((k[0], np.mean(v)) for k, v in R.items())
nR = sum(1 for p, q in itertools.combinations(one, 2) if p[3] == q[3] and p[0] == q[0])
half = run.group_mean((k[3], run.draws_within(v, rng).mean()) for k, v in one.items() if len(v) >= 20)
A = run.group_mean((p[1], run.draws_between(cells[p], cells[q], rng).mean()) for p, q in itertools.combinations(cells, 2) if p[1] == q[1])
print("pairs of recordings of one whale on one day", nR)
print("halves inside one recording", {k: round(v, 3) for k, v in half.items()}, round(mean(half), 4))
both = sorted(set(R) & set(A))
print("whale  two recordings of a day  two days")
for w in both:
    print("  ", w, round(R[w], 3), round(A[w], 3))
print("   mean", round(np.mean([R[w] for w in both]), 4), round(np.mean([A[w] for w in both]), 4))
AR = []
for p, q in itertools.combinations(one, 2):
    if p[3] == q[3] and p[0] != q[0]:
        AR.append((p[3], run.draws_between(one[p], one[q], rng).mean()))
AR = run.group_mean(AR)
both = sorted(set(R) & set(AR))
print("one recording against one recording: same day", round(np.mean([R[w] for w in both]), 4), "other day", round(np.mean([AR[w] for w in both]), 4), "whales", len(both))

# 4. Added after an outside review of the finished result, 24 December 2026
print("AFTER REVIEW")
late = lambda date: date > "2013"
for name, on in (("boat files, 2005-2010", False), ("bouts of one tag, 2014-2016", True)):
    v = defaultdict(list)
    for p, q in itertools.combinations(one, 2):
        if p[3] == q[3] and p[0] == q[0] and late(p[0]) == on:
            v[p[3]].append(run.draws_between(one[p], one[q], rng).mean())
    v = {k: float(np.mean(x)) for k, x in v.items()}
    print("two recordings of one day,", name, "whales", len(v), "mean", round(mean(v), 4))

# Halves of a day in catalogue order. On tags that is clock order (key follows TsTo), in the boat years it is not.
ordered, shuffled = defaultdict(list), defaultdict(list)
for k, v in cells.items():
    if len(v) >= 20:
        n = len(v) // 2
        ordered[(k[1], late(k[2]))].append(run.draws_between(v[:n], v[n:], rng).mean())
        shuffled[(k[1], late(k[2]))].append(run.draws_within(v, rng).mean())
T7 = {5: 2.776, 7: 2.447}
for name, eras in (("tags only, clock order", (True,)), ("all days, catalogue order", (True, False))):
    o, h = (run.group_mean((w, x) for (w, e), v in d.items() if e in eras for x in v) for d in (ordered, shuffled))
    d = np.array([A[w] - o[w] for w in o if w in A])
    b = d[rng.integers(0, len(d), (5000, len(d)))].mean(1)
    e = T7[len(d)] * d.std(ddof=1) / len(d) ** .5
    print(name, "| whales", len(o), "first half against second", round(mean(o), 4), "random halves", round(mean(h), 4),
          "| two days minus ordered halves", round(d.mean(), 4), "bootstrap", *np.quantile(b, (.025, .975)).round(4),
          "t", round(d.mean() - e, 4), round(d.mean() + e, 4), "positive", int((d > 0).sum()), "of", len(d))

import datetime as dt
near, B = defaultdict(list), defaultdict(list)
for p, q in itertools.combinations(cells, 2):
    if p[1] == q[1]:
        days = (dt.date.fromisoformat(q[2]) - dt.date.fromisoformat(p[2])).days
        near["up to 60 days" if days <= 60 else "more than 60 days"].append((p[1], run.draws_between(cells[p], cells[q], rng).mean()))
    elif run.kind(p, q) == "B":
        t = run.draws_between(cells[p], cells[q], rng).mean()
        B[p[1]].append(t); B[q[1]].append(t)
for k, v in near.items():
    print("one whale on two days,", k, "pairs", len(v), "whales", len(run.group_mean(v)), "mean", round(mean(run.group_mean(v)), 4))
d = np.array([A[w] - np.mean(B[w]) for w in B if w in A])
print("same whales in both classes: two days minus against a unit mate", round(d.mean(), 4), "positive", int((d > 0).sum()), "of", len(d))
