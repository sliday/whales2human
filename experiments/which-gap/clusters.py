"""The slopes inside recording groups (inside.py) and between them (after.py) with wider bands: whole years are drawn in the
west and whole families in the east, the units of plan.md, and the middle of the groups is drawn along. Unplanned.
Run: python clusters.py codas.csv"""
import csv, math, os, random, statistics as st, sys
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score

score.load(sys.argv[1])  # stops at another file
rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")) if r["nclicks"] == "4"]
EAST_OPENING, DRAWS = 58, 2000


def groups(place, sel):
    d = defaultdict(list)
    for r in rows:
        g = [1000 * float(r["ICI%d" % i]) for i in (1, 2, 3)]
        if r["loc"] == place and min(g) > 0 and sel(r, g):
            d[r["grpvar"], r["year"] if place == "BAL" else r["socunit"].strip()].append((math.log(g[0] + g[1]), math.log(g[2])))
    return {k: v for k, v in d.items() if len(v) >= 5}


def parts(v):
    mx, my = (st.mean(p[i] for p in v) for i in (0, 1))
    return mx, my, sum((a - mx) ** 2 for a, _ in v), sum((a - mx) * (b - my) for a, b in v)


def inside(p):
    s = sum(x[3] for x in p) / sum(x[2] for x in p)
    return s, math.exp(st.mean(x[1] for x in p) + s * (math.log(EAST_OPENING) - st.mean(x[0] for x in p)))


def between(p):
    mx, my = st.mean(x[0] for x in p), st.mean(x[1] for x in p)
    s = sum((x[0] - mx) * (x[1] - my) for x in p) / sum((x[0] - mx) ** 2 for x in p)
    return s, math.exp(my + s * (math.log(EAST_OPENING) - mx))


def line(name, place, sel, fit=inside):
    p = {k: parts(v) for k, v in groups(place, sel).items()}
    c = defaultdict(list)
    for (g, unit), x in p.items():
        c[unit].append(x)
    c, rng, out = list(c.values()), random.Random(2681), []
    for _ in range(DRAWS):
        out.append(fit([x for u in rng.choices(c, k=len(c)) for x in u]))
    band = [(sorted(o)[int(.025 * DRAWS)], sorted(o)[int(.975 * DRAWS) - 1]) for o in zip(*out)]
    s, pause = fit(list(p.values()))
    over = sum(o[1] >= 201 for o in out) / DRAWS
    print("%-52s %2d groups in %2d %s: slope %5.2f (%.2f to %.2f), pause at %d ms: %3.0f ms (%.0f to %.0f), 201 ms or more in %.1f%% of draws" % (
        name, len(p), len(c), "years" if place == "BAL" else "families", s, *band[0], EAST_OPENING, pause, *band[1], 100 * over))


three = ("41", "43", "46")
print("inside western groups")
for t in ("43", "41", "46"):
    line("  type " + t, "BAL", lambda r, g: r["codatype"] == t)
line("  the three together", "BAL", lambda r, g: r["codatype"] in three)
line("  last gap at least 1.3 times the others", "BAL", lambda r, g: g[2] >= 1.3 * max(g[:2]))
print("between western groups")
line("  the three together", "BAL", lambda r, g: r["codatype"] in three, between)
print("inside eastern groups")
slow = lambda g: g[0] + g[1] > 200
line("  opening over 200 ms, last gap longest", "HEL", lambda r, g: slow(g) and g[2] > max(g[:2]))
line("  the same, last gap at least 1.3 times the others", "HEL", lambda r, g: slow(g) and g[2] >= 1.3 * max(g[:2]))
line("  opening under 100 ms, last gap longest", "HEL", lambda r, g: g[0] + g[1] < 100 and g[2] > max(g[:2]))
