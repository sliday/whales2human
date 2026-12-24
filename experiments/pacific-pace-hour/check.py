"""Reviewer's recount of T-2636, written from the text of plan.md. Standard library only, no code of the study.

    python3 -I check.py          about half a minute; prints check.txt

The units, the difference and the interval follow rules 7 to 9 of the plan. The later parts are attacks chosen by the
reviewer after the result was known, and have no vote."""
import csv
import datetime as dt
import math
import random
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CUT = .8
pct = lambda x: f"{100 * (math.exp(x) - 1):+.1f}%"
mean = lambda v: sum(v) / len(v)

pieces = []
for r in csv.DictReader(open(HERE / "pieces.csv")):
    if r["pace"]:
        d = dt.date.fromisoformat(r["day"])
        h = float(r["solar_hour"])
        assert 6 <= h < 15 or 18 <= h <= 24                          # one piece starts at 24.000 after rounding
        pieces.append(dict(dep=r["deployment"], place=r["deployment"].split("_")[1], day=d, h=h, light=h < 15, y=math.log(float(r["pace"])),
                           week=(r["deployment"].split("_")[1], *d.isocalendar()[:2])))


def unit_rows(rows):
    """one place (deployment), one solar day, one half: mean log pace"""
    g = defaultdict(list)
    for p in rows:
        g[p["dep"], p["day"], p["light"], p["week"], p["place"]].append(p["y"])
    return [dict(dep=k[0], day=k[1], light=k[2], week=k[3], place=k[4], y=mean(v)) for k, v in sorted(g.items())]


def joined(units, times=None):
    """(difference, by deployment), weights n1 n0 / (n1 + n0); times: how often each unit is drawn"""
    s = defaultdict(lambda: [0, 0., 0, 0.])
    for i, u in enumerate(units):
        c = 1 if times is None else times[i]
        if c:
            a = s[u["dep"]]
            k = 0 if u["light"] else 2
            a[k] += c
            a[k + 1] += c * u["y"]
    each = {d: (a[0] * a[2] / (a[0] + a[2]), a[1] / a[0] - a[3] / a[2]) for d, a in s.items() if a[0] and a[2]}
    w = sum(v[0] for v in each.values())
    return (sum(a * b for a, b in each.values()) / w if w else math.nan), each


def drawn(units, key, draws, seed=11):
    """95% interval with whole groups drawn again. A group drawn twice stays inside its own deployment."""
    rng = random.Random(seed)
    names = sorted({str(u[key]) for u in units})
    where = {n: i for i, n in enumerate(names)}
    g = [where[str(u[key])] for u in units]
    out = []
    for _ in range(draws):
        c = [0] * len(names)
        for _ in names:
            c[int(rng.random() * len(names))] += 1
        out.append(joined(units, [c[i] for i in g])[0])
    out = sorted(x for x in out if x == x)
    return out[round(.025 * len(out))], out[round(.975 * len(out)) - 1]


print("1. COUNTS")
marks = [r for r in csv.DictReader(open(HERE / "days.csv"))]
cells = [[v for k, v in r.items() if k.startswith("h")] for r in marks]
heard = [c for c in cells if any(v != "-" for v in c)]
print(f"site-days {len(cells)}, with sound {len(heard)}; windows {sum(v != '-' for c in cells for v in c)}, with a row {sum(v == '1' for c in cells for v in c)}")
print(f"days with sound that have a row in some window: {sum('1' in c for c in heard)} = 1 in {len(heard) / sum('1' in c for c in heard):.1f}")
print(f"deployments {len({r['deployment'] for r in marks})}; paces {len(pieces)}, below {CUT} s {sum(math.exp(p['y']) < CUT for p in pieces)}")
low = [p for p in pieces if math.exp(p["y"]) < CUT]
U, A = unit_rows(low), unit_rows(pieces)
print(f"units {len(U)}: by day {sum(u['light'] for u in U)}, evening {sum(not u['light'] for u in U)}; weeks of a place {len({u['week'] for u in U})}; units with all paces {len(A)}")

print("\n2. THE PLANNED COMPARISON")
d, each = joined(U)
lo, hi = drawn(U, "week", 4000)
print(f"interval by day against evening {pct(d)} ({pct(lo)} to {pct(hi)}); deployments that count {len(each)}, shorter by day in {sum(v[1] < 0 for v in each.values())}")
print("verdict by rule 9:", "4% or more faster by day is excluded" if lo > math.log(.96) else "4% not excluded", "| faster by day" if hi < 0 else "| not faster by day")
da = joined(A)[0]
print(f"all paces, no vote: {pct(da)} ({' to '.join(map(pct, drawn(A, 'week', 2000)))})")
for p in ("wake", "saipan", "phr", "kauai"):
    k = [u for u in U if u["place"] == p]
    print(f"  {p:7s} {pct(joined(k)[0])}  by day {sum(u['light'] for u in k)}, evening {sum(not u['light'] for u in k)} | without it {pct(joined([u for u in U if u['place'] != p])[0])}")

print("\n3. DO THE DEPLOYMENTS DIFFER MORE THAN WEEKS SAY?")
print(f"whole deployments drawn: {pct(d)} ({' to '.join(map(pct, drawn(U, 'dep', 4000)))})")
var = mean([(u["y"] - mean([v["y"] for v in U if v["dep"] == u["dep"]])) ** 2 for u in U])
q = sum(w * (e - d) ** 2 for w, e in each.values()) / var
print(f"spread between deployments: Q {q:.1f} on {len(each) - 1} degrees of freedom")
top = max(each, key=lambda k: each[k][0])
wt = sum(v[0] for v in each.values())
print(f"heaviest deployment {top}: {each[top][0] / wt:.0%} of the weight; without any one deployment {pct(min(joined([u for u in U if u['dep'] != k])[0] for k in each))} to {pct(max(joined([u for u in U if u['dep'] != k])[0] for k in each))}")

print("\n4. WHAT THE CUT AT 0.8 s DOES")
print("If every whale left less time between clicks by day, slow ones would cross the cut and join the day.")
eve = [p["y"] for p in pieces if not p["light"]]
c = math.log(CUT)
for s in (.02, .04, .05, .06, .08, .09):
    m = math.log(1 - s)
    a, b = [y + m for y in eve if y + m < c], [y for y in eve if y < c]
    sa, sb = mean([y + m >= c for y in eve]), mean([y >= c for y in eve])
    print(f"  true change of all -{100 * s:.0f}%: seen below the cut {pct(mean(a) - mean(b))}; slow share {100 * sb:.0f}% evening, {100 * sa:.0f}% by day")
slow = [dict(u, y=float(u["y"] >= c)) for u in A]
print(f"slow share of units here: by day {mean([u['y'] for u in slow if u['light']]):.0%}, evening {mean([u['y'] for u in slow if not u['light']]):.0%}")

print("\n5. IS 'NEVER OFF BY MORE THAN 8%' IN COMPANY A TEST? (plant.txt: error against the nearest planted interval)")
rng = random.Random(4)
draw = lambda: rng.gauss(math.log(.57), .12)
for k in (0, 1, 2, 4):
    off = mean([min(abs(x - draw()) for _ in range(k + 1)) > .08 for x in (draw() for _ in range(40000))])
    print(f"  {k} others: a pace drawn blindly is off by more than 8% in {off:.0%}")

print("\n6. THE SECOND MEASURE AND PIECES WITH FEW SOUNDS (see check_noise.py: random sounds pass its limit when they are few)")
sounds = {(r["deployment"], r["utc"]): int(r["sounds"]) for r in csv.DictReader(open(HERE / "pieces.csv"))}
two = []
for r in csv.DictReader(open(HERE / "second.csv")):
    if r["repeat"] != "nan" and float(r["height"]) >= 6 and float(r["repeat"]) < CUT:
        d_, h = dt.date.fromisoformat(r["day"]), float(r["solar_hour"])
        two.append(dict(dep=r["deployment"], place=r["deployment"].split("_")[1], day=d_, light=h < 15, y=math.log(float(r["repeat"])),
                        week=(r["deployment"].split("_")[1], *d_.isocalendar()[:2]), n=sounds[r["deployment"], r["utc"]], own=bool(r["pace"])))
for name, k in (("all", two), ("no pace in the first program", [p for p in two if not p["own"]]),
                ("no pace, fewer than 30 sounds", [p for p in two if not p["own"] and p["n"] < 30]),
                ("no pace, 30 sounds or more", [p for p in two if not p["own"] and p["n"] >= 30]),
                ("all but no pace with fewer than 30 sounds", [p for p in two if p["own"] or p["n"] >= 30])):
    u = unit_rows(k)
    print(f"  {name:42s} {len(k):4d} pieces, {len(u)} units, {pct(joined(u)[0])} ({' to '.join(map(pct, drawn(u, 'week', 1000)))})")

print("\n7. THE SAME SOUND TWICE")
seen, twice = set(), 0
for r in csv.DictReader(open(HERE / "pieces.csv")):
    k = r["file"], r["second"]
    twice += k in seen
    seen.add(k)
print(f"rows of pieces.csv {sum(1 for _ in open(HERE / 'pieces.csv')) - 1}, different places in the sound {len(seen)}, listed twice {twice}")

print("\n8. IS THE EVENING MORE CROWDED OR NOISIER? (all pieces read after a row)")
for name, k in (("by day", lambda h: h < 15), ("evening", lambda h: h >= 18)):
    v = [r for r in csv.DictReader(open(HERE / "pieces.csv")) if k(float(r["solar_hour"]))]
    n, z = sorted(int(r["sounds"]) for r in v), sorted(float(r["noise"]) for r in v)
    print(f"  {name}: {len(v)} pieces, a pace in {mean([r['pace'] != '' for r in v]):.0%}, middle number of sounds {n[len(n) // 2]}, middle noise {z[len(z) // 2]:.1f} dB")
for name, cols in (("by day", ("h6_9", "h9_12", "h12_15")), ("evening", ("h18_20", "h20_22", "h22_24"))):
    v = [r[c] for r in marks for c in cols if r[c] != "-"]
    print(f"  {name}: a steady row in {mean([x == '1' for x in v]):.1%} of windows")
