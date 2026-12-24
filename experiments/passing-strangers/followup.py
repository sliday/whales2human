"""Checks made AFTER the score and after a review of 24 December 2026. The frozen verdict stays as it was.
Uses the study's own functions; the reviewer's check.py reaches the same points with other code.

  python3 -I followup.py swss.csv GPS.csv ARGOS.csv
"""
import collections, importlib.util, math, os, random, sys

spec = importlib.util.spec_from_file_location("passing", os.path.join(os.path.dirname(os.path.abspath(__file__)), "passing.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
data = P.load(*sys.argv[1:4])
rng = random.Random(24)
UNIT_A = {"2505" + x for x in ("669", "670", "701", "709", "719", "720")}   # MMS 2008-006, page 164


def pair(x):
    return x["y"], x["a"], x["b"]


def table(rows, unit, whole):
    """Each unit counts one; units are gathered into blocks for interval and chance."""
    g, out = collections.defaultdict(list), {}
    for x in rows:
        g[unit(x)].append(x)
    for r in g.values():
        k = out.setdefault(whole(r[0]), [0, 0, 0, 0])
        for x in r:
            z = x["u"] * x["v"].conjugate()
            for i, q in enumerate((z.real, abs(x["u"]) ** 2, abs(x["v"]) ** 2, z.imag)):
                k[i] += q / len(r)
    return list(out.values())


def show(name, rows, unit, whole, n=4000):
    if not rows:
        return print("%-58s none" % name)
    g = table(rows, unit, whole)
    b = sorted(P.agree(rng.choices(g, k=len(g))) for _ in range(n))
    o, hit = sum(x[0] for x in g), 0
    for _ in range(n):
        t = 0
        for x in g:
            h = rng.random() * 2 * math.pi
            t += x[0] * math.cos(h) - x[3] * math.sin(h)
        hit += t >= o
    print("%-58s %3d steps %2d pairs %2d blocks  %+.2f (%+.2f to %+.2f)  p %.4f" % (
        name, len(rows), len({pair(x) for x in rows}), len(g), P.agree(g), b[int(.025 * n)], b[int(.975 * n) - 1], (hit + 1) / (n + 1)))


day, meeting = (lambda x: x["unit"]), (lambda x: x["m"])
R, S, C, _ = P.prepare(data)
P.real(R)

print("1. The planned variant 'direction only' under the plan's own decision rule. passing.py printed it without a verdict")
_, s, c, _ = P.prepare(data)
P.real(s + c)
for x in s + c:
    for o in "uv":
        x[o] = x[o] / abs(x[o]) if x[o] else 0
d = P.decide(s, c, rng, 10000)
print("strangers %+.3f (%+.2f to %+.2f)  companions %+.3f (%+.2f to %+.2f)  difference %+.3f (%+.2f to %+.2f)  half of companions %+.3f  strangers without the longest meeting %+.3f  %s" % (
    d["strangers"], *d["cs"], d["companions"], *d["cc"], d["companions"] - d["strangers"], *d["cd"], d["companions"] / 2, d["rest"], d["verdict"]))
show("strangers, direction only, by meeting", s, day, meeting)
show("the same without 2011", [x for x in s if x["y"] != 2011], day, meeting)

print("\n2. Courses at most 30 and 90 degrees apart, companions at the strangers' distances")
for name, r in (("strangers", S), ("companions", C)):
    w = sum(x["w"] for x in r)
    a = [(x["w"], abs(math.degrees(math.atan2((x["u"] * x["v"].conjugate()).imag, (x["u"] * x["v"].conjugate()).real)))) for x in r]
    print("%-12s" % name, *("%.0f%%" % (100 * sum(q for q, z in a if z <= k) / w) for k in (30, 90)))

print("\n3. Were the strangers strangers? Joint days before the step")
jd = {}
for x in S:
    if pair(x) not in jd:
        A, B = data[x["y"]][x["a"]], data[x["y"]][x["b"]]
        jd[pair(x)] = P.joint_days(A, B, [q[0] for q in B])
month = [x for x in S if any(k <= P.NEAR and x["p"][0] - P.PAST <= t < x["p"][0] - 1 for t, k in jd[pair(x)])]
print("within 20 km on some day of the past month: %d of %d steps, %d of %d pairs" % (len(month), len(S), len({pair(x) for x in month}), len(jd)))
first = {}
for x in sorted(S, key=lambda x: x["p"][0]):
    first.setdefault(pair(x), x["p"][0])
met = {p for p, t0 in first.items() if any(k <= P.NEAR and t < t0 - 1 for t, k in jd[p])}
print("pairs within 20 km on any day before their first step as strangers: %d of %d" % (len(met), len(first)))
reunion = [x for x in S if "2505655" in (x["a"], x["b"]) and {x["a"], x["b"]} & UNIT_A]
print("steps of whale 2505655 with unit A, a reunion by the project's report: %d of %d, in %d meeting(s) of %s steps" % (
    len(reunion), len(S), len({x["m"] for x in reunion}), [sum(y["m"] == m for y in S) for m in {x["m"] for x in reunion}]))
two = [x for x in S if {x["a"], x["b"]} == {"2505650", "2505726"}]
print("steps of 2505650 with 2505726, together for almost two weeks by the report: %d" % len(two))
ids = {id(x) for x in reunion}
rest = [x for x in S if id(x) not in ids]
show("strangers without the reunion, by day", rest, day, day)
show("strangers without the reunion, by meeting", rest, day, meeting)
s = [dict(x) for x in rest]
c = [dict(x) for x in C]
P.weigh(s, c)
d = P.decide(s, c, rng, 10000)
print("   the decision rule without the reunion: strangers %+.2f companions %+.2f difference %+.2f (%+.2f to %+.2f) %s" % (
    d["strangers"], d["companions"], d["companions"] - d["strangers"], *d["cd"], d["verdict"]))
fresh = [x for x in rest if pair(x) not in met]
show("never seen within 20 km before the first step, by meeting", fresh, day, meeting)
show("the same without 2011", [x for x in fresh if x["y"] != 2011], day, meeting)

print("\n4. By distance: strangers and in-between pairs apart. Ties are searched among companion steps within 20 km. Days count one, blocks are weeks")
near = [x for x in R if x["c"] == "companions"]
dd, ww = (lambda x: (x["y"], math.floor(x["p"][0]))), (lambda x: (x["y"], math.floor(x["p"][0] / 7)))
for lo, hi in ((0, 20), (20, 40), (40, 80), (80, 160)):
    q, _ = P.steps(data, within=hi, beyond=lo)
    P.real(q)
    tied = 0
    if lo:
        for x in q:
            if x["c"] in ("strangers", "tied"):
                f = P.groups(near, x["y"], x["p"][0])
                tied += x["c"] == "strangers" and f(x["a"]) == f(x["b"])
                x["c"] = "tied" if f(x["a"]) == f(x["b"]) else "strangers"
    st = [x for x in q if x["c"] == "strangers"]
    print("%d to %d km: %d stranger steps newly found to be tied" % (lo, hi, tied))
    show("  strangers", st, dd, ww)
    show("  strangers without 2011", [x for x in st if x["y"] != 2011], dd, ww)
    show("  in between (near on 25 to 50%% of past days, or never far)" .replace("%%", "%"), [x for x in q if x["c"] == "between"], dd, ww)
    if lo == 20:
        s, c = P.meet(q, "strangers"), P.meet(q, "companions")
        P.weigh(s, c)
        P.line("  planned variant 20 to 40 km, ties mended", s, c, rng, 4000)

print("\n5. Time run backwards: what the backward strangers are by the forward classes, same pair within a day")
back = P.prepare(P.mirror(data))[1]
fwd = collections.defaultdict(list)
for x in R:
    fwd[pair(x)].append((x["p"][0], x["c"]))
kind = collections.Counter()
for x in back:
    v = [(abs(t + x["p"][0]), c) for t, c in fwd[pair(x)]]
    kind[min(v)[1] if v and min(v)[0] <= 1 else "no forward step that day"] += 1
print(len(back), "steps:", dict(kind.most_common()))

print("\n6. The verdict without each whale that is ever a stranger, and without each meeting of strangers")
out = collections.defaultdict(list)
for y, w in sorted({(x["y"], x[k]) for x in S for k in "ab"}):
    q = {a: {k: v for k, v in b.items() if (a, k) != (y, w)} for a, b in data.items()}
    _, s, c, _ = P.prepare(q)
    P.real(s + c)
    out[P.decide(s, c, rng, 1000)["verdict"]].append(w.split()[0])
print("whales:", {k: v if len(v) < 4 else len(v) for k, v in out.items()})
out = collections.Counter()
for m in sorted({x["m"] for x in S}):
    s, c = [dict(x) for x in S if x["m"] != m], [dict(x) for x in C]
    P.weigh(s, c)
    out[P.decide(s, c, rng, 1000)["verdict"]] += 1
print("meetings:", dict(out))
