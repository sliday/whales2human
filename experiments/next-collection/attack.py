"""Checks chosen after the score. python3 -I attack.py INPUTS"""
import collections, math, os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nextsea as N

folder = sys.argv[1]
data = N.load(folder)
rows, _, _ = N.steps(data)
N.meetings(rows)
base, _ = N.comparison(data)
col = N.collect(rows, base)
name = lambda y: N.SEA[y[0]] + " " + y[1:]
new = lambda c: [y for y in c if y[0] != "M"]
t = lambda x: "%+.2f" % math.tanh(x)

print("1. The same pooling on the plain scale from -1 to 1 instead of z")
P = {}
for y in col:
    R = [x for x in rows if x["y"] == y]
    units = sorted({x["unit"] for x in R})
    J = [N.estimate([x for x in R if x["unit"] != u])[0] for u in units]
    m = statistics.mean(J)
    P[y] = (N.estimate(R)[0] - math.tanh(base[y[0]][0]), math.sqrt((len(J) - 1) / len(J) * sum((j - m) ** 2 for j in J)))
for nm, ys in (("six new seasons", new(col)), ("all ten", list(col))):
    m, h, tau, p = N.pool([P[y] for y in ys])
    print("   %-16s average %+.2f (%+.2f to %+.2f), spread %.2f, a new season %+.2f to %+.2f" % (nm, m, m - h, m + h, tau, m - p, min(1, m + p)))

print("2. How many new seasons are above 0? All six, all ten. If a season is above 0 with chance q, q is at least")
print("   %.2f from six of six, %.2f from ten of ten (one-sided 95%%)" % (.05 ** (1 / 6), .05 ** (1 / 10)))

print("3. Distance at the start, by season: agreement (days)")
for y in col:
    s = []
    for l, h in ((0, 5), (5, 10), (10, 20)):
        R = [x for x in rows if x["y"] == y and l <= x["d"] < h]
        s.append("%d-%d km %s" % (l, h, "%+.2f (%d)" % (N.estimate(R)[0], N.estimate(R)[3]) if R else "  -"))
    e = [math.sqrt(sum(i * i for i in x["e"]) / 4) for x in rows if x["y"] == y]
    print("   %-24s %s   mean start %.0f km, step %.2f days, position error %.1f km per axis" % (
        name(y), "  ".join(s), statistics.mean(x["d"] for x in rows if x["y"] == y), statistics.median(x["dt"] for x in rows if x["y"] == y), statistics.median(e)))

print("4. Azores 2024 against the other new seasons at the same distance, 10 to 20 km")
for x in rows:
    x["band"] = 0 if x["d"] < 5 else 1 if x["d"] < 10 else 2
A = N.estimate([x for x in rows if x["y"] == "A2024" and x["band"] == 2])
B = N.estimate([x for x in rows if x["y"][0] in "BC" and x["band"] == 2])
d, s = A[1] - B[1], math.hypot(A[2], B[2])
print("   Azores %+.2f (%d days), others %+.2f (%d days), difference on the z scale %+.2f (%+.2f to %+.2f)" % (A[0], A[3], B[0], B[3], d, d - 1.96 * s, d + 1.96 * s))

print("5. Would the other seasons look like the Azores with positions as rough as there?")
rng = random.Random(5)
err = [x["e"] for x in rows if x["y"] == "A2024"]
dts = [x["dt"] for x in rows if x["y"] == "A2024"]
for y in new(col):
    if y[0] == "A":
        continue
    out = []
    for _ in range(300):
        R = []
        for x in rows:
            if x["y"] == y:
                e, dt = rng.choice(err), rng.choice(dts)
                R.append(dict(x, u=N.cap(x["u"] + (N.g(rng, e[1]) - N.g(rng, e[0])) / dt), v=N.cap(x["v"] + (N.g(rng, e[3]) - N.g(rng, e[2])) / dt)))
        out.append(N.estimate(R)[0])
    out.sort()
    print("   %-24s %+.2f as it is, %+.2f (%+.2f to %+.2f) with the errors of the Azores added" % (name(y), N.estimate([x for x in rows if x["y"] == y])[0], out[150], out[7], out[292]))
for cut in (10, 7, 5):
    R = [x for x in rows if x["y"] == "A2024" and max(x["e"]) * math.sqrt(2) <= cut]
    e = N.estimate(R)
    print("   Azores 2024, all four positions known to %2d km: %+.2f (%s to %s), %d days" % (cut, e[0], t(e[1] - 1.96 * e[2]), t(e[1] + 1.96 * e[2]), e[3]))

print("6. Days of one meeting may not be separate. Error of a season by whole days three at a time (blocks of 3 days)")
R3 = [dict(x, unit=(x["unit"][0], x["unit"][1], x["unit"][2] // 3)) for x in rows]
c3 = {}
for y in col:
    r, zz, se, k = N.estimate([x for x in R3 if x["y"] == y])
    c3[y] = (r, zz - base[y[0]][0], se, k)
N.summary("   blocks of 3 days", c3)
print("   every season alone: " + ", ".join("%s %s to %s" % (name(y), t(c[1] - 1.96 * c[2]), t(c[1] + 1.96 * c[2])) for y, c in c3.items() if y[0] != "M"))

print("7. Every new season left out")
for k in new(col):
    N.summary("   without " + name(k), {y: c for y, c in col.items() if y != k})
print("8. Every pair of the Azores 2024: start distance, steps, agreement")
by = collections.defaultdict(list)
for x in rows:
    if x["y"] == "A2024":
        by[x["a"], x["b"]].append(x)
for k, R in by.items():
    print("   %s %s  %2d steps  %4.1f km  %+.2f" % (*k, len(R), statistics.mean(x["d"] for x in R), N.estimate(R)[0]))
print("9. Seasons with at least 3 days")
N.MINDAYS = 3
N.summary("   ", N.collect(rows, base))
N.MINDAYS = 5
print("10. Without each whale's first two days with a tag")
late = {y: {a: [p for p in A if p[0] >= A[0][0] + 2] for a, A in W.items()} for y, W in data.items()}
late = {y: {a: A for a, A in W.items() if len(A) > 1} for y, W in late.items()}
c2 = N.full(late)
print("   " + ", ".join("%s %+.2f (%d)" % (name(y), c[0], c[3]) for y, c in c2.items()))
N.summary("   ", c2)
print("11. Is the difference between seasons more than chance? Weighted scatter against its expectation")
for nm, ys in (("six new seasons", new(col)), ("without the Azores", [y for y in new(col) if y[0] != "A"])):
    w = [1 / col[y][2] ** 2 for y in ys]
    m = sum(a * col[y][1] for a, y in zip(w, ys)) / sum(w)
    print("   %-20s %.1f, expected %d" % (nm, sum(a * (col[y][1] - m) ** 2 for a, y in zip(w, ys)), len(ys) - 1))
print("12. How often would the frozen rule say GENERAL if seasons average 0.9 and differ as much as these seem to (0.5)?")
rng, hit, wide = random.Random(12), 0, 0
for _ in range(200):
    c = N.collect(N.scaffold(rows, rng, .9, spread=.5), {})
    v, P0, _ = N.decide(c)
    hit += v == "GENERAL"
    wide += all(x[1] > 1.96 * x[2] for y, x in c.items() if y[0] != "M")
print("   %d%% GENERAL. All six new seasons surely above 0 in %d%%" % (hit / 2, wide / 2))
