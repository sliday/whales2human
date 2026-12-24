"""Afterwards, no plan: does the pause shrink with the opening inside western recordings as it does between them?
Run: python inside.py codas.csv   (uses score.py beside it; score.load compares the SHA-256 and stops at any other file)"""
import csv, math, os, random, statistics as st, sys
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score

score.load(sys.argv[1])  # stops at another file
rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")) if r["loc"] == "BAL" and r["nclicks"] == "4"]
EAST_OPENING, EAST_PAUSE = 58, 201


def groups(sel):
    d = defaultdict(list)
    for r in rows:
        g = [float(r["ICI%d" % i]) for i in (1, 2, 3)]
        if min(g) > 0 and sel(r, g):
            d[r["grpvar"]].append((math.log(1000 * (g[0] + g[1])), math.log(1000 * g[2])))
    return [v for v in d.values() if len(v) >= 5]


def fit(gs):
    sxx = sxy = syy = 0
    for v in gs:
        mx, my = st.mean(a for a, _ in v), st.mean(b for _, b in v)
        sxx += sum((a - mx) ** 2 for a, _ in v); sxy += sum((a - mx) * (b - my) for a, b in v); syy += sum((b - my) ** 2 for _, b in v)
    k = (syy - sxx) / (2 * sxy)
    return sxy / sxx, k + math.sqrt(k * k + 1), sxy / math.sqrt(sxx * syy)


def pause(gs, s):  # carried on from the middle of the groups to the eastern opening
    mx, my = (st.mean(st.mean(p[i] for p in v) for v in gs) for i in (0, 1))
    return math.exp(my + s * (math.log(EAST_OPENING) - mx))


print("inside western recording groups, each about its own middle; the east has %d ms after an opening of %d ms" % (EAST_PAUSE, EAST_OPENING))
for name, sel in (("three and one, types 41 43 46", lambda r, g: r["codatype"] in ("41", "43", "46")), ("type 41", lambda r, g: r["codatype"] == "41"),
                  ("type 43", lambda r, g: r["codatype"] == "43"), ("type 46", lambda r, g: r["codatype"] == "46"),
                  ("last gap longest", lambda r, g: g[2] > max(g[:2])), ("last gap at least 1.3 times the others", lambda r, g: g[2] >= 1.3 * max(g[:2]))):
    gs = groups(sel); a, b, r = fit(gs); rnd = random.Random(2681)
    bs = sorted(fit([rnd.choice(gs) for _ in gs])[0] for _ in range(1000))
    lo, hi = bs[25], bs[974]
    print("%s: %d groups, %d calls; slope %.2f (%.2f to %.2f), error on both sides %.2f, r %.2f; pause %.0f ms (%.0f to %.0f), with the other slope %.0f ms" % (
        name, len(gs), sum(map(len, gs)), a, lo, hi, b, r, pause(gs, a), pause(gs, hi), pause(gs, lo), pause(gs, b)))
gs = groups(lambda r, g: r["codatype"] in ("41", "43", "46")); mx, my = (st.mean(st.mean(p[i] for p in v) for v in gs) for i in (0, 1))
print("slope that would lead from the western middle (%.0f + %.0f ms) to the east: %.2f" % (math.exp(mx), math.exp(my), (my - math.log(EAST_PAUSE)) / (mx - math.log(EAST_OPENING))))

print("\nwestern calls whose last gap is at least 1.3 times the others, by opening; medians, groups equal")
edges = [0, 100, 150, 200, 250, 300, 350, 400, 500, 600, 900]
types = defaultdict(lambda: defaultdict(list)); allb = defaultdict(lambda: defaultdict(list)); n43 = defaultdict(lambda: defaultdict(list))
for r in rows:
    g = [1000 * float(r["ICI%d" % i]) for i in (1, 2, 3)]
    if min(g) <= 0 or g[2] < 1.3 * max(g[:2]): continue
    for e, f in zip(edges, edges[1:]):
        if e <= g[0] + g[1] < f:
            allb[e, f][r["grpvar"]].append(g[2]); types[e, f][r["codatype"]].append(1)
            if r["codatype"] == "43": n43[e, f][r["grpvar"]].append(g[2])
for k in sorted(allb):
    v = allb[k]; t = sorted(types[k].items(), key=lambda x: -len(x[1]))[:4]
    print("opening %3d to %3d ms: %4d calls in %2d groups, pause %3.0f ms; types %s; type 43 alone %s" % (
        *k, sum(map(len, v.values())), len(v), st.median(st.median(x) for x in v.values()), ", ".join("%s %d" % (a, len(b)) for a, b in t),
        "%.0f ms" % st.median(st.median(x) for x in n43[k].values()) if n43[k] else "none"))

print("\ntype 43 in the west, more closely")
d = defaultdict(list)
for r in rows:
    if r["codatype"] == "43": d[r["grpvar"]].append(([1000 * float(r["ICI%d" % i]) for i in (1, 2, 3)], r["year"], r["codacontam"], float(r["codamax"])))
o = sorted(g[0] + g[1] for v in d.values() for g, *_ in v); q = lambda z: o[int(z * (len(o) - 1))]
print("openings: least %.0f, middle 80%% %.0f to %.0f, most %.0f ms" % (o[0], q(.1), q(.9), o[-1]))
lg = lambda v: [(math.log(g[0] + g[1]), math.log(g[2])) for g, *_ in v]
big = {k: fit([lg(v)])[0] for k, v in d.items() if len(v) >= 15}
print("slopes of the %d groups with 15 calls or more: %s" % (len(big), " ".join("%.2f" % x for x in sorted(big.values()))))
years = sorted({v[0][1] for v in d.values()})
lo = [fit([lg(v) for v in d.values() if len(v) >= 5 and v[0][1] != y])[0] for y in years]
print("without any one year: %.2f to %.2f" % (min(lo), max(lo)))
for name, keep in (("flag of the authors not set", lambda c, p: c.strip().lower() in ("good", "false", "0")), ("probability .8 or more", lambda c, p: p >= .8)):
    s = [w for w in ([x for x in v if keep(x[2], x[3])] for v in d.values()) if len(w) >= 5]
    print("%s: %s" % (name, "slope %.2f, %d calls" % (fit([lg(w) for w in s])[0], sum(map(len, s))) if s else "none (flags are %s)" % sorted({x[2] for v in d.values() for x in v})))

print("\nthe same inside eastern recording groups, last gap longest")
rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")) if r["loc"] == "HEL" and r["nclicks"] == "4"]
opening = lambda g: 1000 * (g[0] + g[1])
for name, sel in (("opening over 200 ms", lambda r, g: opening(g) > 200 and g[2] > max(g[:2])),
                  ("over 200 ms and last gap at least 1.3 times the others", lambda r, g: opening(g) > 200 and g[2] >= 1.3 * max(g[:2])),
                  ("opening under 100 ms", lambda r, g: opening(g) < 100 and g[2] > max(g[:2]))):
    gs = groups(sel); a, b, r = fit(gs); rnd = random.Random(2681)
    bs = sorted(fit([rnd.choice(gs) for _ in gs])[0] for _ in range(1000))
    own = lambda i: math.exp(math.sqrt(sum((p[i] - st.mean(q[i] for q in v)) ** 2 for v in gs for p in v) / sum(len(v) - 1 for v in gs)))
    print("%s: %d groups, %d calls; slope %.2f (%.2f to %.2f), r %.2f; spread inside a group: opening times or divided by %.2f, pause %.2f; pause carried on to %d ms: %.0f ms (%.0f to %.0f)" % (
        name, len(gs), sum(map(len, gs)), a, bs[25], bs[974], r, own(0), own(1), EAST_OPENING, pause(gs, a), pause(gs, bs[974]), pause(gs, bs[25])))
