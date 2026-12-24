"""Compare the outside author's numbers with results/. Writes outside-for-verdict.json. python compare.py"""
import csv
import functools
import json
import math
import re

import numpy as np

R = "../results/"
SIX = {4: 1500, 5: 400, 7: 600, 8: 600, 23: 150, 24: 400}
P, N = 9.1166, 12.1248


def tail(k, n, p):                       # P(X <= k)
    if p <= 0: return 1.0
    if p >= 1: return float(k >= n)
    return math.fsum(math.exp(math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1)
                              + j * math.log(p) + (n - j) * math.log1p(-p)) for j in range(k + 1))


def solve(f):                            # f falls in p; root of f = 0.025 by halving
    a, b = 0.0, 1.0
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if f(m) > 0.025 else (a, m)
    return a


def interval(k, n):                      # exact, from binomial sums, no beta function
    hi = 1.0 if k == n else solve(lambda p: tail(k, n, p))
    lo = 0.0 if k == 0 else 1 - solve(lambda q: tail(n - k, n, q))
    return lo, hi


@functools.lru_cache(None)
def word(k, n):
    lo, hi = interval(k, n)
    return "open" if lo > 0.025 else "closed" if hi <= 0.025 else "unclear"


def show(k, n):
    lo, hi = interval(k, n)
    return f"{k} ({100 * k / n:.1f}%, {100 * lo:.1f} to {100 * hi:.1f}) {word(k, n)}"


def cell(c):
    return list(csv.DictReader(open(f"{R}cells/cell-{c:02d}.csv")))


page = open(R + "results.md").read()
theirs = {c: cell(c) for c in range(1, 43)}
col = lambda c, name: np.array([float(r[name]) for r in theirs[c]])

print("== 1. sets 0 to 99, set by set")
mine = {}
for r in csv.DictReader(open("planted-sets.csv")):
    mine[int(r["cell"]), int(r["i"])] = r
for c in SIX:
    dp, dn, mv, flip = [], [], 0, 0
    for i in range(100):
        a, b = mine[c, i], theirs[c][i]
        assert int(b["set"]) == i
        mv += [a["move_0716"], a["move_0918"], a["move_1028"]] != [b["move1"], b["move2"], b["move3"]]
        x, y, z, w = float(a["pooled"]), float(b["recomputed_pooled"]), float(a["nearest"]), float(b["recomputed_nearest_pooled"])
        dp.append(abs(x - y)); dn.append(abs(z - w))
        flip += (x <= P) != (y <= P) or (z <= N) != (w <= N)
    print(f"cell {c}: moves differ {mv}, sides differ {flip}, largest difference pooled {max(dp):.2g} nearest {max(dn):.2g}, over 1e-6: {sum(q > 1e-6 for q in dp + dn)}")

print("== 2. kept share")
k, o = json.load(open(R + "kept.json")), json.load(open("kept-share.json"))
names = {"2017-07-16": "16 July", "2017-09-18": "18 September", "2017-10-28": "28 October"}
for v, key in enumerate(("filled", "gaps", "complete")):
    t = k["recorded"][key]
    same = [t["pair_minutes"], t["clicks"]] == [o["pooled"][v]["pair_minutes"], o["pooled"][v]["clicks"]]
    d = [np.abs(np.array(t["pooled"]) - o["pooled"][v]["relative"]).max()]
    d += [np.abs(np.array(t["by_encounter"][a]) - o[b][v]["relative"]).max() for a, b in names.items()]
    print(key, "counts equal", same, "largest difference pooled and by encounter", ["%.1g" % q for q in d])
out = {"counts": {key: [o["pooled"][v]["pair_minutes"], o["pooled"][v]["clicks"]] for v, key in enumerate(("filled", "gaps", "complete"))},
       "relative": {str(d): [o[g][0]["relative"][o["delays"].index(d)] for g in ("pooled", *names.values())] for d in (1, 2)}}
json.dump(out, open("outside-for-verdict.json", "w"), indent=1)
print(json.dumps(out))

print("== 3. misses in all their sets, exact intervals")
def both(c): return int(((col(c, "recomputed_pooled") <= P) & (col(c, "recomputed_nearest_pooled") <= N)).sum())
bad = 0
for c, n in SIX.items():
    assert len(theirs[c]) == n
    low, near, b = int((col(c, "recomputed_pooled") <= P).sum()), int((col(c, "recomputed_nearest_pooled") <= N).sum()), both(c)
    print(f"cell {c} n={n}: pooled {show(low, n)} | nearest {show(near, n)} | both {show(b, n)}")

print("== every row of the three tables of cells in results.md")
part = page.split("## 3. The cells")[1].split("### By date")[0]
new, rest = part.split("### r published (anchor reading)")
old, missed = rest.split("### Missed by both beats")
clean = lambda q: q.replace("*", "").strip()
checked = 0
for text, tag in ((new, "recomputed"), (old, "published")):
    for line in text.splitlines():
        f = [clean(q) for q in line.strip("| ").split("|")]
        if len(f) == 9 and f[0].isdigit():
            c = int(f[0]); n = len(theirs[c]); x, y = col(c, tag + "_pooled"), col(c, tag + "_nearest_pooled")
            want = [str(n), show(int((x <= P).sum()), n), f"{np.median(x):+.2f}", show(int((y <= N).sum()), n), f"{np.median(y):+.2f}"]
            checked += 1
            if want != f[4:]: bad += 1; print("DIFFERENT", tag, f, want)
for line in missed.splitlines():
    f = [clean(q) for q in line.strip("| ").split("|")]
    if len(f) == 6 and f[0].isdigit():
        c = int(f[0]); checked += 1
        if [str(len(theirs[c])), show(both(c), len(theirs[c]))] != f[4:]: bad += 1; print("DIFFERENT both", f)
val = {"2017-07-16": 4.0460, "2017-09-18": 32.7346, "2017-10-28": 36.8887}
for line in page.split("### By date, cells 1 to 20")[1].split("## 4.")[0].splitlines():
    f = [clean(q) for q in line.strip("| ").split("|")]
    if len(f) == 9 and f[0].isdigit():
        c = int(f[0]); checked += 1
        want = [f"{100 * (col(c, tag + '_' + d) <= v).mean():.1f}%" for tag in ("recomputed", "published") for d, v in val.items()]
        if want != f[3:]: bad += 1; print("DIFFERENT by date", f, want)
kk = {"Filled in (main)": "filled", "Gaps are no push": "gaps", "Complete stretches": "complete"}
for head, src in (("### Recorded whales", "recorded"), ("### Made-up steady whale", "made_up_whale")):
    for line in page.split(head)[1].split("\n#")[0].split("\nCounts")[0].splitlines():
        f = [clean(q) for q in line.strip("| ").split("|")]
        if len(f) == 10 and f[0] in kk:
            t = k[src][kk[f[0]]]
            row = t["pooled"] if f[1] == "pooled" else t["without_heaviest_1_percent"] if "heaviest" in f[1] else \
                t["without"][f[1][8:]] if f[1].startswith("without") else t["by_encounter"][f[1]]
            checked += 1
            if [f"{q:.3f}" for q in row] != f[2:]: bad += 1; print("DIFFERENT kept", f)
print("table rows checked", checked, "different", bad)

print("== 4. checks and verdicts from their rows")
for c, (want, tol) in {1: (20.5, 10), 2: (6.0, 6), 3: (2.5, 4)}.items():
    s = 100 * (col(c, "published_pooled") <= P).mean(); print(f"anchor {c}: {s:.1f} within {tol} of {want}: {abs(s - want) <= tol}")
print("no push", col(21, "published_pooled").mean(), col(21, "published_nearest_pooled").mean())
print("receipt q1", max(col(c, "receipt_s").max() for c in (4, 5, 7, *range(12, 21), 22)), "q2", max(col(c, "receipt_s").max() for c in (8, 23, 24, 25, 26)),
      "other pusher", sum(col(c, "other_pusher").sum() for c in (4, 5, 7, 8, *range(12, 21), 22, 23, 24, 25, 26)))
print("told the delay", np.median(col(20, "told")) / np.median(col(22, "told")), "told the whale", np.median(col(24, "told")) / np.median(col(8, "recomputed_pooled")))
print("cells 4, 5 without sets 0 to 99:", show(int((col(4, "recomputed_pooled")[100:] <= P).sum()), 1400), show(int((col(5, "recomputed_pooled")[100:] <= P).sum()), 300))
print("told the whale at or below 12.1248 in cell 24:", (col(24, "told") <= N).mean())
