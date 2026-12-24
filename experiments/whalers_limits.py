"""How far the fall rests on one opening and on leaving out all 70 voyages. Added after publication, from a review by @siriusfreak. python experiments/whalers_limits.py INPUTS"""
import collections
import csv
import datetime
import re
import sys

import numpy as np

import whalers as W

root = sys.argv[1]
sys.argv = [sys.argv[0], root, "none"]
import whalers_checks as C  # only its functions, no part is run

DRAWS = 2000
days, _, meets, hits = W.load(root)
days = W.lags(days)
clean = [d for d in days if not d["only"]]
table = W.arms(clean)


def opened(d):
    return (datetime.date(1599, 12, 31) + datetime.timedelta(int(d["first"]))).year


def show(name, p, y="struck"):
    X, y = W.matrix(p), np.array([d[y] for d in p])
    b = W.fit(X, y)
    out, skipped = W.boot(X, y, np.array([d["v"] for d in p]), DRAWS, np.random.default_rng(20261225), b)
    print(f"   {name}: b {b[1]:+.3f} [%+.3f, %+.3f]" % W.interval(out), f"early {int(X[:, 1].sum())} days, late {int((X[:, 1] == 0).sum())}" + (f", {skipped} draws without an early day" if skipped else ""))


def struck(name, p):
    """Whales struck a day with voyages drawn."""
    g = collections.defaultdict(lambda: [0, 0])
    for d in p:
        g[d["v"]][0] += d["struck"]
        g[d["v"]][1] += 1
    g = np.array(list(g.values()))
    k = np.random.default_rng(20261225).integers(len(g), size=(DRAWS, len(g)))
    print(f"   {name}: {len(p)} days, {len(g)} voyages, {g[:, 0].sum() / g[:, 1].sum():.2f} struck a day [%.2f, %.2f]" % W.interval(g[k, 0].sum(1) / g[k, 1].sum(1)))


print("1 one opening")
early = [d for d in table if d["early"]]
top = collections.Counter(d["v"] for d in early).most_common(4)
print("   four largest early voyages:", ", ".join(f"{v} {n} days, grounds first sighted in {sorted({opened(d) for d in early if d['v'] == v})}" for v, n in top))
show("planned table", table)
show("without those four voyages", [d for d in table if d["v"] not in dict(top)])
show("without those four and voyage 1488", [d for d in table if d["v"] not in {**dict(top), "1488": 0}])
show("without grounds first sighted in 1822", [d for d in table if opened(d) != 1822])
print("   early days by year of the first sighting:", dict(sorted(collections.Counter(opened(d) for d in early).items())))
for name, f in (("first sighted before 1822", lambda k: k < 1822), ("in 1822 and 1823", lambda k: k in (1822, 1823)), ("after 1823", lambda k: k > 1823)):
    struck(f"early days, grounds {name}", [d for d in early if f(opened(d))])
late = [d for d in table if not d["early"]]
new = [d for d in early if opened(d) > 1823]
struck("late days of the same calendar years as the early days after 1823", [d for d in late if d["year"] in {e["year"] for e in new}])
struck("late days, grounds first sighted after 1823", [d for d in late if opened(d) > 1823])
show("grounds first sighted after 1823 only", [d for d in table if opened(d) > 1823])

known = [d for d in late if d["year"] in {e["year"] for e in new}]
print("   of those late days, on grounds first sighted after 1823:", sum(opened(d) > 1823 for d in known))
struck("the same without them", [d for d in known if opened(d) <= 1823])
print("   correlation of calendar year and lag inside the late arm: %.2f" % np.corrcoef([d["year"] for d in late], [d["lag"] for d in late])[0, 1])

print("2 the paper's curve and models without the grounds first sighted in 1822")
speed = C.rate(C.yearly(days)[0])
for name, use in (("all voyages", days), ("without the 70", clean)):
    for part, q in (("all grounds", use), ("without 1822", [d for d in use if opened(d) != 1822])):
        n, s = C.yearly(q)
        f = C.curves(n, s)
        g = C.curves(n, s, speed)
        print(f"   {name}, {part}: days in years 0 to 3 {n[:4].astype(int).tolist()}, struck a day {[round(float(a / b), 2) if b else None for a, b in zip(s[:4], n[:4])]}")
        k = np.flatnonzero(n > 0)
        y, w = s[k] / n[k], np.sqrt(n[k])
        cost = (w * (y - np.average(y, weights=w)) ** 2).sum()
        flat = len(k) * (np.log(2 * np.pi) + 1 + np.log(cost / len(k))) - np.log(w).sum() + 2
        fall, _, scale = f["exponential"][0]
        print("      exponential " + (f"fall {100 * fall:.0f}%, scale {scale:.1f} years" if scale < 1000 else "without a limit to its scale, so no curve is found") + f"; AIC flat line {flat:.1f}, " + ", ".join(f"{k} {v[1]:.1f}" for k, v in f.items()), "| meeting rate of the full data: " + ", ".join(f"{k[:2]} {g[k][1]:.1f}" for k in g if k[0] == "H"))

print("3 only part of the 70 left out")
for k in (30, 50, 100):
    show(f"those with {k} or more encounters, {sum(meets[v] >= k and hits[v] == 0 for v in meets)} voyages", W.arms([d for d in days if not (d["only"] and meets[d["v"]] >= k)]))
with open(W.checked(root, "W21/voyages_20260619.txt"), encoding="utf-8-sig", newline="") as f:
    landed = {r["voyageID"].strip().removeprefix("AV").lstrip("0"): r for r in csv.DictReader(f, delimiter="\t")}
oil = lambda v: float(re.sub(r"[^\d.]", "", landed[v.lstrip("0")]["sperm"] or "") or 0) if v.lstrip("0") in landed else None
gone = sorted({d["v"] for d in days if d["only"]})
print(f"   of the 70, {len(gone)} have sperm whale days; no sperm oil landed: {[v for v in gone if not oil(v)]}")
show("those that landed sperm oil", W.arms([d for d in days if not (d["only"] and oil(d["v"]))]))
port = {v: landed[v.lstrip("0")]["port"] for v in gone if v.lstrip("0") in landed}
four = ("Sag Harbor", "Mystic", "Cold Spring", "New London")
some = {v for v in gone if port.get(v, "").strip().startswith(four)}
for name, out in (("those from Sag Harbor, Mystic, Cold Spring Harbor and New London", some), ("those from other ports", set(gone) - some)):
    p = W.arms(days)
    e = [d["early"] for d in p if d["v"] in out]
    show(f"{name}, {len(out)} voyages with {int(sum(e))} early and {int(len(e) - sum(e))} late days", W.arms([d for d in days if d["v"] not in out]))
print("   days of the 70 from Sag Harbor in both arms:", sum(d["only"] and port.get(d["v"], "").startswith("Sag Harbor") for d in W.arms(days)), "of", sum(d["only"] for d in W.arms(days)))
print("   late days of the 70 by port:", collections.Counter(" ".join(port.get(d["v"], "?").split()) for d in W.arms(days) if d["only"] and not d["early"]).most_common(6))
rng = np.random.default_rng(20261226)
half = []
for _ in range(500):
    out = set(rng.choice(gone, len(gone) // 2, replace=False))
    p = W.arms([d for d in days if d["v"] not in out])
    half.append(W.fit(W.matrix(p), np.array([d["struck"] for d in p]))[1])
print("   a random half of them, 500 draws: b median %.3f, 95%% %.3f to %.3f" % tuple(np.quantile(half, [.5, .025, .975])))

print("4 plan rule 1 read as strikes over all rows of a sperm whale day")
rows = collections.defaultdict(float)
for r in W.rows(root):
    rows[r["VIDYearSSeq"].split(":")[0], float(r["Jul"])] += W.num(r["NStruck"])
every = [dict(d, all=rows[d["v"], d["t"]]) for d in table]
print("   days that differ:", [(d["v"], d["year"], d["struck"], d["all"]) for d in every if d["all"] != d["struck"]])
show("with all rows", every, "all")
