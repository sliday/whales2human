"""Checks of two-kinds-follow-plan.md, and later ones marked "added". python experiments/two_kinds_follow_checks.py INPUTS"""
import collections
import sys

import numpy as np

import two_kinds as K
import two_kinds_follow as F

root = sys.argv[1]
ALL = {**F.KNOWN, **{w: v for w, v in F.NEW.items()}}


def sounds(rr):
    x, owner, order, _ = K.spectra(root, rr)
    n = np.bincount(owner, minlength=len(rr))
    mean = lambda v: np.bincount(owner, v, minlength=len(rr)) / np.maximum(n, 1)
    p = np.exp(x)
    y, c = mean(np.log(F.HZ[x.argmax(1)])), mean(np.log((p * F.HZ).sum(1) / p.sum(1)))
    return [dict(r, y=a, cen=b) for r, a, b, m in zip(rr, y, c, n) if m]


auto = {int(r["codanum"]): r["autovbycoda"] for r in K.table(root, "S58B/codasp.csv")}
new = sounds(F.rows(root, F.NEW))
names, B, S = F.slopes(new)
F.report("planned", new)
F.report("centroid", [dict(r, y=r["cen"]) for r in new])
F.report("30 m and deeper", [r for r in new if r["z"] >= 30])
F.report("only 1+1+3", [r for r in new if r["cell"][1] == "1+1+3"])
F.report("only 5R1", [r for r in new if r["cell"][1] == "5R1"])
print("equal weights:", round(float(B.mean()), 4), "| sd of whales", round(float(B.std(ddof=1)), 4))
for w in names:
    keep = [r for r in new if r["whale"] != w]
    print("  without", w, "T %+.4f [%+.4f, %+.4f]" % F.pooled(*F.slopes(keep)[1:]))
print("added: automatic label a too"), F.report("  ", [r for r in new if auto.get(r["k"]) == "a"])

fork = sounds(F.rows(root, F.AGAIN))
F.report("FORK on two other days", fork) if len(F.slopes(fork)[0]) > 1 else print("FORK on two other days:", [round(float(v[0]), 3) for v in F.slopes(fork)[1:]], len(fork), "codas")
ii = sounds(F.rows(root, ALL, "i"))
F.report("i codas, all whales with S of 0.5 or more", ii)
old = sounds(F.rows(root, F.KNOWN))
F.report("a codas, known whales", old)
shallow = lambda rr: [r for r in rr if r["z"] < 30]
F.report("added: a codas above 30 m, all whales", shallow(old + new))
F.report("added: i codas above 30 m, all whales", shallow(ii))

# added: time inside the cell as a rival of depth, and the order of codas kept
level = {}
with open(K.checked(root, "S182C/clickspec.csv"), encoding="utf-8-sig") as f:
    cols = [i for i, h in enumerate(f.readline().strip().split(",")) if i > 1 and 1000 <= float(h) < 10000]
    for line in f:
        v = line.rstrip("\n").split(",")
        level.setdefault(int(float(v[0])), []).append(np.mean([np.log(float(v[i])) for i in cols]))
new = [dict(r, level=float(np.mean(level[r["k"]]))) for r in new]
x, y = F.centred(new, "x"), F.centred(new, "y")
who, cells = np.array([r["whale"] for r in new]), [r["cell"] for r in new]
for key in ("t", "level"):
    c, got = F.centred(new, key), []
    for w in names:
        m = who == w
        left = x[m] - c[m] * (c[m] @ x[m]) / (c[m] @ c[m])
        got.append((w, left @ y[m] / (left @ left), left @ left))
    got = [g for g in got if g[2] >= F.MIN_SXX]
    print(f"added: {'time' if key == 't' else 'loudness'} held fixed as a straight line inside cells:", ", ".join(f"{w} {b:+.3f} (S {q:.1f})" for w, b, q in got),
          "T %+.4f [%+.4f, %+.4f]" % F.pooled(np.array([g[1] for g in got]), np.array([g[2] for g in got])))
rng, null = np.random.default_rng(K.SEED), []
groups = [np.flatnonzero([d == c for d in cells]) for c in dict.fromkeys(cells)]
for _ in range(20000):
    v = y.copy()
    for g in groups:
        v[g] = np.roll(y[g], rng.integers(len(g)))
        if rng.random() < .5:
            v[g] = v[g][::-1]
    null.append(sum(x[who == w] @ v[who == w] for w in names) / S.sum())
obs = sum(x[who == w] @ y[who == w] for w in names) / S.sum()
print(f"added: sounds rotated and flipped inside cells, order kept, slope over all whales {obs:+.4f}, two-sided p {(1 + (np.abs(null) >= abs(obs) - 1e-12).sum()) / 20001:.5f}")

print("added: loudest frequency in kHz of a and i codas by depth, all whales, median of codas (codas, whales)")
edges = [0, 5, 10, 20, 30, 50, 100, 200, 1000]
for lab, rr in (("a", old + new), ("i", ii)):
    for typ in (None, "1+1+3"):
        out = []
        for lo, hi in zip(edges, edges[1:]):
            q = [r for r in rr if lo <= max(r["z"], 0) < hi and typ in (None, r["cell"][1])]
            out.append(f"{lo}-{hi} m {np.exp(np.median([r['y'] for r in q])) / 1000:.2f} ({len(q)}, {len({r['whale'] for r in q})})" if q else f"{lo}-{hi} m none")
        print("  ", lab, typ or "all types", "; ".join(out))

print("added: at 5 to 20 m, a against i on an axis from the other whales. Clicks by score, 0 = mean i, 1 = mean a of the same tag")
tags = {"ATWOOD": "sw061b", "FORK": "sw085a", "FORK 2": "sw078a", "PINCHY": "sw090a"}
data = {}
for w, tag in tags.items():
    cs, xx, owner, _, _ = K.load(root, (tag,))
    z = np.array([cs[o]["z"] for o in owner])
    m = (z >= 5) & (z < 20)
    data[w] = xx[m], np.array([cs[o]["hand"] or "?" for o in owner])[m], owner[m], np.array([cs[o]["bout"] for o in owner])[m]
total = np.zeros(6, int)
for w, (xx, h, o, bt) in data.items():
    a = np.mean([v[0][v[1] == "a"].mean(0) - v[0][v[1] == "i"].mean(0) for q, v in data.items() if q[:4] != w[:4] and min((v[1] == "a").sum(), (v[1] == "i").sum()) > 0], 0)
    s = xx @ a
    u = (s - s[h == "i"].mean()) / (s[h == "a"].mean() - s[h == "i"].mean())
    c = np.histogram(u, [-9, -.1, .3, .7, 1.1, 1.5, 9])[0]
    sd = [u[h == v].std() for v in "ia"]
    print(f"   {w}: {len(set(o[h == 'i']))} i and {len(set(o[h == 'a']))} a codas; below -.1, to .3, to .7, to 1.1, to 1.5, above: {c}; middle {K.middle(u).mean():.3f}; sd i {sd[0]:.2f}, a {sd[1]:.2f}")

print("added after the independent check")
files = {w: v for w, v in F.NEW.items()}
date = {"sw15_091a": "1 April 2015", "sw15_091b": "1 April 2015", "sw15_100a": "10 April 2015", "sw15_100b": "10 April 2015"}
few = [r for r in new if not (r["whale"] == "JOCASTA" and r["z"] < 30)]
print("  a codas above 30 m:", dict(collections.Counter(r["whale"] for r in new if r["z"] < 30)), "of", len(new) - sum(r["whale"] == "LADYO" for r in new))
B1, T1, lo1, hi1 = F.report("  without the JOCASTA codas above 30 m", few)
print("   rule says", F.verdict(B1, T1, lo1, hi1), "|", [(r["k"], round(r["z"]), round(r["t"])) for r in new if r["whale"] == "JOCASTA" and r["z"] < 30])
meta = {int(float(r["codaNUM2018"])): float(r["Duration"]) for r in K.table(root, "S19A/retag.csv") if r["Focal"] == "1.0"}
every, run = collections.defaultdict(list), {}
for r in K.table(root, "S19A/retag.csv"):
    if r["Focal"] == "1.0":
        every[r["Tag"]].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), int(float(r["codaNUM2018"]))))
for tag, v in every.items():
    n, end = 0, -1e9
    for a, e, k in sorted(v):
        n += a - end >= 10
        end, run[k] = e, (tag, n)
qual = [r for r in new if r["whale"] in names]
bouts = sorted({run[r["k"]] for r in qual})
lost = []
for bt in bouts:
    keep = [r for r in new if run[r["k"]] != bt]
    _, b2, s2 = F.slopes(keep)
    T2 = F.pooled(b2, s2)
    if F.verdict(b2, *T2) != "repeats":
        lost.append((bt, [r["k"] for r in new if run[r["k"]] == bt], "T %+.4f [%+.4f, %+.4f]" % T2))
print(f"  {len(bouts)} bouts; the verdict changes without any one of {len(lost)}:", lost)
pairs = {"TBB": "TBB and SAM", "SAM": "TBB and SAM", "LAIUS": "LAIUS and SOPH", "SOPH": "LAIUS and SOPH"}
F.report("  whales with a shared date as one group", [dict(r, whale=pairs.get(r["whale"], r["whale"])) for r in new])

from scipy import io
press = {}
for w, v in F.NEW.items():
    for f in v:
        m = io.loadmat(K.checked(root, f"S06/{f}prh{13 if f == 'sw16_134a' else 10}.mat"), variable_names=["p", "fs"])
        press[f] = m["p"].ravel(), float(m["fs"].ravel()[0])


def at(r, shift=0.):
    p, fs = press[r["cell"][0]]
    return float(p[min(max(int(fs * (r["t"] + shift)), 0), len(p) - 1)])


out = []
for f in F.NEW["JOCASTA"]:
    for s in range(-60, 61, 10):
        moved = [dict(r, x=np.log(1 + max(at(r, s), 0) / 10)) if r["cell"][0] == f else r for r in new]
        _, b2, s2 = F.slopes(moved)
        out.append(F.pooled(b2, s2)[:2])
print("  clock of one JOCASTA tag moved by up to 60 s: T %+.4f to %+.4f, lowest lower end %+.4f" % (min(o[0] for o in out), max(o[0] for o in out), min(o[1] for o in out)))
new = [dict(r, speed=(at(r, 2.5) - at(r, -2.5)) / 5) for r in new]
x, y, c = (F.centred(new, k) for k in ("x", "y", "speed"))
got = []
for w in names:
    m = who == w
    left = x[m] - c[m] * (c[m] @ x[m]) / (c[m] @ c[m])
    got.append((left @ y[m] / (left @ left), left @ left))
got = np.array([g for g in got if g[1] >= F.MIN_SXX])
print(f"  vertical speed held fixed ({len(got)} whales): T %+.4f [%+.4f, %+.4f]" % F.pooled(got[:, 0], got[:, 1]))
for w in names:
    v = [r for r in new if r["whale"] == w]
    print(f"  {w}: {len(v)} codas, {min(r['z'] for r in v):.1f} to {max(r['z'] for r in v):.1f} m, {sum(r['speed'] > 0 for r in v)} in descents, {sum(r['speed'] < 0 for r in v)} in ascents")
F.report("  descending", [r for r in new if r["speed"] > 0])
F.report("  ascending", [r for r in new if r["speed"] < 0])
F.report("  all whales, known and new", old + new)
F.report("  all whales, 30 m and deeper", [r for r in old + new if r["z"] >= 30])
