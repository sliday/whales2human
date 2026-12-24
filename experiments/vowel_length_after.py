"""Later checks for vowel-length-plan.md, all chosen after the score.

python experiments/vowel_length_after.py INPUTS
"""
import csv
import math
import pathlib
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import vowel_length as V  # noqa: E402

every = V.read(sys.argv[1])
rows = [r for r in every if r["whale"] in V.FOUR]
y = np.array([r["y"] for r in rows])
lab = np.array([r["i"] for r in rows])
who = np.array([r["whale"] for r in rows])
start = np.array([r["start"] for r in rows])
agree = np.array([r["agree"] for r in rows])
gs = V.groups(rows)
rng = np.random.default_rng(4)


def ratio(parts):
    """Ratio of sums over bouts with a leave-one-bout-out 95% interval."""
    s = np.array([p for p in parts if p[1]], float)
    b, n = s[:, 0].sum() / s[:, 1].sum(), len(s)
    left = (s[:, 0].sum() - s[:, 0]) / (s[:, 1].sum() - s[:, 1])
    half = stats.t.ppf(.975, n - 1) * math.sqrt((n - 1) / n * ((left - left.mean()) ** 2).sum())
    return f"{b:+.4f} s [{b - half:+.4f}, {b + half:+.4f}], {int(s[:, 1].sum())} changes in {n} bouts"


def jumps(g, z, ok=None):
    """Sum over neighbours with different labels of (i length - a length), and their number."""
    near = start[g[1:]] - start[g[:-1]] - y[g[:-1]] < 10
    turn = (z[1:] != z[:-1]) & near
    if ok is not None:
        turn &= ok[1:] & ok[:-1]
    return (np.where(z[1:], 1, -1) * (y[g[1:]] - y[g[:-1]]))[turn].sum(), turn.sum()


print("A. Change of length where the label changes, i minus a")
parts = [jumps(g, lab[g]) for g in gs if len(g) > 1]
print("all:", ratio(parts))
null_top, null_n = np.zeros(20000), np.zeros(20000)
for g in gs:
    if 0 < lab[g].sum() < len(g):
        t = np.array([jumps(g, np.roll(lab[g], s)) for s in range(len(g))])[rng.integers(len(g), size=20000)]
        null_top, null_n = null_top + t[:, 0], null_n + t[:, 1]
b = sum(p[0] for p in parts) / sum(p[1] for p in parts)
null = null_top / np.maximum(null_n, 1)
print(f"labels rotated inside each bout: two-sided p = {(1 + (abs(null) >= abs(b)).sum()) / 20001:.4f}")
print("both labels confirmed by the automatic class:", ratio([jumps(g, lab[g], agree[g]) for g in gs if len(g) > 1]))
for w in V.FOUR:
    print(f"without {w}:", ratio([jumps(g, lab[g]) for g in gs if len(g) > 1 and who[g[0]] != w]))

print("\nB. Before and after a change of label, signed so that a published-size effect is -0.132")
runs = []
for g in gs:
    cut = [0] + [j for j in range(1, len(g)) if lab[g[j]] != lab[g[j - 1]]] + [len(g)]
    runs.append([g[p:q] for p, q in zip(cut, cut[1:])])
for k in range(4):
    parts = []
    for r in runs:
        d = [(1 if lab[q[0]] else -1) * (y[q[k]] - y[p[-1 - k]]) for p, q in zip(r, r[1:]) if len(p) > k and len(q) > k]
        parts.append((sum(d), len(d)))
    print(f"coda {k + 1} after against coda {k + 1} before:", ratio(parts))

for name, first, last in ("over the two codas before the change", -3, -1), ("over the two codas after it", 0, 2):
    parts = []
    for r in runs:
        d = [(1 if lab[q[0]] else -1) * ((y[p[last]] - y[p[first]]) if first < 0 else (y[q[last]] - y[q[first]])) for p, q in zip(r, r[1:]) if len(p) > 2 and len(q) > 2]
        parts.append((sum(d), len(d)))
    print(name, "(runs of three or more on both sides):", ratio(parts))

print("\nC. All a and i codas of one tag, by the time between them")
edge = [0, 10, 60, 600, 3600, 1e9]
near = [{} for _ in edge[1:]]
for g in V.groups(rows, "tag"):
    for p in g[lab[g]]:
        for q in g[~lab[g]]:
            gap = max(start[p] - start[q] - y[q], start[q] - start[p] - y[p])
            s = near[int(np.searchsorted(edge, gap, side="right")) - 1 if gap > 0 else 0].setdefault((rows[p]["bout"], rows[q]["bout"]), [0, 0])
            s[0] += y[p] - y[q]
            s[1] += 1
for lo, hi, s in zip(edge, edge[1:], near):
    v = np.array(list(s.values()))
    print(f"{lo:g} to {hi:g} s: {v[:, 0].sum() / v[:, 1].sum():+.4f} s, {int(v[:, 1].sum())} pairs from {len(v)} bout pairs")

print("\nD. Whole bouts")
one = [g for g in gs if lab[g].all() or not lab[g].any()]
for w in V.FOUR:
    a = [y[g].mean() for g in one if who[g[0]] == w and not lab[g[0]]]
    i = [y[g].mean() for g in one if who[g[0]] == w and lab[g[0]]]
    if a and i:
        print(f"{w}: bouts of a only {np.mean(a):.3f} s ({len(a)}), of i only {np.mean(i):.3f} s ({len(i)}), difference {np.mean(i) - np.mean(a):+.3f}")
print("days with both labels, i minus a:", {rows[g[0]]["tag"]: round(float(y[g][lab[g]].mean() - y[g][~lab[g]].mean()), 3) for g in V.groups(rows, "tag") if 0 < lab[g].sum() < len(g)})
within = sum(((y[g] - y[g].mean()) ** 2).sum() for g in gs)
print(f"share of the spread of all lengths that lies between bouts: {1 - within / ((y - y.mean()) ** 2).sum():.2f}")


def fixed(y, x, unit, block, more=()):
    """Least squares slope on x with a level per unit and extra columns, leaving out one block at a time."""
    X = np.column_stack([x, *more, *[(unit == u) for u in sorted(set(unit))]]).astype(float)
    fit = lambda k: np.linalg.lstsq(X[k], y[k], rcond=None)[0][0]
    b, names = fit(np.ones(len(y), bool)), sorted(set(block))
    left = np.array([fit(block != u) for u in names])
    n = len(names)
    half = stats.t.ppf(.975, n - 1) * math.sqrt((n - 1) / n * ((left - left.mean()) ** 2).sum())
    return f"{b:+.4f} s [{b - half:+.4f}, {b + half:+.4f}]"


print("\nE. Depth as a smooth term, one level per whale, leaving out one bout at a time")
depth = np.array([max(r["depth"], 0) for r in rows])
deep = np.log1p(depth / 10)
name = lambda key: np.array([str(r[key]) for r in rows])
block = name("bout")
for title, k in ("all depths", depth >= 0), ("above 20 m", depth < 20), ("under 10 m", depth < 10), ("10 to 20 m", (depth >= 10) & (depth < 20)):
    a = lab[k], who[k], block[k]
    print(f"{title}, {k.sum()} codas ({lab[k].sum()} i): no depth {fixed(y[k], *a)}; log depth {fixed(y[k], *a, [deep[k]])}; and its square {fixed(y[k], *a, [deep[k], deep[k] ** 2])}")
print("above 20 m, a and i by whale:", {w: (int((~lab[(who == w) & (depth < 20)]).sum()), int(lab[(who == w) & (depth < 20)].sum())) for w in V.FOUR})
print("the intervals below count every bout, also those with one label, so they are slightly narrower than test 1")
for title, key in ("inside bouts of 10 s", "bout"), ("inside bouts of 60 s", "wide"):
    u = name(key)
    print(f"{title}: no depth {fixed(y, lab, u, u)}; log depth {fixed(y, lab, u, u, [deep])}")

print("\nF. Inside a bout, by the silence that ends it")
clock = [r for r in csv.DictReader(open(pathlib.Path(sys.argv[1]) / "S19A/retag.csv", encoding="utf-8-sig")) if r["Focal"] == "1.0"]
calls = {}
for r in clock:
    calls.setdefault(r["Tag"], []).append((float(r["TsTo"]), float(r["Duration"]), r["codaNUM2018"].split(".")[0]))
for gap in 8, 10, 12, 15, 20, 30, 60:
    at, n = {}, 0
    for x in calls.values():
        x.sort()
        n += 1
        for i, (t, _, k) in enumerate(x):
            n += i > 0 and t - x[i - 1][0] - x[i - 1][1] >= gap
            at[k] = n
    u = np.array([at[r["k"]] for r in rows])
    g = [np.flatnonzero(u == v) for v in sorted(set(u))]
    r = V.test1(y, lab.astype(float), g, rng, 20000)
    print(f"{gap} s: {r['b']:+.4f} s [{r['lo']:+.4f}, {r['hi']:+.4f}], p = {r['p']:.4f}, {r['bouts']} bouts")
in_bout = np.concatenate([g for g in gs if 0 < lab[g].sum() < len(g)])
print("10 s, leaving out one tag at a time:", fixed(y[in_bout], lab[in_bout], block[in_bout], name("tag")[in_bout]))

print("\nG. Codas credited to two wearers, matched by the day in the tag name")
twice = set()
for i, a in enumerate(clock):
    for b in clock[:i]:
        if a["Tag"] != b["Tag"] and a["Tag"][2:5] == b["Tag"][2:5] and a["nClicks"] == b["nClicks"] and int(a["nClicks"]) > 2:
            if max(abs(float(a[f"ICI{j}"]) - float(b[f"ICI{j}"])) for j in range(1, 41)) < .002:
                twice |= {a["codaNUM2018"].split(".")[0], b["codaNUM2018"].split(".")[0]}
keep = np.array([r["k"] not in twice for r in rows])
part = [r for r, k in zip(rows, keep) if k]
r = V.test1(y[keep], lab[keep].astype(float), V.groups(part), rng, 20000)
print(f"{(~keep).sum()} of {len(rows)} codas left out (the scored program found {sum(r['twice'] for r in rows)})")
print(f"inside a bout: {r['b']:+.4f} s [{r['lo']:+.4f}, {r['hi']:+.4f}], p = {r['p']:.4f}, {r['bouts']} bouts, {r['codas']} codas | {V.verdict(r)}")
print("published model: %+.4f s, t = %.2f" % V.model(y[keep], lab[keep].astype(float), who[keep])[:2])
print("where the label changes:", ratio([jumps(g, lab[g], keep[g]) for g in gs if len(g) > 1]))

print("\nH. Dip values as in Table 3")
print({v: {w: round(V.dip(y[(who == w) & (lab == (v == "i"))]), 4) for w in V.FOUR} for v in "ai"})
whale_mean = {w: y[who == w].mean() for w in V.FOUR}
total = sum((v - whale_mean[w]) ** 2 for v, w in zip(y, who))
print(f"share of the spread within whales that lies between bouts: {1 - within / total:.2f}")

print("\nI. One length of i again, with neighbours in a bout alike (correlation .72, the independent check's estimate)")
for w in "ATWOOD", "FORK":
    v = y[(who == w) & lab]
    part = V.groups([r for r in rows if r["whale"] == w and r["i"]])
    size, (between, inner), d = [len(g) for g in part], V.spread(v, part), V.dip(v)
    for shape in "normal", "uniform":
        null = []
        for _ in range(3000):
            z = V.one_length(size, between, 0, shape, rng)
            e = rng.standard_normal(len(z)) * math.sqrt(inner)
            for g in part:
                for a, b in zip(g, g[1:]):
                    e[b] = .72 * e[a] + math.sqrt(1 - .72 ** 2) * e[b]
            null.append(V.dip(z + e))
        print(f"{w}, {shape} bouts: p = {V.share(np.array(null), d):.4f}")

print("\nJ. Section B again on fixed sets of changes")
for need in 2, 3, 4:
    d = [[(1 if lab[q[0]] else -1) * (y[q[k]] - y[p[-1 - k]]) for k in range(need)] for r in runs for p, q in zip(r, r[1:]) if min(len(p), len(q)) >= need]
    print(f"{len(d)} changes with {need} or more codas on both sides:", *[f"{v:+.4f}" for v in np.mean(d, 0)])
