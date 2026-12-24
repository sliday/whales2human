"""T-2551, after the score: every rule that only the program held, and the verdict under each reading.

  python3 -I method_choices.py INPUTS

Written after the review of @siriusfreak on #2551, who found the jackknife unit, the weight of a step, the filing of the
comparison and the 15 km limit to matter. INPUTS as in nextsea.py, whose steps, comparison pairs and pooling are used unchanged.
Standard library only, about ten seconds. The first line of part 1 must repeat the score.
"""
import bisect, collections, csv, itertools, math, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nextsea as N

FOLDER = sys.argv[1].rstrip("/")


class EachAxis:
    """The module math, but hypot gives the larger of the two. nextsea.load uses hypot for the Azores error only."""
    def __getattr__(self, k):
        return getattr(math, k)

    def hypot(self, a, b):
        return max(a, b)


def load(limit=15.0, axis=False):
    N.SEMAX, N.math = limit, EachAxis() if axis else math
    data = N.load(FOLDER)
    N.SEMAX, N.math = 15.0, math
    return data


def estimate(rows, weight="day", unit="day"):
    """As nextsea.estimate. weight: each day of a meeting counts one, or each step. unit: what is left out in turn for the error.
    The floor of the error stays 1 over the root of 2 x days. With one meeting only the floor is left."""
    n = collections.Counter(x["unit"] for x in rows)
    s = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for x in rows:
        w = 1 / n[x["unit"]] if weight == "day" else 1.0
        t = s[x["unit"] if unit == "day" else x["unit"][:2]]
        for i, v in enumerate(((x["u"] * x["v"].conjugate()).real, abs(x["u"]) ** 2, abs(x["v"]) ** 2)):
            t[i] += w * v
    parts, days = list(s.values()), len(n)
    r, tot, k = N.agree(parts), [sum(c) for c in zip(*parts)], len(parts)
    se = 0.0
    if k > 1:
        J = []
        for t in parts:
            a, b = tot[1] - t[1], tot[2] - t[2]
            J.append(N.z((tot[0] - t[0]) / math.sqrt(a * b)) if a > 0 and b > 0 else 0.0)
        m = sum(J) / k
        se = math.sqrt((k - 1) / k * sum((j - m) ** 2 for j in J))
    return r, N.z(r), max(se, 1 / math.sqrt(2 * days)), days


def pairs(data, order="file"):
    """The comparison of rule 7 with the time of both steps kept, in the order in which nextsea.py meets them (order of the source rows),
    or with whales sorted by tag name, or with steps sorted by time."""
    out, by = collections.defaultdict(list), collections.defaultdict(list)
    for s in N.singles(data):
        by[s[0]].append(s)
    for y, S in by.items():
        S = sorted(S, key=lambda s: (s[1], s[2][0])) if order == "tag" else sorted(S, key=lambda s: (s[2][0], s[1])) if order == "time" else S
        for p, q in itertools.combinations(S, 2):
            if p[1] != q[1] and abs(p[2][0] - q[2][0]) >= N.OTHER and abs(p[2][1] - q[2][1]) < 0.2 and abs(N.shift(p[2], q[2])) <= N.NEAR:
                out[y[0]].append((y, p[2][0], q[2][0], p[3], q[3]))
    return out


FILING = {"first met": lambda a, b: a, "second met": lambda a, b: b, "earlier step": min, "later step": max}


def base(P, filing="first met"):
    """{sea: (z, error)} and what to print"""
    out, show = {}, {}
    for sea, R in P.items():
        e = N.estimate([dict(u=u, v=v, unit=(y, math.floor(FILING[filing](a, b)))) for y, a, b, u, v in R])
        show[sea] = (e[0], e[3])
        if e[3] >= 20:
            out[sea] = (e[1], e[2])
    return out, show


def collect(rows, B, **k):
    by, out = collections.defaultdict(list), {}
    for x in rows:
        by[x["y"]].append(x)
    for y, R in sorted(by.items()):
        r, zz, se, days = estimate(R, **k)
        if days >= N.MINDAYS:
            b, bs = B.get(y[0], (0.0, 0.0))
            out[y] = (r, zz - b, math.hypot(se, bs), days)
    return out


def tell(name, col, note=""):
    v, P, _ = N.decide(col)
    print("  %-52s %-9s  average %+.2f (%+.2f to %+.2f)  a new season %+.2f to %+.2f, lower end on z %+.4f%s" % (
        name, v, *(math.tanh(x) for x in (P[0], P[0] - P[1], P[0] + P[1], P[0] - P[3], P[0] + P[3])), P[0] - P[3], note), flush=True)


def a23(rows):
    e = N.estimate([x for x in rows if x["y"] == "A2023"])
    return "   Azores 2023 %+.2f on %d days" % (e[0], e[3])


def turned(data):
    """Steps with the higher tag number setting the clock"""
    new = {y: {a: "%04d" % (9999 - i) for i, a in enumerate(sorted(W))} for y, W in data.items()}
    return N.meetings(N.steps({y: {new[y][a]: A for a, A in W.items()} for y, W in data.items()})[0])


data = load()
rows = N.meetings(N.steps(data)[0])
P = pairs(data)
B = base(P)[0]
print("1. ONE RULE CHANGED AT A TIME")
tell("as scored", collect(rows, B))
tell("error: one meeting left out at a time, not one day", collect(rows, B, unit="meeting"))
tell("weight: each step counts one, not each day", collect(rows, B, weight="step"))
tell("both", collect(rows, B, weight="step", unit="meeting"))

print("2. THE COMPARISON: under which of its two days a pair of steps is filed")
for order in ("file", "tag", "time"):
    Q = P if order == "file" else pairs(data, order)
    for f in FILING if order == "file" else ("first met",):
        b, show = base(Q, f)
        tell({"file": "", "tag": "whales sorted by tag number, ", "time": "steps sorted by time, "}[order] + f + (" (as scored)" if (order, f) == ("file", "first met") else ""),
             collect(rows, b), "   Gulf of Mexico %+.3f on %d days" % show["M"])

print("3. THE 15 KM LIMIT on the error of an Azores position, both axes together")
for limit in (8, 10, 12, 13, 14, 15, 16, 17, 18, 20, 25, 1e9):
    d = load(limit)
    r = N.meetings(N.steps(d)[0])
    tell("none" if limit > 1e8 else "%g km" % limit, collect(r, base(pairs(d))[0]), a23(r))

print("4. ALL OF THEM TOGETHER: 2 clocks x 2 readings of 15 km x 4 filings x 2 weights x 2 units for the error = 64 readings")
tally, by, low = collections.Counter(), collections.defaultdict(collections.Counter), collections.defaultdict(list)
for axis in (False, True):
    d = load(axis=axis)
    p = pairs(d)
    for clock, r in (("lower tag number", N.meetings(N.steps(d)[0])), ("higher tag number", turned(d))):
        for f in FILING:
            b = base(p, f)[0]
            for w, u in itertools.product(("day", "step"), ("day", "meeting")):
                c = collect(r, b, weight=w, unit=u)
                v, Q, _ = N.decide(c)
                no = N.decide({y: x for y, x in c.items() if y[0] != "A"})[0]
                for key in ("clock: " + clock, "15 km: " + ("each axis" if axis else "together"), "filing: " + f, "weight: " + w, "error by " + u,
                            "Azores 2023 " + ("counts" if "A2023" in c else "does not count")):
                    by[key][v] += 1
                tally[v] += 1
                tally["without the Azores " + no] += 1
                low["lower"].append(Q[0] - Q[3])
                low["average"].append(math.tanh(Q[0]))
print("  " + ", ".join("%s %d" % x for x in sorted(tally.items())))
print("  average %+.2f to %+.2f, lower end for a new season on z %+.3f to %+.3f" % (min(low["average"]), max(low["average"]), min(low["lower"]), max(low["lower"])))
for k in sorted(by):
    print("    %-32s GENERAL %2d  UNDECIDED %2d" % (k, by[k]["GENERAL"], by[k]["UNDECIDED"]))

print("5. HOW LONG A STEP IS: median (middle half)")
for y in sorted({x["y"] for x in rows}):
    t = sorted(x["dt"] for x in rows if x["y"] == y)
    if len({x["unit"] for x in rows if x["y"] == y}) >= N.MINDAYS:
        print("  %-24s %.1f h  (%.1f to %.1f h)" % (N.SEA[y[0]] + " " + y[1:], 24 * statistics.median(t), 24 * t[len(t) // 4], 24 * t[3 * len(t) // 4]))
t = [x["dt"] for x in rows if x["y"][0] != "M" and x["y"] not in ("A2023", "B2011")]
print("  the six new seasons together  %.1f h" % (24 * statistics.median(t)))

print("6. HOW MUCH OF THE AZORES GAP CAN BE ROUGH POSITIONS")
R = [x for x in rows if x["y"] == "A2024"]
n = collections.Counter(x["unit"] for x in R)
S = [0.0] * 5
for x in R:
    w = 1 / n[x["unit"]]
    e = x["e"]
    for i, v in enumerate(((x["u"] * x["v"].conjugate()).real, abs(x["u"]) ** 2, abs(x["v"]) ** 2,
                           2 * (e[0] ** 2 + e[1] ** 2) / x["dt"] ** 2, 2 * (e[2] ** 2 + e[3] ** 2) / x["dt"] ** 2)):
        S[i] += w * v
print("  the model's own error is %.0f%% and %.0f%% of the squared movement of the two whales" % (100 * S[3] / S[1], 100 * S[4] / S[2]))
print("  agreement %+.2f; if all that error were independent and is taken out %+.2f (an upper bound)" % (S[0] / math.sqrt(S[1] * S[2]), S[0] / math.sqrt((S[1] - S[3]) * (S[2] - S[4]))))

print("7. DO TWO BAHAMAS WHALES SHARE THE ERROR OF ONE SATELLITE PASS?")
quality = {}
for r in csv.DictReader(open(FOLDER + "/" + N.FILES["bahamas"][0], encoding="latin-1")):
    if r["Species"] == "Sperm whale":
        quality[r["PTT"], N.day(r["Date"], "%m/%d/%y %H:%M")] = r["Class"]
both, rest, worst = [], [], collections.defaultdict(list)
for x in (x for x in rows if x["y"][0] == "B"):
    A, C = data[x["y"]][x["a"]], data[x["y"]][x["b"]]
    tb = [p[0] for p in C]
    end = min((p[0] for p in A), key=lambda t: abs(t - x["t"] - x["dt"]))
    k, m = tb[N.nearest(C, tb, x["t"])], tb[N.nearest(C, tb, end)]
    (both if abs(k - x["t"]) * 1440 <= 5.01 and abs(m - end) * 1440 <= 5.01 else rest).append(x)
    worst[min(quality[x["a"], x["t"]], quality[x["a"], end], quality[x["b"], k], quality[x["b"], m])].append(x)
plain = lambda R: N.agree([((x["u"] * x["v"].conjugate()).real, abs(x["u"]) ** 2, abs(x["v"]) ** 2) for x in R])
print("  both ends within 5 minutes %+.3f (%d steps), the rest %+.3f (%d steps)" % (plain(both), len(both), plain(rest), len(rest)))
print("  by the worst Argos class of the four positions: " + ", ".join("%s %+.2f (%d)" % (k, plain(R), len(R)) for k, R in sorted(worst.items())))

print("8. CLOCKS: the times of the archive read in another zone")
for name, sea, h in (("Bahamas times are local (+5 h)", "B", 5), ("Bahamas times are local (+4 h)", "B", 4), ("SWSS times are local (+6 h)", "swss", 6)):
    d = {}
    for y, W in data.items():
        hit = y[0] == sea or sea == "swss" and y in ("M2002", "M2003", "M2004", "M2005")
        d[y] = {a: [(p[0] + h / 24, *p[1:]) for p in A] if hit else A for a, A in W.items()}
    r = N.meetings(N.steps(d)[0])
    b, show = base(pairs(d))
    c = collect(r, b)
    tell(name, c)
    _, _, O = N.decide(c)
    print("      Gulf of Mexico: average %+.3f, comparison %+.3f on %d days" % (math.tanh(O[0]), *show["M"]))
