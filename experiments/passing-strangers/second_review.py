"""Checks made AFTER the score, on the review of @siriusfreak in #2496. The frozen verdict stays as it was.

  python3 -I second_review.py swss.csv GPS.csv ARGOS.csv sex.csv     sex.csv from fetch.py

Uses the study's own functions and seeds of its own. Standard library only, a few seconds.
"""
import collections, copy, csv, datetime, importlib.util, math, os, random, sys

spec = importlib.util.spec_from_file_location("passing", os.path.join(os.path.dirname(os.path.abspath(__file__)), "passing.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
data = P.load(*sys.argv[1:4])
rng = random.Random(2496)
DRAWS = 10000


def date(t):
    return datetime.datetime.fromtimestamp(t * 86400, datetime.timezone.utc).strftime("%d %b")


def short(w):
    return w.split()[0][-5:]


def blocks(rows, key):
    g = {}
    for x in rows:
        k = g.setdefault(key(x), [0, 0, 0])
        for i, q in enumerate(((x["u"] * x["v"].conjugate()).real, abs(x["u"]) ** 2, abs(x["v"]) ** 2)):
            k[i] += x["w"] * q
    return list(g.values())


def judge(name, S, C, whole=False, longest=None):
    """The plan's decision rule. whole: whole meetings are drawn again, not days."""
    key = (lambda x: x["m"]) if whole else (lambda x: x["unit"])
    gs, gc = blocks(S, key), blocks(C, key)
    s, c = P.agree(gs), P.agree(gc)
    m = {x["m"] for x in S}
    big = longest if longest is not None else max(sorted(m), key=lambda k: len({x["unit"] for x in S if x["m"] == k}))
    rest = P.agree(blocks([x for x in S if x["m"] != big], key))
    b = [(P.agree(rng.choices(gs, k=len(gs))), P.agree(rng.choices(gc, k=len(gc)))) for _ in range(DRAWS)]

    def ci(f):
        v = sorted(f(*x) for x in b)
        return v[int(.025 * DRAWS)], v[int(.975 * DRAWS) - 1]
    cs, cc, cd, ch = ci(lambda s, c: s), ci(lambda s, c: c), ci(lambda s, c: c - s), ci(lambda s, c: s - c / 2)
    v = ("NOTHING TO EXPLAIN" if cc[0] <= 0 or c < P.FLOOR else "COMPANY" if cd[0] > 0 and s <= c / 2 and rest <= c / 2 else
         "PLACE" if ch[0] > 0 and rest > c / 2 else "UNDECIDED")
    print("  %-52s strangers %+.3f (%+.2f to %+.2f)  companions %+.3f (%+.2f to %+.2f)  difference %+.2f (%+.2f to %+.2f)\n%54s less half %+.3f (%+.2f to %+.2f)  without the longest meeting %+.3f against half %.3f  %s" % (
        name, s, *cs, c, *cc, c - s, *cd, "", s - c / 2, *ch, rest, c / 2, v), flush=True)


def ready(d, **k):
    _, S, C, _ = P.prepare(d, **k)
    P.real(S + C)
    return S, C


S, C = ready(data)
print("1. THE MEETING OF 2011: had the two groups met before? Nearest-in-time distance of each day, km")
old, new = ("00823", "00838", "05654"), ("00845", "05921")
name = {short(w): w for w in data[2011]}
days = collections.defaultdict(dict)
for a in old:
    for b in new:
        x, y = sorted((name[a], name[b]))
        for t, d in P.joint_days(data[2011][x], data[2011][y], [q[0] for q in data[2011][y]]):
            days[math.floor(t)][a, b] = d
print("            " + "  ".join("%s-%s" % (a, b) for b in new for a in old))
for k in sorted(days):
    print("  %s    " % date(k) + "  ".join("%11s" % ("%.0f" % days[k][a, b] if (a, b) in days[k] else "-") for b in new for a in old))
july = [d for k in days for d in days[k].values() if date(k).endswith("Jul")]
aug = [d for k in days for d in days[k].values() if date(k).endswith("Aug")]
print("  days of pairs within 20 km: July %d of %d, August %d of %d; within 35 km in August %d" % (
    sum(d <= 20 for d in july), len(july), sum(d <= 20 for d in aug), len(aug), sum(d <= 35 for d in aug)))
t0 = data[2011][name["00845"]]
print("  first three positions of 00845: " + "; ".join("%s %.3f %.3f" % (datetime.datetime.fromtimestamp(p[0] * 86400, datetime.timezone.utc).strftime("%d %b %H:%M"), p[1], p[2]) for p in t0[:3]))
print("  The archive's list of tags gives 20 July 19:20 for the GPS tag of 00845. Its other tag has the same place of tagging and,")
print("  as time, the second of its first position, 18 July 14:56:57. That position lies %.0f km from the place of tagging." % abs(P.shift((0, 28.54421, -88.02514), t0[0])))
clean = copy.deepcopy(data)
clean[2011][name["00845"]] = [p for p in t0 if p[0] > P.day("2011-07-20 00:00:00")]
s, c = ready(clean)
print("  without that one position: strangers %d steps, %d meetings, %d days" % (len(s), len({x["m"] for x in s}), len({x["unit"] for x in s})))
judge("the score without that position", s, c)

print("\n2. HOW NEAR THE VERDICT IS TO THE OTHERS")
judge("as scored", S, C)
one = [dict(x, u=x["u"] / (abs(x["u"]) or 1), v=x["v"] / (abs(x["v"]) or 1)) for x in S]
two = [dict(x, u=x["u"] / (abs(x["u"]) or 1), v=x["v"] / (abs(x["v"]) or 1)) for x in C]
judge("direction only", one, two)
d = {y: v for y, v in data.items() if y != 2011}
s, c = ready(d)
judge("2011 left out of everything", s, c)
unit = lambda r: [dict(x, u=x["u"] / (abs(x["u"]) or 1), v=x["v"] / (abs(x["v"]) or 1)) for x in r]
judge("direction only, 2011 left out", unit(s), unit(c))
fast = lambda r: sorted((abs(x["u"]) + abs(x["v"])) / 2 for x in r)
for n, r in (("the strangers of 2011", [x for x in S if x["y"] == 2011]), ("the other strangers", [x for x in S if x["y"] != 2011]), ("companions", C)):
    print("  median speed of %s: %.0f km a day" % (n, fast(r)[len(r) // 2]))

print("\n3. WHOLE MEETINGS DRAWN AGAIN instead of days: days of one meeting are not separate")
judge("as scored, but whole meetings drawn", S, C, whole=True)

print("\n4. EACH STEP COUNTS ONE, not each day of a meeting: the count used before the 2011 distances were seen")
s, c = [dict(x, w=1.0) for x in S], [dict(x, w=1.0) for x in C]
share, have = collections.Counter(x["band"] for x in s), collections.Counter(x["band"] for x in c)
for x in c:
    x["w"] = share[x["band"]] / have[x["band"]]
judge("each step one, days drawn", s, c)
judge("each step one, whole meetings drawn", s, c, whole=True)

print("\n5. RULES THAT ONLY THE PROGRAM HELD")
s, c = [dict(x) for x in S], [dict(x) for x in C]
n = collections.Counter(x["unit"] for x in c)
share, have = collections.Counter(), collections.Counter()
for x in s:
    share[x["band"]] += x["w"]
for x in c:
    x["w"] = 1 / n[x["unit"]]
    have[x["band"]] += x["w"]
for x in c:
    x["w"] *= share[x["band"]] / have[x["band"]]
judge("a day of companions counts one over all distances", s, c)
floor, P.math = math.floor, type("M", (), {"__getattr__": lambda self, k: getattr(math, k), "floor": lambda self, t: math.floor(t - .25)})()
s, c = ready(data)
P.math = math
judge("every day begins 6 hours later", s, c)
n = collections.Counter(len({x["unit"] for x in S if x["m"] == m}) for m in {x["m"] for x in S})
print("  days of a meeting of strangers: " + ", ".join("%d days %d times" % k for k in sorted(n.items(), reverse=True)) + "; the longest is alone at the top, so no tie was broken")

print("\n6. POSITIONS FROM GPS ONLY")
gps = {y: {w: [p for p in v if p[3] < 1] for w, v in d.items()} for y, d in data.items() if y > 2010}
for label, r in (("strangers", S), ("companions", C)):
    q = [x for x in r if max(x[k][3] for k in "pqrs") < 1]
    print("  %s whose four positions are all GPS: %+.2f by step (%d steps)" % (label, P.agree([((x["u"] * x["v"].conjugate()).real, abs(x["u"]) ** 2, abs(x["v"]) ** 2) for x in q]), len(q)))

print("\n7. SAME PLACE, OTHER TIME: steps of single whales, another whale's step from within 20 km, this long before or after")
single = []
for y, d in data.items():
    for w, A in d.items():
        last = -1e9
        for i, p in enumerate(A):
            if p[0] < last:
                continue
            for q in A[i + 1:]:
                if q[0] - p[0] > 1.6:
                    break
                if q[0] - p[0] >= .4:
                    last = q[0]
                    v = P.shift(p, q) / (q[0] - p[0])
                    if abs(v) <= P.VMAX:
                        single.append((y, w, p, P.cap(v)))
                    break
print("  %d steps" % len(single))
for label, lo, hi, same in (("under 6 h", 0, .25, True), ("6 h to 1 day", .25, 1, True), ("1 to 2 days", 1, 2, True), ("2 to 3 days", 2, 3, True), ("3 to 10 days", 3, 10, True), ("10 to 30 days", 10, 30, True), ("another year", 0, 1e9, False)):
    g = []
    for i, a in enumerate(single):
        for b in single[:i]:
            if a[1] != b[1] and (a[0] == b[0]) == same and lo <= abs(a[2][0] - b[2][0]) < hi and abs(a[2][1] - b[2][1]) < .2 and abs(P.shift(a[2], b[2])) <= 20:
                g.append(((a[3] * b[3].conjugate()).real, abs(a[3]) ** 2, abs(b[3]) ** 2))
    print("  %-14s %+.2f (%d pairs of steps)" % (label, P.agree(g), len(g)))

print("\n8. SEX, 2002 to 2005, as the archive lists it: does the extra agreement of companions come from alike sexes?")
sex = {r["whale"]: r["sex"] for r in csv.DictReader(open(sys.argv[4]))}
print("  whales: " + ", ".join("%s %d" % k for k in sorted(collections.Counter(sex.values()).items())))
for label, r in (("strangers", S), ("companions", C)):
    for k, ok in (("both female", lambda a, b: a == b == "Female"), ("all others", lambda a, b: not a == b == "Female")):
        q = [x for x in r if x["y"] < 2010 and ok(sex[x["a"]], sex[x["b"]])]
        g = [((x["u"] * x["v"].conjugate()).real * w, abs(x["u"]) ** 2 * w, abs(x["v"]) ** 2 * w) for n in [collections.Counter(x["unit"] for x in q)] for x in q for w in [1 / n[x["unit"]]]]
        print("  %-10s %-11s %+.2f  (%d steps, %d meetings)" % (label, k, P.agree(g), len(q), len({x["m"] for x in q})))
