"""Checks chosen AFTER the score. None changes the verdict.

  python3 -I attack.py swss.csv GPS.csv ARGOS.csv
"""
import collections, importlib.util, math, os, random, sys

spec = importlib.util.spec_from_file_location("passing", os.path.join(os.path.dirname(os.path.abspath(__file__)), "passing.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
data = P.load(*sys.argv[1:4])
rng = random.Random(7)
R, S, C, _ = P.prepare(data)
P.real(R)


def group(rows, key):
    g = {}
    for x in rows:
        g.setdefault(key(x), []).append(x)
    return g


def table(rows, unit, whole):
    """Sums with each `unit` counting one, gathered into blocks `whole` for chance and interval."""
    out = {}
    for u, r in group(rows, unit).items():
        k = out.setdefault(whole(r[0]), [0, 0, 0, 0])
        for x in r:
            z = x["u"] * x["v"].conjugate() / len(r)
            for i, q in enumerate((z.real, abs(x["u"]) ** 2 / len(r), abs(x["v"]) ** 2 / len(r), z.imag)):
                k[i] += q
    return list(out.values())


def show(name, g, n=4000):
    b = sorted(P.agree(rng.choices(g, k=len(g))) for _ in range(n))
    o, hit = sum(x[0] for x in g), 0
    for _ in range(n):
        t = 0
        for x in g:
            h = rng.random() * 2 * math.pi
            t += x[0] * math.cos(h) - x[3] * math.sin(h)
        hit += t >= o
    print("%-62s %+.2f (%+.2f to %+.2f)  p %.4f  blocks %d" % (name, P.agree(g), b[int(.025 * n)], b[int(.975 * n) - 1], (hit + 1) / (n + 1), len(g)))


print("1. Whole meetings as blocks, not days")
show("strangers, a day counts one, drawn by meeting", table(S, lambda x: x["unit"], lambda x: x["m"]))
show("strangers, a meeting counts one", table(S, lambda x: x["m"], lambda x: x["m"]))
show("the same without 2011", table([x for x in S if x["y"] != 2011], lambda x: x["m"], lambda x: x["m"]))
for x in C:
    x["m"] = ("c", x["m"])
show("companions, a meeting counts one", table(C, lambda x: x["m"], lambda x: x["m"]))

print("\n2. Only the first step of each pair of strangers in a meeting, and the later ones")
first = {}
for x in sorted(S, key=lambda x: x["p"][0]):
    first.setdefault((x["m"], x["a"], x["b"]), id(x))
f = [x for x in S if id(x) in first.values()]
show("first steps (%d)" % len(f), table(f, lambda x: x["m"], lambda x: x["m"]))
l = [x for x in S if id(x) not in first.values()]
show("later steps (%d)" % len(l), table(l, lambda x: x["m"], lambda x: x["m"]))

print("\n3. Had the strangers been near each other at all in the 30 days before?")
for name, ok in (("never within 20 km", lambda v: not any(d <= P.NEAR for d in v)), ("once or more", lambda v: any(d <= P.NEAR for d in v))):
    r = []
    for x in S:
        A, B = data[x["y"]][x["a"]], data[x["y"]][x["b"]]
        v = [d for t, d in P.joint_days(A, B, [q[0] for q in B]) if x["p"][0] - P.PAST <= t < x["p"][0] - 1]
        if ok(v):
            r.append(x)
    if r:
        show("%s (%d steps, %d pairs)" % (name, len(r), len({(x["a"], x["b"]) for x in r})), table(r, lambda x: x["m"], lambda x: x["m"]))

print("\n4. All pairs that are not companions, by distance at the start. A day of a season counts one, blocks are weeks")
far = []
for lo, hi in ((0, 20), (20, 40), (40, 80), (80, 160), (160, 320), (320, 2000)):
    q = [x for x in P.steps(data, within=hi, beyond=lo)[0] if x["c"] != "companions" and x["c"] != "no past"]
    P.real(q)
    g = table(q, lambda x: (x["y"], math.floor(x["p"][0])), lambda x: (x["y"], math.floor(x["p"][0] / 7)))
    show("%d to %d km (%d steps)" % (lo, hi, len(q)), g)

print("\n5. The same strangers, the second whale's movement some days later")
for wait in (3, 5, 7, 10):
    r = []
    for x in S:
        B = data[x["y"]][x["b"]]
        k = P.near(B, [q[0] for q in B], x["r"][0] + wait)
        if k is None:
            continue
        e = next((q for q in B[k + 1:] if .4 <= q[0] - B[k][0] <= 1.6), None)
        if e:
            r.append(dict(x, v=P.cap(P.shift(B[k], e) / (e[0] - B[k][0]))))
    show("%d days later (%d steps)" % (wait, len(r)), table(r, lambda x: x["m"], lambda x: x["m"]))

print("\n6. What strangers do after the step: distance at its end against its start")
for n, r in (("strangers", S), ("companions", C)):
    e = [abs(P.shift(x["q"], x["s"])) for x in r]
    print(n, "still within 20 km at the end: %d of %d; median distance %.0f km at the start, %.0f at the end" % (
        sum(d <= P.NEAR for d in e), len(e), sorted(x["d"] for x in r)[len(r) // 2], sorted(e)[len(e) // 2]))
print("\n7. Pairs of strangers: season, whales, day of the season's first step, km, agreement by meeting")
for m, r in sorted(group(S, lambda x: x["m"]).items(), key=lambda k: k[1][0]["p"][0]):
    print(r[0]["y"], sorted({x["a"].split()[0][-5:] for x in r}), "x", sorted({x["b"].split()[0][-5:] for x in r}), " km", [round(x["d"]) for x in r][:8],
          "angle between courses", [round(abs(math.degrees(math.atan2((x["u"] * x["v"].conjugate()).imag, (x["u"] * x["v"].conjugate()).real)))) for x in r][:8])

print("\n8. The same kind of tag: only the Argos seasons 2002 to 2005, companions at the strangers' distances")
old = {y: d for y, d in data.items() if y < 2010}
_, s, c, _ = P.prepare(old)
P.line("2002 to 2005", s, c, rng, 4000)
new = {y: d for y, d in data.items() if y > 2010}
_, s, c, _ = P.prepare(new)
P.line("2011 and 2013", s, c, rng, 4000)

print("\n9. Check 4 without 2011")
for lo, hi in ((0, 20), (20, 40), (40, 80), (80, 160)):
    q = [x for x in P.steps({y: d for y, d in data.items() if y != 2011}, within=hi, beyond=lo)[0] if x["c"] not in ("companions", "no past")]
    P.real(q)
    show("%d to %d km (%d steps)" % (lo, hi, len(q)), table(q, lambda x: (x["y"], math.floor(x["p"][0])), lambda x: (x["y"], math.floor(x["p"][0] / 7))))

print("\n10. Companions less strangers when whole meetings are drawn again, a day counts one, distances matched")
_, s, c, _ = P.prepare(data)
P.real(s + c)


def blocks(rows):
    g = {}
    for x in rows:
        k = g.setdefault(x["m"], [0, 0, 0])
        for i, q in enumerate(((x["u"] * x["v"].conjugate()).real, abs(x["u"]) ** 2, abs(x["v"]) ** 2)):
            k[i] += x["w"] * q
    return list(g.values())


gs, gc = blocks(s), blocks(c)
b = [(P.agree(rng.choices(gs, k=len(gs))), P.agree(rng.choices(gc, k=len(gc)))) for _ in range(4000)]
for name, f in (("companions less strangers", lambda s, c: c - s), ("strangers less half of companions", lambda s, c: s - c / 2)):
    v = sorted(f(*x) for x in b)
    print("%s %+.2f (%+.2f to %+.2f)" % (name, f(P.agree(gs), P.agree(gc)), v[100], v[3899]))
