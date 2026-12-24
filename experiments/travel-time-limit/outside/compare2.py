"""Second part: my recount of the remaining sets and of the checks, and how firmly the verdicts stand."""
import csv
from collections import defaultdict

import numpy as np

from compare import N, P, SIX, col, show, theirs, word

print("\n== 5. my recount of the remaining sets and of the checks")
rest = defaultdict(list)
for r in csv.DictReader(open("planted-sets-rest.csv")):
    rest[int(r["cell"])].append(r)
first = defaultdict(list)
for r in csv.DictReader(open("planted-sets.csv")):
    first[int(r["cell"])].append(r)
f = lambda q: float(q) if q else np.nan
for c, rows in sorted(rest.items()):
    worst, flips, mv = 0, 0, 0
    pairs = [("pooled", "recomputed_pooled", P), ("nearest", "recomputed_nearest_pooled", N)]
    if rows[0]["pooled_old_r"]:
        pairs += [("pooled_old_r", "published_pooled", P), ("nearest_old_r", "published_nearest_pooled", N)]
    if c in (20, 22, 24):
        pairs.append(("told", "told", N))
    for r in rows:
        b = theirs[c][int(r["i"])]
        mv += [r["move1"], r["move2"], r["move3"]] != [b["move1"], b["move2"], b["move3"]]
        for x, y, line in pairs:
            d = abs(f(r[x]) - f(b[y])); worst = max(worst, d); flips += (f(r[x]) <= line) != (f(b[y]) <= line)
            if not d <= 1e-6: print("   over 1e-6:", c, r["i"], x, r[x], b[y])
    print(f"cell {c}: {len(rows)} sets, moves differ {mv}, columns {[p[0] for p in pairs]}, largest difference {worst:.2g}, sides differ {flips}")
print("my own counts, all sets, and without sets that have a click stepping back in time")
for c in SIX:
    a = [(f(r["pooled"]), f(r["nearest"]), int(r["clicks_not_after_the_one_before"])) for r in first[c]] + \
        [(f(r["pooled"]), f(r["nearest"]), int(r["clicks_not_after"])) for r in rest[c]]
    a = np.array(a); assert len(a) == SIX[c]
    m = (a[:, 0] <= P) & ((a[:, 1] <= N) | (c in (4, 5, 7))); g = a[:, 2] == 0
    print(f"  cell {c}: {show(int(m.sum()), len(a))} | clean sets {g.sum()}: {show(int(m[g].sum()), int(g.sum()))} | misses among the others {int(m[~g].sum())} of {int((~g).sum())}")

print("\n== 6. how firm")
p = {c: col(c, "recomputed_pooled") for c in SIX}; n = {c: col(c, "recomputed_nearest_pooled") for c in SIX}
grid = np.round(np.arange(0, 40, 0.01), 2)
ok = [t for t in grid if word(int((p[4] <= t).sum()), 1500) == "open" and word(int((p[5] <= t).sum()), 400) == "open" and word(int((p[7] <= t).sum()), 600) == "closed"]
print("question 1 stays supported for a published pooled value from", min(ok), "to", max(ok))
s = lambda c, t, u: word(int(((p[c] <= t) & (n[c] <= u)).sum()), SIX[c])
ok = [t for t in grid if s(23, t, N) == s(24, t, N) == "open" and s(8, t, N) == "closed"]
print("question 2: pooled value from", min(ok), "to", max(ok), "with the nearest value as published")
ok = [t for t in grid if s(23, P, t) == s(24, P, t) == "open" and s(8, P, t) == "closed"]
print("question 2: nearest value from", min(ok), "to", max(ok), "with the pooled value as published")
for c in (4, 5, 7):
    print(f"published r, cell {c}:", show(int((col(c, 'published_pooled') <= P).sum()), SIX[c]))
for c in (8, 23, 24):
    print(f"published r, missed by both, cell {c}:", show(int(((col(c, 'published_pooled') <= P) & (col(c, 'published_nearest_pooled') <= N)).sum()), SIX[c]))
for d, v in (("2017-07-16", 4.0460), ("2017-09-18", 32.7346), ("2017-10-28", 36.8887)):
    print(d, "own value:", *(f"cell {c} {show(int((col(c, 'recomputed_' + d) <= v).sum()), SIX[c])};" for c in (4, 5, 7)))
print("no push, both missed:", int(((col(21, "recomputed_pooled") <= P) & (col(21, "recomputed_nearest_pooled") <= N)).sum()), "of 50")
