"""Checks chosen after the score. None of them can change the verdict.

  python3 -I after.py swss.csv GPS.csv ARGOS.csv
"""
import importlib.util, math, os, random, sys

spec = importlib.util.spec_from_file_location("lost", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lost.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

data = L.load(*sys.argv[1:4])
main, lasting = L.tables(data), L.tables(data, *L.STRICT)
DRAWS = 1999

print("1. Each season against its own chance. Clock moved by at least 12 days: losses, meetings, watched days, all shifts summed")
for y in sorted(data):
    if any(k[0] == y and r[0][0] for k, r in main.items()):
        true = L.total(r[0] for k, r in main.items() if k[0] == y)
        rest = L.total(r[d] for k, r in main.items() if k[0] == y for d in r if d)
        print(f"   {y}  true clock {true}  moved {rest}  per 100 watched days {100*true[1]/true[2]:.1f} against {100*rest[1]/rest[2]:.1f}")


def by_season(t, keep=lambda k: True, seed=7):
    """Expected meetings: rate by accident of each season times the watched days of that season."""
    rng = random.Random(seed)
    by = {}
    for k, r in t.items():
        if keep(k):
            by.setdefault(k[0], {})[k] = r
    met = expect = 0
    sims = [0.0] * DRAWS
    for y, g in by.items():
        _, m, w = L.total(r[0] for r in g.values())
        ds = [L.draw(g, rng) for _ in range(DRAWS)]
        mean = sum(d[1] for d in ds) / max(1, sum(d[2] for d in ds))
        met += m
        expect += mean * w
        for i, d in enumerate(ds):
            sims[i] += (d[1] / d[2] if d[2] else mean) * w
    sims.sort()
    p = (1 + sum(s >= met for s in sims)) / (1 + DRAWS)
    return met, expect, sims, p


def show(name, t, keep=lambda k: True):
    m, e, s, p = by_season(t, keep)
    print(f"   {name:46s} meetings {m:3d}  by accident {e:4.1f} ({s[DRAWS//40]:.1f} to {s[-1-DRAWS//40]:.1f})  p more {p:.3f}")


print("\n2. The score with chance taken season by season")
show("all losses", main)
show("lasting losses", lasting)
whales = sorted({w for k, r in main.items() if r[0][1] for w in k[1:]})
least = sorted((-(sum(r[0][1] for k, r in main.items() if w in k)), w) for w in whales)[:3]
for n, w in least:
    show(f"without {w} (in {-n} meetings), all", main, lambda k: w not in k)
    show(f"without {w}, lasting", lasting, lambda k: w not in k)

print("\n3. Could the test have seen a doubling? Share of draws that pass the 97.5% line when their meetings are doubled")
rng = random.Random(3)
rates = sorted((lambda d: d[1] / d[2] if d[2] else 0)(L.draw(main, rng)) for _ in range(DRAWS))
line = rates[-1 - DRAWS // 40]
_, _, sims, _ = by_season(main)
line2 = sims[-1 - DRAWS // 40]
for f in (2, 3):
    print(f"   times {f}: as planned {sum(f*r > line for r in rates)/DRAWS:.0%}, season by season {sum(f*s > line2 for s in sims)/DRAWS:.0%}")

print("\n4. Same distance, 2003 only: chance to be within 16 km on the next joint day, by distance on the last one")
tb = {k: [x[0] for x in v] for k, v in data[2003].items()}
bins = ((40, 80), (80, 160), (160, 9999))
count = {(b, c): [0, 0] for b in bins for c in ("true", "moved")}
for y, a, b in L.pairs({2003: data[2003]}):
    for d in range(1 - L.STEPS, L.STEPS):
        obs = L.joint(data[2003][a], data[2003][b], tb[b], d * L.STEP)
        for (t0, d0), (t1, d1) in zip(obs, obs[1:]):
            if t1 - t0 <= L.GAP:
                for q in bins:
                    if q[0] < d0 <= q[1]:
                        c = count[q, "true" if d == 0 else "moved"]
                        c[0] += d1 <= L.NEAR
                        c[1] += 1
for q in bins:
    a, b = count[q, "true"], count[q, "moved"]
    print(f"   {q[0]:3d} to {q[1]:4d} km   true clock {a[0]:3d} of {a[1]:4d} = {a[0]/a[1]:.1%}   moved {b[0]:3d} of {b[1]:5d} = {b[0]/b[1]:.1%}")

print("\n5. Travelled together before the first loss (3 joint days within 16 km or more), or only seen near once or twice")
for name, test in (("travelled together", lambda n: n >= 3), ("near once or twice", lambda n: n < 3)):
    for clock, ds in (("true clock", [0]), ("moved", [d for d in range(1 - L.STEPS, L.STEPS) if d])):
        L_, M, W = 0, 0, 0
        for y, a, b in L.pairs(data):
            t_b = [x[0] for x in data[y][b]]
            for d in ds:
                r = main[y, a, b][d]
                if not r[0]:
                    continue
                obs = L.joint(data[y][a], data[y][b], t_b, d * L.STEP)
                near = far = 0
                for _, km in obs:
                    if km <= L.NEAR:
                        near, far = near + 1, 0
                    elif near:
                        far = far + 1 if km > L.FAR else 0
                        if far == 2:
                            break
                if test(near):
                    L_ += r[0]; M += r[1]; W += r[2]
        print(f"   {name:20s} {clock:10s} losses {L_:4d}  meetings {M:3d}  watched {W:4d}  per 100 days {100*M/max(1,W):.1f}")

print("\n6. The pair of 2003 that met most often: day after the first joint position, km apart")
key = max((k for k in main), key=lambda k: main[k][0][1])
y, a, b = key
obs = L.joint(data[y][a], data[y][b], [x[0] for x in data[y][b]])
print("  ", a, b, " ".join(f"{t - obs[0][0]:.0f}:{d:.0f}" for t, d in obs))
m = [main[key][d] for d in main[key] if d]
print("   true clock", main[key][0][:3], " moved, all shifts", L.total(m))
