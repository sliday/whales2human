"""Do sperm whales near each other take the same course in every sea, or only where we first saw it?

  python3 -I nextsea.py counts INPUTS   structure only: no movement of two whales is compared
  python3 -I nextsea.py test   INPUTS   made-up movement on the real timetable
  python3 -I nextsea.py score  INPUTS   the score

INPUTS is a folder with the seven files named in FILES. Rules and constants are explained in plan.md.
Standard library only. Files are checked by SHA-256.
"""
import bisect, collections, csv, datetime, hashlib, itertools, math, random, statistics, sys

FILES = {
    "swss": ("swss-obis/swss.csv", "8463498e553a3a9d6b29b62afbb9a14bb80776cb5e1d0cefffe82a63ba1546d6"),
    "gps": ("irvine-gom-2011-2013/Sperm_whales_Gulf_of_Mexico_2011-2013_-_FastLoc_GPS_data.csv",
            "8ab1ac1ee55e2137ecb1766ec1c200638d42805616682495cc3273feabea9366"),
    "argos": ("irvine-gom-2011-2013/Sperm_whales_Gulf_of_Mexico_2011-2013_-_Argos_data.csv",
              "6416b92f7e8f037439281e37dbbebd6e43984f06b9e71fc37aec8a0ae91f30cf"),
    "goc": ("irvine-goc-gps/gps.csv", "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"),
    "bahamas": ("joyce-bahamas-4989990/ARGOS.csv", "99f79aa8fb7856a42cad925b8ed19aa9b901e8edef8244ef8686f1a370d7d4a3"),
    "azores": ("azores-satellite-tags-2026/SpermWhale_AllYrsTag_Predicted_6hrSSM_13Wh_v2.csv",
               "4c1b2dde527cbb4c7096b32768a83d32fecb323e09292794ea6e49e935e4bae9"),
    "tags": ("joyce-bahamas-4989990/TAGS.csv", "620f4f2f0d51eca7227277b162e09efda528013e234de950ef9223f2d0a44919"),   # sex only, checked since the review
}
SEA = {"M": "Gulf of Mexico", "C": "Gulf of California", "B": "Bahamas", "A": "Azores"}
JOINT = 3.0 / 24            # days: two positions this close in time are one moment
NEAR = 20.0                 # km between the two whales at the start of a step
LO, HI = 0.4, 1.6           # days, length of a step
VMAX, CAP = 150.0, 80.0     # km a day: beyond VMAX a wrong position, beyond CAP shortened
OTHER = 2.0                 # days: "another day" for the comparison
MINDAYS = 5                 # a season needs this many days of meetings to count as a collection
FLOOR = 0.3                 # "general" also needs an average surely above this
SEMAX = 15.0                # km, model error allowed for a position off the Azores
T975 = [0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131]


def day(text, fmt=None):
    text = text[:19].replace("T", " ")
    fmt = fmt or ("%Y-%m-%d %H:%M:%S" if len(text) > 10 else "%Y-%m-%d")
    return datetime.datetime.strptime(text, fmt).replace(tzinfo=datetime.timezone.utc).timestamp() / 86400


def load(folder, best_only=False):
    """{season: {whale: [(day, lat, lon, typical error in km, used in the made-up worlds only)]}}, season as 'M2002'"""
    path = {}
    for k, (name, sha) in FILES.items():
        path[k] = folder.rstrip("/") + "/" + name
        if hashlib.sha256(open(path[k], "rb").read()).hexdigest() != sha:
            sys.exit("not the pinned version: " + name)
    ok = ("1", "2", "3") if best_only else ("0", "1", "2", "3")
    w = collections.defaultdict(set)
    for r in csv.DictReader(open(path["swss"])):
        w["M", r["whale"]].add((day(r["time"]), float(r["lat"]), float(r["lon"]), 3.0))
    for f, sea in (("gps", "M"), ("argos", "M"), ("goc", "C")):
        for r in csv.DictReader(open(path[f])):
            if r["visible"] != "true" or r["manually-marked-outlier"] == "true" or not r["location-lat"]:
                continue
            doppler = r["sensor-type"] == "argos-doppler-shift"
            if doppler and r["argos:lc"] not in ok:
                continue
            w[sea, r["individual-local-identifier"] + " " + r["timestamp"][:4]].add(
                (day(r["timestamp"]), float(r["location-lat"]), float(r["location-long"]), 3.0 if doppler else 0.1))
    for r in csv.DictReader(open(path["bahamas"], encoding="latin-1")):
        if r["Species"] == "Sperm whale" and r["Class"] in ok:
            w["B", r["PTT"]].add((day(r["Date"], "%m/%d/%y %H:%M"), float(r["LastOfLatitude"]), float(r["LastOfLongitude"]), 3.0))
    for r in csv.DictReader(open(path["azores"])):
        e = math.hypot(float(r["x.se"]), float(r["y.se"]))
        if e <= SEMAX:
            w["A", r["id"]].add((day(r["date"]), float(r["lat"]), float(r["lon"]), e / math.sqrt(2)))
    out = collections.defaultdict(dict)
    for (sea, k), v in w.items():
        v = sorted(v)
        out[sea + str(datetime.datetime.fromtimestamp(v[0][0] * 86400, datetime.timezone.utc).year)][k] = v
    return dict(out)


def shift(a, b):
    """Way from a to b in km, east + i north."""
    p = math.pi / 180
    return complex(6371 * (b[2] - a[2]) * p * math.cos((a[1] + b[1]) / 2 * p), 6371 * (b[1] - a[1]) * p)


def cap(v):
    return v if abs(v) <= CAP else v * CAP / abs(v)


def nearest(B, tb, t):
    i, k = bisect.bisect_left(tb, t - JOINT), None
    while i < len(tb) and tb[i] <= t + JOINT:
        if k is None or abs(tb[i] - t) < abs(tb[k] - t):
            k = i
        i += 1
    return k


def steps(data, within=NEAR, beyond=0.0, lo=LO, hi=HI):
    """Every step of every pair of one season that starts beyond..within km apart. Greedy, no overlap within a pair."""
    rows, lost, joint = [], 0, 0
    for y in sorted(data):
        for a, b in itertools.combinations(sorted(data[y]), 2):
            A, B = data[y][a], data[y][b]
            tb, last = [x[0] for x in B], -1e9
            for i, p in enumerate(A):
                k = nearest(B, tb, p[0]) if p[0] >= last else None
                if k is None:
                    continue
                end = None
                for q in A[i + 1:]:
                    if q[0] - p[0] > hi:
                        break
                    if q[0] - p[0] >= lo:
                        m = nearest(B, tb, q[0])
                        if m is not None and lo <= tb[m] - tb[k] <= hi:
                            end = (q, B[m])
                            break
                if end is None:
                    continue
                last, d = end[0][0], abs(shift(p, B[k]))
                joint += 1
                if not beyond <= d <= within:
                    continue
                u, v = shift(p, end[0]) / (end[0][0] - p[0]), shift(B[k], end[1]) / (end[1][0] - B[k][0])
                if max(abs(u), abs(v)) > VMAX:
                    lost += 1
                    continue
                rows.append(dict(y=y, a=a, b=b, t=p[0], d=d, u=cap(u), v=cap(v), dt=end[0][0] - p[0],
                                 e=(p[3], end[0][3], B[k][3], end[1][3])))
    return rows, lost, joint


def meetings(rows):
    """Steps of one season at most 3 days apart that share a whale are one meeting. Unit = one day of one meeting."""
    par = list(range(len(rows)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i in range(len(rows)):
        for j in range(i):
            p, q = rows[i], rows[j]
            if p["y"] == q["y"] and abs(p["t"] - q["t"]) <= 3 and {p["a"], p["b"]} & {q["a"], q["b"]}:
                par[f(i)] = f(j)
    for i, x in enumerate(rows):
        x["unit"] = (x["y"], f(i), math.floor(x["t"]))
    return rows


def singles(data, lo=LO, hi=HI):
    """The steps of single whales, end to end."""
    out = []
    for y in data:
        for a, A in data[y].items():
            last = -1e9
            for i, p in enumerate(A):
                if p[0] < last:
                    continue
                for q in A[i + 1:]:
                    if q[0] - p[0] > hi:
                        break
                    if q[0] - p[0] >= lo:
                        v = shift(p, q) / (q[0] - p[0])
                        last = q[0]
                        if abs(v) <= VMAX:
                            out.append((y, a, p, cap(v)))
                        break
    return out


def other_day(data):
    """{sea: pairs of steps of two different whales that set out from the same place (NEAR) on another day of the season}"""
    out = collections.defaultdict(list)
    by = collections.defaultdict(list)
    for s in singles(data):
        by[s[0]].append(s)
    for y, S in by.items():
        for p, q in itertools.combinations(S, 2):
            if p[1] != q[1] and abs(p[2][0] - q[2][0]) >= OTHER and abs(p[2][1] - q[2][1]) < 0.2 and abs(shift(p[2], q[2])) <= NEAR:
                out[y[0]].append(dict(u=p[3], v=q[3], unit=(y, math.floor(p[2][0]))))
    return out


def agree(sums):
    c = sum(s[0] for s in sums)
    n = math.sqrt(sum(s[1] for s in sums) * sum(s[2] for s in sums))
    return c / n if n else 0.0


def z(r):
    return math.atanh(max(-.995, min(.995, r)))


def estimate(rows):
    """Agreement, its value on the z scale, the standard error there, number of units. Every unit weighs one."""
    n = collections.Counter(x["unit"] for x in rows)
    s = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for x in rows:
        w, t = 1 / n[x["unit"]], s[x["unit"]]
        t[0] += w * (x["u"] * x["v"].conjugate()).real
        t[1] += w * abs(x["u"]) ** 2
        t[2] += w * abs(x["v"]) ** 2
    L = list(s.values())
    k = len(L)
    if k < 2:
        return (agree(L) if L else 0.0), 0.0, 9.9, k
    r, tot = agree(L), [sum(c) for c in zip(*L)]
    J = []
    for t in L:
        a, b = tot[1] - t[1], tot[2] - t[2]
        J.append(z((tot[0] - t[0]) / math.sqrt(a * b)) if a > 0 and b > 0 else 0.0)
    m = sum(J) / k
    se = math.sqrt((k - 1) / k * sum((j - m) ** 2 for j in J))
    return r, z(r), max(se, 1 / math.sqrt(2 * k)), k


def pool(est):
    """Random effects over collections. est = [(z, se)]. Paule-Mandel spread, Hartung-Knapp error.
    Returns mean, its half-width, spread tau, half-width for a new collection (t with k-2)."""
    k = len(est)

    def at(t2):
        w = [1 / (s * s + t2) for _, s in est]
        m = sum(a * x for a, (x, _) in zip(w, est)) / sum(w)
        return w, m, sum(a * (x - m) ** 2 for a, (x, _) in zip(w, est))
    lo, hi = 0.0, 25.0
    if at(0)[2] <= k - 1:
        t2 = 0.0
    else:
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if at(mid)[2] > k - 1 else (lo, mid)
        t2 = (lo + hi) / 2
    w, m, q = at(t2)
    v = max(1.0, q / (k - 1)) / sum(w)
    return m, T975[k - 1] * math.sqrt(v), math.sqrt(t2), T975[k - 2] * math.sqrt(t2 + v)


def collect(rows, base):
    """{season: (r, z above the comparison, se, units)} for seasons with MINDAYS units"""
    by = collections.defaultdict(list)
    for x in rows:
        by[x["y"]].append(x)
    out = {}
    for y, R in sorted(by.items()):
        r, zz, se, k = estimate(R)
        if k >= MINDAYS:
            b, bs = base.get(y[0], (0.0, 0.0))
            out[y] = (r, zz - b, math.hypot(se, bs), k)
    return out


def comparison(data):
    """{sea: (z, se)} of the same place on another day. Fewer than 20 units: counted as 0."""
    out, show = {}, {}
    for sea, R in other_day(data).items():
        r, zz, se, k = estimate(R)
        show[sea] = (r, len(R), k)
        if k >= 20:
            out[sea] = (zz, se)
    return out, show


def decide(col):
    """The frozen rule, on the seasons outside the Gulf of Mexico."""
    new = [(c[1], c[2]) for y, c in col.items() if y[0] != "M"]
    old = [(c[1], c[2]) for y, c in col.items() if y[0] == "M"]
    if len(new) < 4 or len(old) < 2:
        return "TOO FEW", None, None
    N, O = pool(new), pool(old)
    if N[0] - N[3] > 0 and math.tanh(N[0] - N[1]) > FLOOR:
        v = "GENERAL"
    elif math.tanh(N[0] + N[1]) < math.tanh(O[0]) / 2:
        v = "ONLY HERE"
    else:
        v = "UNDECIDED"
    return v, N, O


def back(P):
    m, h, tau, p = P
    f = lambda x: "%+.2f" % math.tanh(x)
    return "average %s (%s to %s), spread %.2f on the z scale, a new season %s to %s" % (
        f(m), f(m - h), f(m + h), tau, f(m - p), f(m + p))


# ---------------------------------------------------------------- made-up worlds
def g(rng, s=1.0):
    return complex(rng.gauss(0, s), rng.gauss(0, s))


SPEED = 35.0    # km a day on each axis, gives a median near 41 km a day, as single whales have


def scaffold(rows, rng, share, old_share=None, spread=0.0, err=1.0, common=0.0):
    """Real steps (pairs, days, position errors), made-up movement. share = part of the movement a meeting has in common."""
    out, c, G, E = [], {}, {}, {}
    for x in rows:
        y, m = x["y"], x["unit"][1]
        base = share.get(y[0], 0.0) if isinstance(share, dict) else old_share if old_share is not None and y[0] == "M" else share
        if y not in c:
            c[y] = z(base) + rng.gauss(0, spread) if base else 0.0
        if (y, m) not in c:
            c[y, m] = max(0.0, math.tanh(c[y] + rng.gauss(0, spread / 2))) if base else 0.0
        s, k = c[y, m], x["unit"][2]
        gg = G.setdefault((y, m, k), g(rng))
        v = []
        for w, e in ((x["a"], x["e"][:2]), (x["b"], x["e"][2:])):
            o = E.setdefault((y, w, k), g(rng))
            v.append(SPEED * (math.sqrt(s) * gg + math.sqrt(1 - s) * o) + err * (g(rng, e[1]) - g(rng, e[0])) / x["dt"])
        if common:
            q = (g(rng, common) - g(rng, common)) / x["dt"]
            v = [i + q for i in v]
        out.append(dict(x, u=cap(v[0]), v=cap(v[1])))
    return out


def tracks(data, rng, keep=0.0, pull=0.0, drift=0.0):
    """Whales that ignore each other: true first position and true times, own made-up course.
    keep = likeness of a whale's course from day to day, pull = share of the way home made up each day,
    drift = km a day that all whales of a season share."""
    out = {}
    for y, W in data.items():
        D = drift * g(rng) / math.sqrt(2)
        la = statistics.mean(v[0][1] for v in W.values())
        lo = statistics.mean(v[0][2] for v in W.values())
        out[y] = {}
        for a, A in W.items():
            pos, vel, t0, T = 0j, g(rng), A[0][0], []
            home = shift(A[0], (0, la, lo))
            for t, _, _, e in A:
                dt = t - t0
                while dt > 0:
                    h = min(dt, 0.25)
                    k = keep ** h if keep else 0.0
                    vel = k * vel + math.sqrt(1 - k * k) * g(rng) if keep else g(rng) / math.sqrt(h)
                    pos += h * (SPEED * vel + D + pull * (home - pos))
                    dt -= h
                t0 = t
                p = pos + g(rng, e)
                T.append((t, A[0][1] + p.imag / 111.2, A[0][2] + p.real / 111.2 / math.cos(math.radians(A[0][1])), e))
            out[y][a] = T
    return out


def world(kind, data, rows, rng):
    if kind[0] == "S":
        r = scaffold(rows, rng, **kind[1])
        return collect(r, {})
    new = {y: d for y, d in data.items() if y[0] != "M"}
    fake = tracks(new, rng, **kind[1])
    r, _, _ = steps(fake)
    col = collect(meetings(r), comparison(fake)[0])
    old = scaffold([x for x in rows if x["y"][0] == "M"], rng, 0.0, 0.8, 0.2)
    col.update(collect(old, {}))
    return col


WORLDS = [
    ("alike everywhere at 0.8, no spread", ("S", dict(share=.8))),
    ("alike everywhere at 0.8, seasons differ by 0.2", ("S", dict(share=.8, spread=.2))),
    ("alike everywhere at 0.8, seasons differ by 0.4", ("S", dict(share=.8, spread=.4))),
    ("alike everywhere at 0.5, seasons differ by 0.2", ("S", dict(share=.5, spread=.2))),
    ("0.8 in the Gulf of Mexico, 0.4 elsewhere, 0.2", ("S", dict(share=.4, old_share=.8, spread=.2))),
    ("0.8 in the Gulf of Mexico, nothing elsewhere", ("S", dict(share=0.0, old_share=.8, spread=.2))),
    ("0.8 in both gulfs, nothing off the Bahamas and the Azores", ("S", dict(share=dict(M=.8, C=.8), spread=.2))),
    ("0.8 in the Gulf of Mexico, nothing elsewhere, both positions share an error of 8 km", ("S", dict(share=0.0, old_share=.8, spread=.2, common=8.0))),
    ("whole tracks: each whale ignores the others", ("T", dict())),
    ("whole tracks: the same, each keeps its course (0.6)", ("T", dict(keep=.6))),
    ("whole tracks: the same, all share a drift of 20 km a day", ("T", dict(drift=20.0))),
    ("whole tracks: the same, all are pulled home (0.3 a day)", ("T", dict(pull=.3))),
    ("whole tracks: pulled home, drift, each keeps its course", ("T", dict(pull=.3, drift=20.0, keep=.6))),
]


def test(data, rows, n):
    print("%d worlds each. Average and range for a new season are of the seasons outside the Gulf of Mexico." % n)
    print("covered = share of worlds in which one more season drawn from the same world has its true value inside the range")
    for name, kind in WORLDS:
        rng, c, avg, low, cov, tot, few = random.Random(1), collections.Counter(), [], [], 0, 0, 0
        for _ in range(n):
            v, N, _ = decide(world(kind, data, rows, rng))
            c[v] += 1
            if N:
                avg.append(math.tanh(N[0]))
                low.append(math.tanh(N[0] - N[3]))
                if kind[0] == "S" and kind[1]["share"] and not isinstance(kind[1]["share"], dict):
                    s = kind[1].get("spread", 0.0)
                    true = z(kind[1]["share"]) + rng.gauss(0, s)
                    cov += abs(true - N[0]) <= N[3]
                    tot += 1
        print("%-76s GENERAL %3.0f%%  ONLY HERE %3.0f%%  UNDECIDED %3.0f%%  TOO FEW %3.0f%%  average %+.2f  lower end %+.2f%s" % (
            name, *(100 * c[k] / n for k in ("GENERAL", "ONLY HERE", "UNDECIDED", "TOO FEW")),
            statistics.mean(avg) if avg else 0, statistics.mean(low) if low else 0, "  covered %.0f%%" % (100 * cov / tot) if tot else ""), flush=True)


def counts(data, rows, lost, joint):
    print("season  whales  near steps  pairs  meetings  days of meetings  counts as a collection")
    for y in sorted(data):
        R = [x for x in rows if x["y"] == y]
        u = {x["unit"] for x in R}
        print("%s %4d %8d %8d %8d %8d       %s" % (SEA[y[0]] + " " + y[1:], len(data[y]), len(R), len({(x["a"], x["b"]) for x in R}),
                                                  len({k[1] for k in u}), len(u), "yes" if len(u) >= MINDAYS else "no"))
    print("steps of all pairs that report together: %d, of them within %g km: %d, dropped for speed: %d" % (joint, NEAR, len(rows), lost))
    for sea, R in sorted(other_day(data).items()):
        print("same place on another day, %s: %d pairs of steps, %d days" % (SEA[sea], len(R), len({x["unit"] for x in R})))


# ---------------------------------------------------------------- the score
def line(name, c):
    r, zz, se, k = c
    print("%-46s same time %+.2f   beyond the comparison %+.2f (%+.2f to %+.2f)   %d days" % (
        name, r, math.tanh(zz), math.tanh(zz - 1.96 * se), math.tanh(zz + 1.96 * se), k))


def summary(name, col, base=None):
    v, N, O = decide(col)
    print("%-46s %s" % (name, v + (": outside the Gulf of Mexico " + back(N) if N else "")))


def lagged(data, rows, lag):
    """The first whale's movement against the other's own step that starts nearest to `lag` days later."""
    S = collections.defaultdict(list)
    for y, a, p, v in singles(data):
        S[y, a].append((p[0], v))
    out = []
    for x in rows:
        c = [(abs(t - x["t"] - lag), v) for t, v in S[x["y"], x["b"]] if abs(t - x["t"] - lag) <= .3]
        if c:
            out.append(dict(x, v=min(c, key=lambda i: i[0])[1]))
    return out


def full(data, **k):
    r, _, _ = steps(data, **k)
    return collect(meetings(r), comparison(data)[0])


def score(data, folder):
    rows, lost, joint = steps(data)
    meetings(rows)
    base, show = comparison(data)
    print("same place on another day (the comparison)")
    for s in sorted(show):
        print("  %-20s %+.2f   %d pairs of steps, %d days%s" % (SEA[s], show[s][0], show[s][1], show[s][2], "" if s in base else ", too few, counted as 0"))
    col = collect(rows, base)
    print("\nby season")
    for y, c in col.items():
        line("  " + SEA[y[0]] + " " + y[1:], c)
    v, N, O = decide(col)
    print("\nVERDICT", v)
    print("outside the Gulf of Mexico, %d seasons: %s" % (sum(y[0] != "M" for y in col), back(N)))
    print("Gulf of Mexico, where the day-long rule was first used, %d seasons: %s" % (sum(y[0] == "M" for y in col), back(O)))
    print("all %d seasons: %s" % (len(col), back(pool([(c[1], c[2]) for c in col.values()]))))
    print("\neach season against the range that the other seasons give for it")
    for y, c in col.items():
        P = pool([(d[1], d[2]) for k, d in col.items() if k != y])
        h = math.sqrt(P[3] ** 2 + (T975[max(1, len(col) - 3)] * c[2]) ** 2)
        print("  %-24s %+.2f   expected %+.2f to %+.2f   %s" % (SEA[y[0]] + " " + y[1:], math.tanh(c[1]), math.tanh(P[0] - h), math.tanh(P[0] + h), "inside" if abs(c[1] - P[0]) <= h else "OUTSIDE"))
    print("\nplanned variants, none decides")
    summary("without the Gulf of California", {y: c for y, c in col.items() if y[0] != "C"})
    for sea in "BA":
        summary("without the " + SEA[sea], {y: c for y, c in col.items() if y[0] != sea})
    src = lambda y: "M old" if y in ("M2002", "M2003", "M2004", "M2005") else "M new" if y[0] == "M" else y[0] + " all"
    five = collect([dict(x, y=src(x["y"])) for x in rows], base)
    print("by archive instead of by season")
    for y, c in five.items():
        line("  " + SEA[y[0]] + " " + y[2:], c)
    print("  five archives: " + back(pool([(c[1], c[2]) for c in five.values()])))
    summary("within 10 km at the start", full(data, within=10.0))
    summary("steps of 0.8 to 1.3 days", full(data, lo=.8, hi=1.3))
    summary("steps of 0.4 to 0.8 days", full(data, lo=.4, hi=.8))
    summary("without the coarsest satellite positions", full(load(folder, True)))
    back_in_time = {y: {a: sorted((-t, p, q, e) for t, p, q, e in A) for a, A in W.items()} for y, W in data.items()}
    summary("time backwards: near at the end of the step", full(back_in_time))
    one = lambda R: [dict(x, u=x["u"] / (abs(x["u"]) or 1), v=x["v"] / (abs(x["v"]) or 1)) for x in R]
    b1 = {s: estimate(one(R)) for s, R in other_day(data).items()}
    summary("direction only, speed ignored", collect(one(rows), {s: (e[1], e[2]) for s, e in b1.items() if e[3] >= 20}))
    print("the same whales a day apart (all seasons, days of meetings weighted alike)")
    for lag in (-1, 0, 1):
        R = lagged(data, rows, lag)
        for nm, sel in (("Gulf of Mexico", lambda y: y[0] == "M"), ("elsewhere", lambda y: y[0] != "M")):
            line("  other whale %+d day, %s" % (lag, nm), estimate([x for x in R if sel(x["y"])]))
    print("by distance at the start, all days weighted alike, nothing taken away")
    for l, h in ((0, 5), (5, 10), (10, 20), (20, 40), (40, 80), (80, 160)):
        R = meetings(steps(data, within=h, beyond=l)[0])
        for nm, sel in (("Gulf of Mexico", lambda y: y[0] == "M"), ("elsewhere", lambda y: y[0] != "M")):
            Q = [x for x in R if sel(x["y"])]
            if len({x["unit"] for x in Q}) >= MINDAYS:
                line("  %d to %d km, %s" % (l, h, nm), estimate(Q))
    sex = {r["PTT"]: r["Sex"] for r in csv.DictReader(open(folder.rstrip("/") + "/joyce-bahamas-4989990/TAGS.csv", encoding="latin-1"))}
    print("Bahamas by the archive's sex of the two whales")
    for k in ("MM", "FF", "FM"):
        Q = [x for x in rows if x["y"][0] == "B" and "".join(sorted(sex[x["a"]] + sex[x["b"]])) == k]
        if Q:
            line("  %s, %d pairs" % (k, len({(x["a"], x["b"]) for x in Q})), estimate(Q))
    print("every meeting: season, day of the year, days, steps, pairs, mean distance at the start, agreement at the same time")
    by = collections.defaultdict(list)
    for x in rows:
        by[x["y"], x["unit"][1]].append(x)
    for (y, m), R in sorted(by.items(), key=lambda k: (k[0][0], min(x["t"] for x in k[1]))):
        first = datetime.datetime.fromtimestamp(min(x["t"] for x in R) * 86400, datetime.timezone.utc)
        print("  %s %s %2d %3d %2d %3.0f km %+.2f" % (SEA[y[0]], first.date(), len({x["unit"] for x in R}), len(R), len({(x["a"], x["b"]) for x in R}),
                                                 statistics.mean(x["d"] for x in R), estimate(R)[0]))


if __name__ == "__main__":
    mode, folder = sys.argv[1], sys.argv[2]
    data = load(folder)
    rows, lost, joint = steps(data)
    meetings(rows)
    if mode == "counts":
        counts(data, rows, lost, joint)
    elif mode == "test":
        for x in rows:          # the real movement is not used in the made-up worlds
            x["u"] = x["v"] = 0j
        test(data, rows, int(sys.argv[3]) if len(sys.argv) > 3 else 200)
    elif mode == "rehearse":    # the whole score on made-up tracks
        score(tracks(data, random.Random(2), pull=.3), folder)
    elif mode == "score":
        score(data, folder)
