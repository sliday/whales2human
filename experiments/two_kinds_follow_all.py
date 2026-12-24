"""The follow-up test with the three wearers its list left out. Added after the score, prompted by a review by @siriusfreak.

The list of whales is built from the data here, and the typed one is checked against it. python experiments/two_kinds_follow_all.py INPUTS
"""
import collections
import pathlib
import sys

import numpy as np
from scipy import io

import two_kinds as K
import two_kinds_follow as F

root = sys.argv[1]
meta = {int(r["codanum"]): r for r in K.table(root, "S58B/codamd.csv")}
wearer = [r for r in K.table(root, "S19A/retag.csv") if r["Focal"] == "1.0"]
listed = [line.split()[1] for line in (pathlib.Path(F.__file__).parent / "two-kinds.sha256").read_text().splitlines()]
file_of = {"sw" + n[9:13]: n[4:13] for n in listed if n.startswith("S06/")}

found, name = collections.defaultdict(collections.Counter), {}
for r in wearer:
    c = meta.get(int(float(r["codaNUM2018"])))
    if c and c["handv"] == "a" and c["whale"]:
        found[c["whale"]][r["Tag"]] += 1
print("wearers with manual a codas, by tag:")
for w in sorted(found):
    where = "known" if w in F.KNOWN else "in the plan" if w in F.NEW else "LEFT OUT"
    print(f"   {w}: {dict(sorted(found[w].items()))} {where}")
missing = sorted(set(sum((list(v) for v in found.values()), [])) - set(file_of))
print("tags with no listed depth file:", missing or "none")
NEW = {w: tuple(file_of[t] for t in sorted(v)) for w, v in found.items() if w not in F.KNOWN}
for w, v in F.NEW.items():
    assert set(NEW[w]) == set(v), w
NEW = {**F.NEW, **{w: NEW[w] for w in ("TWEAK", "SOURSOP", "NALGENE")}}
assert set(NEW) == set(found) - set(F.KNOWN)


def say(name, rr):
    b, t, lo, hi = F.report(name, rr)
    print("     rule says", F.verdict(b, t, lo, hi))
    return F.verdict(b, t, lo, hi)


rr = F.rows(root, NEW)
new = F.loud(root, rr)
x = F.centred(new, "x")
for w in NEW:
    q = [i for i, r in enumerate(new) if r["whale"] == w]
    print(f"{w}: {len(q)} codas, {len({new[i]['cell'] for i in q})} cells, S {(x[q] ** 2).sum():.2f}, {min(new[i]['z'] for i in q):.0f} to {max(new[i]['z'] for i in q):.0f} m")
print("as published:"), say("   ", [r for r in new if r["whale"] in F.NEW])
print("with the three:"), say("   ", new)
names, B, S = F.slopes(new)
print("equal weights", round(float(B.mean()), 4))
for w in names:
    say(f"without {w}", [r for r in new if r["whale"] != w])
say("without the JOCASTA codas above 30 m", [r for r in new if not (r["whale"] == "JOCASTA" and r["z"] < 30)])
say("without 24 April 2014 (sw14_114b)", [r for r in new if r["cell"][0] != "sw14_114b"])
say("the six planned whales without 24 April 2014", [r for r in new if r["whale"] in F.NEW and r["cell"][0] != "sw14_114b"])
say("30 m and deeper", [r for r in new if r["z"] >= 30])

press = {}
for f in sorted({r["cell"][0] for r in new}):
    m = io.loadmat(K.checked(root, f"S06/{f}prh{13 if f == 'sw16_134a' else 10}.mat"), variable_names=["p", "fs"])
    press[f] = m["p"].ravel(), float(m["fs"].ravel()[0])


def at(r, shift):
    p, fs = press[r["cell"][0]]
    return float(p[min(max(int(fs * (r["t"] + shift)), 0), len(p) - 1)])


say("descents only", [r for r in new if at(r, 2.5) > at(r, -2.5)])
day = {"sw15_091a": "TBB and SAM", "sw15_091b": "TBB and SAM", "sw15_100a": "LAIUS and SOPH", "sw15_100b": "LAIUS and SOPH", "sw14_106a": "FRUIT and SOURSOP", "sw14_106b": "FRUIT and SOURSOP"}
group = {r["whale"]: day[r["cell"][0]] for r in new if r["cell"][0] in day}
say("whales with a shared date as one group", [dict(r, whale=group.get(r["whale"], r["whale"])) for r in new])

every, run = collections.defaultdict(list), {}
for r in wearer:
    every[r["Tag"]].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), int(float(r["codaNUM2018"]))))
for tag, v in every.items():
    n, end = 0, -1e9
    for a, e, k in sorted(v):
        n += a - end >= 10
        end, run[k] = e, (tag, n)
lost, low, bouts = [], [], sorted({run[r["k"]] for r in new if r["whale"] in names})
for bt in bouts:
    _, b, s = F.slopes([r for r in new if run[r["k"]] != bt])
    t = F.pooled(b, s)
    low.append(t)
    if F.verdict(b, *t) != "repeats":
        lost.append((bt, "T %+.4f [%+.4f, %+.4f]" % t))
print(f"{len(bouts)} bouts, the verdict changes without any one of {len(lost)}:", lost, f"| lowest T {min(t[0] for t in low):+.4f}, lowest lower end {min(t[1] for t in low):+.4f}")

print("where the contrast in depth comes from:")
for title, keep in (("six whales", [r for r in new if r["whale"] in F.NEW and r["whale"] in names]), ("with the three", [r for r in new if r["whale"] in names])):
    x, y = F.centred(keep, "x"), F.centred(keep, "y")
    inside = x.copy()
    key = [(r["cell"], run[r["k"]]) for r in keep]
    for k in set(key):
        m = np.array([q == k for q in key])
        inside[m] -= x[m].mean()
    cross = [c for c in sorted({r["cell"] for r in keep}) if min(r["z"] for r in keep if r["cell"] == c) < 30 <= max(r["z"] for r in keep if r["cell"] == c)]
    print(f"   {title}: {len(keep)} codas, {sum(r['z'] < 30 for r in keep)} above 30 m, share of the sum of squares of x between bouts {1 - (inside ** 2).sum() / (x ** 2).sum():.2f}")
    for c in cross:
        m = np.array([r["cell"] == c for r in keep])
        print(f"      cell on both sides of 30 m: {c}, {[(r['k'], round(r['z'], 1)) for r in keep if r['cell'] == c and r['z'] < 30]} against {sum(r['cell'] == c and r['z'] >= 30 for r in keep)} deeper, share of the summed x times y {(x[m] @ y[m]) / (x @ y):.2f}, of the codas above 30 m alone {sum(x[i] * y[i] for i in np.flatnonzero(m) if keep[i]["z"] < 30) / (x @ y):.2f}")
    level = y.copy()
    for k in set(key):
        m = np.array([q == k for q in key])
        level[m] -= y[m].mean()
    print("      slopes inside bouts:", ", ".join(f"{w} {(inside[m] @ level[m]) / (inside[m] @ inside[m]):+.3f}" for w in dict.fromkeys(r["whale"] for r in keep) for m in [np.array([r["whale"] == w for r in keep])]))

groups = lambda rr: [np.flatnonzero([r["cell"] == c for r in rr]) for c in dict.fromkeys(r["cell"] for r in rr)]
rng = np.random.default_rng(K.SEED)
for title, keep in (("all", [r for r in new if r["whale"] in names]), ("without JOCASTA 1+1+3 of 24 April 2014", [r for r in new if r["whale"] in names and r["cell"] != ("sw14_114b", "1+1+3")])):
    x, y, gg = F.centred(keep, "x"), F.centred(keep, "y"), groups(keep)
    null = []
    for _ in range(20000):
        v = y.copy()
        for g in gg:
            v[g] = np.roll(y[g], rng.integers(len(g)))
            if rng.random() < .5:
                v[g] = v[g][::-1]
        null.append(x @ v)
    print(f"sounds rotated and flipped inside cells, {title}: two-sided p {(1 + (np.abs(null) >= abs(x @ y) - 1e-12).sum()) / 20001:.5f}")
old = F.loud(root, F.rows(root, F.KNOWN))
F.report("all eleven whales with enough depth range, known and new", old + new)
F.report("the same, 30 m and deeper", [r for r in old + new if r["z"] >= 30])

print("surface echo inside a window of 1 / 234.375 Hz, for whales less than", round(1500 / 234.375 / 2, 1), "m down:")
ends = [c for c in K.load(root)[0] if c["z"] < 5 and c["hand"] == "i"]
print(f"   first test, i codas at the surface end {len(ends)}, of them less than 3.2 m down {sum(c['z'] < 3.2 for c in ends)}")
six = [r for r in new if r["whale"] in F.NEW]
print("   follow-up, six whales, codas above 5 m", sum(r["z"] < 5 for r in six))
F.report("   without them", [r for r in six if r["z"] >= 5])

print("inside bouts with other limits for the pause that ends a bout (added after publication, from a note by @DenisSergeevitch):")
keep = [r for r in new if r["whale"] in names]
x, y = F.centred(keep, "x"), F.centred(keep, "y")
for pause in (10, 20, 30, 60, 120, 300):
    bout = {}
    for tag, v in every.items():
        n, end = 0, -1e9
        for a, e, k in sorted(v):
            n += a - end >= pause
            end, bout[k] = max(e, end), (tag, n)
    dx, dy = x.copy(), y.copy()
    for k in {(r["cell"], bout[r["k"]]) for r in keep}:
        m = np.array([(r["cell"], bout[r["k"]]) == k for r in keep])
        dx[m] -= x[m].mean()
        dy[m] -= y[m].mean()
    planned = np.array([r["whale"] in F.NEW for r in keep])
    b = np.array([(dx[m] @ dy[m]) / (dx[m] @ dx[m]) for w in names for m in [np.array([r["whale"] == w for r in keep])]])
    left = np.array([sum(dx[i] ** 2 for i, r in enumerate(keep) if r["whale"] == w) for w in names])
    six = np.array([w in F.NEW for w in names])
    print(f"   {pause} s: {1 - left[six].sum() / (x[planned] ** 2).sum():.2f} of the contrast in depth in the six whales lies between bouts; inside bouts T %+.3f [%+.3f, %+.3f], with the three %+.3f [%+.3f, %+.3f];" % (*F.pooled(b[six], left[six]), *F.pooled(b, left)), ", ".join(f"{w} {v:+.3f} (S {q:.2f})" for w, v, q in zip(names, b, left)))
    enough = six & (left >= F.MIN_SXX)
    print(f"      of the six, enough depth range inside bouts by the planned limit (S {F.MIN_SXX}): {enough.sum()}" + (", with those only T %+.3f [%+.3f, %+.3f]" % F.pooled(b[enough], left[enough]) if enough.sum() > 2 else ""))
