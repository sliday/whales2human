"""Do two sperm whales that merely pass near each other swim alike, as companions do?

  python3 -I passing.py counts swss.csv GPS.csv ARGOS.csv   structure only, joint movement stays hidden
  python3 -I passing.py test   swss.csv GPS.csv ARGOS.csv   made-up movement on the real timetable
  python3 -I passing.py score  swss.csv GPS.csv ARGOS.csv   the score

Rules and constants are explained in plan.md. Standard library only. Files are checked by SHA-256.
"""
import bisect, collections, csv, datetime, hashlib, itertools, math, random, sys

SHA = ("8463498e553a3a9d6b29b62afbb9a14bb80776cb5e1d0cefffe82a63ba1546d6",
       "8ab1ac1ee55e2137ecb1766ec1c200638d42805616682495cc3273feabea9366",
       "6416b92f7e8f037439281e37dbbebd6e43984f06b9e71fc37aec8a0ae91f30cf")
JOINT = 2.5 / 24                        # days, two positions count as one moment
NEAR, FAR, PAST = 20.0, 40.0, 30.0      # km, km, days
BANDS = ((0, 5), (5, 10), (10, 1e9))    # km, for matching the distances of the two classes
VMAX, CAP = 150.0, 80.0                 # km a day: beyond VMAX a wrong position, beyond CAP shortened
FLOOR = 0.3                             # companions have to agree at least this much, or there is nothing to explain
LINK = 5.0                              # days, a third whale that ties two whales together


def day(text):
    return datetime.datetime.strptime(text[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S").replace(
        tzinfo=datetime.timezone.utc).timestamp() / 86400


def load(swss, gps, argos):
    """{season: {whale: sorted [(day, lat, lon, typical error in km, used in the made-up worlds only)]}}"""
    for path, sha in zip((swss, gps, argos), SHA):
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != sha:
            sys.exit("not the pinned version: " + path.split("/")[-1])
    w = collections.defaultdict(set)
    for r in csv.DictReader(open(swss)):
        w[r["whale"]].add((day(r["time"]), float(r["lat"]), float(r["lon"]), 3.0))
    for path in (gps, argos):
        for r in csv.DictReader(open(path)):
            if r["visible"] != "true" or r["manually-marked-outlier"] == "true" or not r["location-lat"]:
                continue
            doppler = r["sensor-type"] == "argos-doppler-shift"
            if doppler and r["argos:lc"] not in ("0", "1", "2", "3"):
                continue
            w[r["individual-local-identifier"] + " " + r["timestamp"][:4]].add(
                (day(r["timestamp"]), float(r["location-lat"]), float(r["location-long"]), 2.0 if doppler else 0.1))
    out = collections.defaultdict(dict)
    for k, v in w.items():
        v = sorted(v)
        out[datetime.datetime.fromtimestamp(v[0][0] * 86400, datetime.timezone.utc).year][k] = v
    return out


def mirror(data):
    """The same tracks with time running backwards."""
    return {y: {k: sorted((-t, a, o, e) for t, a, o, e in v) for k, v in d.items()} for y, d in data.items()}


def shift(a, b):
    """Way from a to b in km, east + i north."""
    p = math.pi / 180
    return complex(6371 * (b[2] - a[2]) * p * math.cos((a[1] + b[1]) / 2 * p), 6371 * (b[1] - a[1]) * p)


def near(B, tb, t):
    i, k = bisect.bisect_left(tb, t - JOINT), None
    while i < len(tb) and tb[i] <= t + JOINT:
        if k is None or abs(tb[i] - t) < abs(tb[k] - t):
            k = i
        i += 1
    return k


def joint_days(A, B, tb):
    best = {}
    for a in A:
        i = near(B, tb, a[0])
        if i is not None:
            d, k = abs(tb[i] - a[0]), math.floor(a[0])
            if k not in best or d < best[k][0]:
                best[k] = (d, a[0], abs(shift(a, B[i])))
    return [best[k][1:] for k in sorted(best)]


def steps(data, within=NEAR, lo=0.4, hi=1.6, beyond=0.0):
    """All steps of all pairs that start `beyond` to `within` km apart, with their class.
    The class uses joint days more than a day before the step and nothing later."""
    rows, lost = [], 0
    for y in sorted(data):
        for a, b in itertools.combinations(sorted(data[y]), 2):
            A, B = data[y][a], data[y][b]
            tb = [x[0] for x in B]
            jd, last = joint_days(A, B, tb), -1e9
            for i, p in enumerate(A):
                k = near(B, tb, p[0]) if p[0] >= last else None
                if k is None:
                    continue
                end = None
                for q in A[i + 1:]:
                    if q[0] - p[0] > hi:
                        break
                    if q[0] - p[0] >= lo:
                        m = near(B, tb, q[0])
                        if m is not None and lo <= tb[m] - tb[k] <= hi:
                            end = (q, B[m])
                            break
                if end is None:
                    continue
                last, d = end[0][0], abs(shift(p, B[k]))
                if not beyond <= d <= within:
                    continue
                if max(abs(shift(p, end[0])) / (end[0][0] - p[0]), abs(shift(B[k], end[1])) / (end[1][0] - B[k][0])) > VMAX:
                    lost += 1
                    continue
                past = [x for t, x in jd if p[0] - PAST <= t < p[0] - 1]
                f = sum(x <= NEAR for x in past) / len(past) if past else 0
                c = "no past" if not past else "companions" if f >= .5 else \
                    "strangers" if f <= .25 and max(past) > FAR else "between"
                rows.append(dict(y=y, a=a, b=b, p=p, q=end[0], r=B[k], s=end[1], d=d, c=c,
                                 band=next(n for n, (l, h) in enumerate(BANDS) if l <= d < h)))
    # two strangers tied through a third whale in the days before are no strangers
    comp = [x for x in rows if x["c"] == "companions"]
    for x in rows:
        if x["c"] == "strangers":
            f = groups(comp, x["y"], x["p"][0])
            if f(x["a"]) == f(x["b"]):
                x["c"] = "tied"
    return rows, lost


def groups(comp, y, t):
    """Name of the group of a whale: companions, and companions of companions, in the LINK days up to t."""
    par = {}

    def f(i):
        par.setdefault(i, i)
        while par[i] != i:
            i = par[i]
        return i
    for x in comp:
        if x["y"] == y and 0 <= t - x["p"][0] <= LINK:
            par[f(x["a"])] = f(x["b"])
    return f


def meet(rows, c):
    """Steps of one class with their meeting: same season, at most 3 days apart,
    and a whale in common or, for strangers, whales that are companions in that season."""
    r = [x for x in rows if x["c"] == c]
    par = list(range(len(r)))
    comp = {(x["y"], frozenset((x["a"], x["b"]))) for x in rows if x["c"] == "companions"}

    def f(i):
        while par[i] != i:
            i = par[i]
        return i
    for i in range(len(r)):
        for j in range(i):
            if r[i]["y"] == r[j]["y"] and abs(r[i]["p"][0] - r[j]["p"][0]) <= 3:
                u, v = {r[i]["a"], r[i]["b"]}, {r[j]["a"], r[j]["b"]}
                if u & v or c == "strangers" and any((r[i]["y"], frozenset((g, h))) in comp for g in u for h in v):
                    par[f(i)] = f(j)
    for i, x in enumerate(r):
        x["m"] = f(i)
        x["unit"] = (x["m"], math.floor(x["p"][0]))
    return r


def weigh(S, C):
    """Every day of a meeting counts one. Companions get the distances of the strangers."""
    n = collections.Counter(x["unit"] for x in S)
    share = collections.Counter()
    for x in S:
        x["w"] = 1 / n[x["unit"]]
        share[x["band"]] += x["w"]
    n = collections.Counter((x["unit"], x["band"]) for x in C)
    have = collections.Counter()
    for x in C:
        x["w"] = 1 / n[x["unit"], x["band"]]
        have[x["band"]] += x["w"]
    for x in C:
        x["w"] *= share[x["band"]] / have[x["band"]]


def cap(v):
    return v if abs(v) <= CAP else v * CAP / abs(v)


def real(rows):
    for x in rows:
        x["u"] = cap(shift(x["p"], x["q"]) / (x["q"][0] - x["p"][0]))
        x["v"] = cap(shift(x["r"], x["s"]) / (x["s"][0] - x["r"][0]))


def sums(rows):
    g = {}
    for x in rows:
        k = g.setdefault(x["unit"], [0, 0, 0, 0])
        z = x["w"] * x["u"] * x["v"].conjugate()
        k[0] += z.real
        k[1] += x["w"] * abs(x["u"]) ** 2
        k[2] += x["w"] * abs(x["v"]) ** 2
        k[3] += z.imag
    return list(g.values())


def agree(g):
    """Agreement of two movements, -1 to 1: correlation of vectors."""
    a, b, c = (sum(x[i] for x in g) for i in range(3))
    return a / math.sqrt(b * c) if b * c else 0.0


def decide(S, C, rng, draws):
    gs, gc = sums(S), sums(C)
    s, c = agree(gs), agree(gc)
    big = collections.Counter(x["m"] for x in S)
    big = max(sorted(big), key=lambda m: len({x["unit"] for x in S if x["m"] == m}))
    rest = agree(sums([x for x in S if x["m"] != big]))
    b = [(agree(rng.choices(gs, k=len(gs))), agree(rng.choices(gc, k=len(gc)))) for _ in range(draws)]

    def ci(f):
        v = sorted(f(*x) for x in b)
        return v[int(.025 * draws)], v[int(.975 * draws) - 1]
    cs, cc, cd, ch = ci(lambda s, c: s), ci(lambda s, c: c), ci(lambda s, c: c - s), ci(lambda s, c: s - c / 2)
    if cc[0] <= 0 or c < FLOOR:
        v = "NOTHING TO EXPLAIN"
    elif cd[0] > 0 and s <= c / 2 and rest <= c / 2:
        v = "COMPANY"
    elif ch[0] > 0 and rest > c / 2:
        v = "PLACE"
    else:
        v = "UNDECIDED"
    return dict(verdict=v, strangers=s, companions=c, rest=rest, cs=cs, cc=cc, cd=cd, ch=ch)


# ---------------------------------------------------------------- made-up worlds

def world(rng, S, C, place=0.0, company=0.0, own=0.05, shared=0.0, mislabel=0.0):
    """New movement for every step. Dates, distances, pairs and classes stay the real ones.
    place: part common to all whales of the season that day. company: part common to a group."""
    P, G, O = {}, {}, {}

    def z():
        return complex(rng.gauss(0, 1), rng.gauss(0, 1))

    def ar(D, k, d, rho):
        if (k, d) not in D:
            D[k, d] = rho * D[k, d - 1] + math.sqrt(1 - rho * rho) * z() if (k, d - 1) in D else z()
        return D[k, d]
    for x in sorted(S + C, key=lambda x: x["p"][0]):
        gb = x["ga"] if x["c"] == "strangers" and mislabel and rng.random() < mislabel else x["gb"]
        e = (z() - z()) * shared
        for o, w, g, i, j in (("u", "a", x["ga"], "p", "q"), ("v", "b", gb, "r", "s")):
            p, q = x[i], x[j]
            d = math.floor((p[0] + q[0]) / 2)
            v = 30 * (math.sqrt(place) * ar(P, x["y"], d, .5) + math.sqrt(company) * ar(G, (x["y"], g), d, .3)
                      + math.sqrt(1 - place - company) * ar(O, (x["y"], x[w]), d, own))
            x[o] = cap(v + (z() * q[3] - z() * p[3] + e) / (q[0] - p[0]))


WORLDS = (("no link at all", {}),
          ("no link, each whale keeps its own course for days", dict(own=.6)),
          ("place only, 0.7", dict(place=.7)), ("place only, 0.5", dict(place=.5)), ("place only, 0.3", dict(place=.3)),
          ("company only, 0.7", dict(company=.7)), ("company only, 0.5", dict(company=.5)), ("company only, 0.3", dict(company=.3)),
          ("half place, half company, 0.35 each", dict(place=.35, company=.35)),
          ("ARTEFACT company 0.7, a third of the strangers are companions", dict(company=.7, mislabel=.33)),
          ("ARTEFACT no link, both fixes share an error of 8 km", dict(shared=8.0)),
          ("ARTEFACT company 0.7, both fixes share an error of 8 km", dict(company=.7, shared=8.0)))


def free_tracks(rng, data, own):
    """Whole tracks of whales that ignore each other, reported at the real times. Each keeps its own course
    (own = likeness from day to day) and is pulled to the middle of its season's whales, so strongly that
    many come near each other by accident. Classes and distances are then found afresh."""
    out = {}
    for y, d in data.items():
        first = [v[0] for v in d.values()]
        la, lo = sum(p[1] for p in first) / len(first), sum(p[2] for p in first) / len(first)
        out[y] = {}
        for k, v in d.items():
            t0, t1 = math.floor(v[0][0]), math.ceil(v[-1][0]) + 1
            c, pos = complex(rng.gauss(0, 1), rng.gauss(0, 1)), complex((v[0][2] - lo) * 97, (v[0][1] - la) * 111) * .2
            place = [pos]
            for _ in range(t0, t1):
                pos += 20 * c - .5 * pos
                place.append(pos)
                c = own * c + math.sqrt(1 - own * own) * complex(rng.gauss(0, 1), rng.gauss(0, 1))
            w = []
            for t, _, _, e in v:
                i = int(t - t0)
                q = place[i] + (t - t0 - i) * (place[i + 1] - place[i]) + e * complex(rng.gauss(0, 1), rng.gauss(0, 1))
                w.append((t, la + q.imag / 111, lo + q.real / 97, e))
            out[y][k] = w
    return out


def prepare(data, **k):
    R, lost = steps(data, **k)
    S, C = meet(R, "strangers"), meet(R, "companions")
    if S and C:
        weigh(S, C)
    return R, S, C, lost


def line(name, S, C, rng, draws):
    real(S + C)
    d = decide(S, C, rng, draws)
    print("%-44s strangers %+.2f (%+.2f to %+.2f) %2d days  companions %+.2f (%+.2f to %+.2f) %3d days  difference %+.2f (%+.2f to %+.2f)  %s" % (
        name, d["strangers"], *d["cs"], len({x["unit"] for x in S}), d["companions"], *d["cc"], len({x["unit"] for x in C}),
        d["companions"] - d["strangers"], *d["cd"], d["verdict"]), flush=True)
    return d


def main():
    mode, data = sys.argv[1], load(*sys.argv[2:5])
    R, S, C, lost = prepare(data)
    if mode == "counts":
        print("whales", {y: len(d) for y, d in sorted(data.items())})
        print("steps that start within %d km, by class" % NEAR, dict(collections.Counter(x["c"] for x in R)), "; dropped for speed", lost)
        for n, r in (("strangers", S), ("companions", C)):
            m = collections.defaultdict(set)
            for x in r:
                m[x["m"], x["y"]].add(x["unit"])
            print(n, "steps", len(r), "pairs", len({(x["y"], x["a"], x["b"]) for x in r}), "meetings", len(m), "days of meetings", len({x["unit"] for x in r}),
                  "steps 0-5, 5-10, 10-20 km", [sum(x["band"] == b for x in r) for b in range(3)],
                  "meetings by season", dict(sorted(collections.Counter(k[1] for k in m).items())), "days of the longest", sorted(map(len, m.values()))[-4:])
    if mode == "test":
        for x in S + C:
            f = groups(C, x["y"], x["p"][0])
            x["ga"], x["gb"] = f(x["a"]), f(x["b"])
            if x["c"] == "companions":
                x["gb"] = x["ga"]
        n = 200 if len(sys.argv) < 6 else int(sys.argv[5])
        for name, k in WORLDS:
            c, m = collections.Counter(), [0, 0]
            for seed in range(n):
                rng = random.Random(seed)
                world(rng, S, C, **k)
                d = decide(S, C, rng, 200)
                c[d["verdict"]] += 1
                m[0] += d["strangers"] / n
                m[1] += d["companions"] / n
            print("%-64s" % name, " ".join("%s %3d%%" % (v, round(100 * c[v] / n)) for v in ("COMPANY", "PLACE", "UNDECIDED", "NOTHING TO EXPLAIN")),
                  "  mean strangers %+.2f companions %+.2f" % tuple(m), flush=True)
        for own in (.05, .6):
            c, m = collections.Counter(), [0, 0, 0, 0]
            for seed in range(200):
                rng = random.Random(seed)
                _, s, q, _ = prepare(free_tracks(rng, data, own))
                if len({x["unit"] for x in s}) < 5 or len({x["unit"] for x in q}) < 5:
                    c["TOO FEW"] += 1
                    continue
                real(s + q)
                d = decide(s, q, rng, 200)
                c[d["verdict"]] += 1
                for i, x in enumerate((d["strangers"], d["companions"], len({x["unit"] for x in s}), len({x["unit"] for x in q}))):
                    m[i] += x
            k = 200 - c["TOO FEW"]
            print("whole tracks without any link, course kept %.2f from day to day" % own, dict(c),
                  " mean strangers %+.2f companions %+.2f, days %.0f and %.0f" % tuple(x / max(k, 1) for x in m), flush=True)
    if mode == "score":
        rng = random.Random(1)
        d = line("PLANNED", S, C, rng, 10000)
        print("strangers less half of companions %+.2f (%+.2f to %+.2f); strangers without the longest meeting %+.2f" % (
            d["strangers"] - d["companions"] / 2, *d["ch"], d["rest"]))
        g = sums(S)
        o = sum(x[0] for x in g)
        hit = 0
        for _ in range(9999):
            t = 0
            for x in g:
                h = rng.random() * 2 * math.pi
                t += x[0] * math.cos(h) - x[3] * math.sin(h)
            hit += t >= o
        print("strangers against courses turned at random, day by day: p = %.4f" % ((hit + 1) / 10000))
        print("\nplanned variants, none decides")
        for y in sorted(data):
            q = {k: v for k, v in data.items() if k != y}
            _, s, c, _ = prepare(q)
            line("without %d" % y, s, c, rng, 2000)
        for name, k in (("start within 16 km", dict(within=16)), ("start within 25 km", dict(within=25)), ("start 20 to 40 km apart", dict(beyond=20, within=40)),
                        ("steps of 0.8 to 1.3 days", dict(lo=.8, hi=1.3)), ("steps of 0.4 to 0.8 days", dict(lo=.4, hi=.8))):
            _, s, c, _ = prepare(data, **k)
            line(name, s, c, rng, 2000)
        _, s, c, _ = prepare(mirror(data))
        line("time backwards", s, c, rng, 2000)
        _, s, c, _ = prepare(data)
        real(s + c)
        for x in s + c:
            for o in "uv":
                x[o] = x[o] / abs(x[o]) if x[o] else 0
        print("direction only: strangers %+.2f companions %+.2f" % (agree(sums(s)), agree(sums(c))))
        print("\nevery meeting of strangers: season, days, steps, pairs, mean distance at the start, agreement")
        m = collections.defaultdict(list)
        real(S)
        for x in S:
            m[x["m"]].append(x)
        for r in sorted(m.values(), key=lambda r: r[0]["p"][0]):
            print(r[0]["y"], len({x["unit"] for x in r}), len(r), len({(x["a"], x["b"]) for x in r}), "%.0f km" % (sum(x["d"] for x in r) / len(r)), "%+.2f" % agree(sums(r)))
        print("\nby distance, unmatched: strangers, companions")
        for b, n in enumerate(("0-5 km", "5-10 km", "10-20 km")):
            print(n, *("%+.2f (%d)" % (agree(sums([x for x in r if x["band"] == b])), sum(x["band"] == b for x in r)) for r in (S, C)))


if __name__ == "__main__":
    main()
