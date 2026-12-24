"""Reviewer's own count, written from the text of plan.md before passing.py was opened. Shares no code with it.

  python3 -I check.py swss.csv GPS.csv ARGOS.csv
"""
import bisect, csv, datetime as dt, math, random, sys
from collections import Counter, defaultdict

DAY, GAP, LO, HI = 86400.0, 2.5 * 3600, 0.4, 1.6


def when(s):
    return dt.datetime.fromisoformat(s[:19]).replace(tzinfo=dt.timezone.utc).timestamp()


def load(swss, gps, argos):
    pos = defaultdict(dict)
    for r in csv.DictReader(open(swss)):
        pos[r["whale"]][when(r["time"])] = (float(r["lat"]), float(r["lon"]))
    for path in (gps, argos):
        for r in csv.DictReader(open(path)):
            if r["visible"] != "true" or r["manually-marked-outlier"] == "true" or not r["location-lat"]:
                continue
            if "argos:lc" in r and r["argos:lc"] and r["argos:lc"] not in "3210":
                continue
            pos[r["individual-local-identifier"]].setdefault(when(r["timestamp"]), (float(r["location-lat"]), float(r["location-long"])))
    out = {}
    for w, p in pos.items():
        t = sorted(p)
        out[w] = (t, [p[x] for x in t])
    return out


def vec(p, q):
    return (q[1] - p[1]) * 111.195 * math.cos(math.radians((p[0] + q[0]) / 2)), (q[0] - p[0]) * 111.195


def km(p, q):
    return math.hypot(*vec(p, q))


def moments(A, B):
    """(time of A, index A, index B, time gap) for each position of A with one of B at most 2.5 h away"""
    out = []
    for i, t in enumerate(A[0]):
        k = bisect.bisect_left(B[0], t)
        near = [j for j in (k - 1, k) if 0 <= j < len(B[0])]
        if near:
            j = min(near, key=lambda j: abs(B[0][j] - t))
            if abs(B[0][j] - t) <= GAP:
                out.append((t, i, j, abs(B[0][j] - t)))
    return out


def steps_of(pair, W, swap=False, clock=True):
    a, b = pair[::-1] if swap else pair
    A, B = W[a], W[b]
    M = moments(A, B)
    joint = {}
    for t, i, j, g in M:
        d = int(t // DAY)
        if d not in joint or g < joint[d][0]:
            joint[d] = (g, km(A[1][i], B[1][j]), t)
    out, n = [], 0
    while n < len(M):
        t, i, j, _ = M[n]
        for m in range(n + 1, len(M)):
            t2, i2, j2, _ = M[m]
            if t2 - t > HI * DAY:
                m = None
                break
            if LO * DAY <= t2 - t and LO * DAY <= B[0][j2] - B[0][j] <= HI * DAY:
                break
        else:
            m = None
        if m is None:
            n += 1
            continue
        da, db = (t2 - t) / DAY, (B[0][j2] - B[0][j]) / DAY
        u = [x / da for x in vec(A[1][i], A[1][i2])]
        v = [x / db for x in vec(B[1][j], B[1][j2])]
        day = int(t // DAY)
        if clock:   # "1 day before" counted by the clock from the joint moment to the step
            past = [x[1] for x in joint.values() if 30 * DAY >= t - x[2] > DAY]
        else:       # counted in calendar days
            past = [joint[d][1] for d in range(day - 30, day) if d in joint]
        out.append(dict(pair=pair, t=t, day=day, d0=km(A[1][i], B[1][j]), d1=km(A[1][i2], B[1][j2]), u=u, v=v, past=past, len=da))
        n = m
    return out


def classify(S):
    dropped = 0
    keep = []
    for s in S:
        p = s["past"]
        near = sum(x <= 20 for x in p)
        s["cls"] = ("no past" if not p else "companions" if near * 2 >= len(p)
                    else "strangers" if near * 4 <= len(p) and max(p) > 40 else "between")
        if math.hypot(*s["u"]) > 150 or math.hypot(*s["v"]) > 150:
            dropped += s["d0"] <= 20
            continue
        for k in "uv":
            r = math.hypot(*s[k])
            if r > 80:
                s[k] = [x * 80 / r for x in s[k]]
        keep.append(s)
    comp = [s for s in keep if s["cls"] == "companions" and s["d0"] <= 20]
    for s in keep:
        if s["cls"] == "strangers":
            group = {s["pair"][0]}
            edges = [c["pair"] for c in comp if 0 <= s["t"] - c["t"] <= 5 * DAY]
            grown = True
            while grown:
                grown = False
                for x, y in edges:
                    if (x in group) != (y in group):
                        group |= {x, y}
                        grown = True
            if s["pair"][1] in group:
                s["cls"] = "tied"
    return keep, dropped


def meetings(S, year, ties=None):
    up = list(range(len(S)))

    def top(i):
        while up[i] != i:
            i = up[i]
        return i
    for i, s in enumerate(S):
        for j in range(i):
            r = S[j]
            if year[s["pair"][0]] != year[r["pair"][0]] or abs(s["t"] - r["t"]) > 3 * DAY:
                continue
            if set(s["pair"]) & set(r["pair"]) or (ties and any(tuple(sorted((x, y))) in ties for x in s["pair"] for y in r["pair"])):
                up[top(i)] = top(j)
    for i, s in enumerate(S):
        s["meet"] = top(i)


def band(s):
    return 0 if s["d0"] < 5 else 1 if s["d0"] < 10 else 2


def weigh(S, share=None):
    n = Counter((s["meet"], s["day"]) for s in S)
    for s in S:
        s["w"] = 1 / n[s["meet"], s["day"]]
    if share:
        mass = Counter()
        for s in S:
            mass[band(s)] += s["w"]
        for s in S:
            s["w"] *= share[band(s)] / mass[band(s)]


def parts(S, key):
    out = defaultdict(lambda: [0.0, 0.0, 0.0])
    for s in S:
        p = out[key(s)]
        p[0] += s["w"] * (s["u"][0] * s["v"][0] + s["u"][1] * s["v"][1])
        p[1] += s["w"] * (s["u"][0] ** 2 + s["u"][1] ** 2)
        p[2] += s["w"] * (s["v"][0] ** 2 + s["v"][1] ** 2)
    return list(out.values())


def corr(P):
    a, b, c = (sum(p[k] for p in P) for k in range(3))
    return a / math.sqrt(b * c) if b * c > 0 else 0.0


def ci(x):
    x = sorted(x)
    return "(%+.2f to %+.2f)" % (x[int(.025 * len(x))], x[int(.975 * len(x))])


def compare(St, Co, key, rng, n=10000):
    P, Q = parts(St, key), parts(Co, key)
    s = [corr(rng.choices(P, k=len(P))) for _ in range(n)]
    c = [corr(rng.choices(Q, k=len(Q))) for _ in range(n)]
    x, y = corr(P), corr(Q)
    return "strangers %+.3f %s of %d  companions %+.3f %s of %d  difference %+.3f %s  strangers less half %+.3f %s" % (
        x, ci(s), len(P), y, ci(c), len(Q), y - x, ci([b - a for a, b in zip(s, c)]), x - y / 2, ci([a - b / 2 for a, b in zip(s, c)]))


def study(W, swap=False, limit=20, lo=0, clock=True):
    year = {w: dt.datetime.fromtimestamp(p[0][0], dt.timezone.utc).year for w, p in W.items()}
    ids = sorted(W)
    S = []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if year[a] == year[b]:
                S += steps_of((a, b), W, swap, clock)
    keep, dropped = classify(S)
    near = [s for s in keep if lo <= s["d0"] <= limit]
    St = [s for s in near if s["cls"] == "strangers"]
    Co = [s for s in near if s["cls"] == "companions"]
    ties = defaultdict(int)
    for s in keep:
        if s["cls"] == "companions" and s["d0"] <= 20:
            ties[s["pair"]] += 1
    meetings(St, year, ties)
    meetings(Co, year)
    weigh(St)
    m = Counter()
    for s in St:
        m[band(s)] += s["w"]
    weigh(Co, m)
    return year, keep, dropped, near, St, Co


def tell(name, S):
    print(f"{name}: steps {len(S)}, pairs {len({s['pair'] for s in S})}, meetings {len({s['meet'] for s in S})}, days {len({(s['meet'], s['day']) for s in S})}, bands {[sum(band(s) == b for s in S) for b in range(3)]}")


if __name__ == "__main__":
    W = load(*sys.argv[1:4])
    # The plan leaves two readings open: which whale of a pair is "the first", and if "1 day before" is a clock or a calendar day.
    for swap, clock in ((False, True), (True, True), (False, False), (True, False)):
        print("--- first whale: the", "later name;" if swap else "earlier name;", "a day before by the", "clock" if clock else "calendar")
        year, keep, dropped, near, St, Co = study(W, swap, clock=clock)
        if (swap, clock) == (False, True):
            print("whales", dict(sorted(Counter(year.values()).items())))
        print("near steps", len(near), dict(Counter(s["cls"] for s in near)), "dropped for speed", dropped)
        tell("strangers", St)
        tell("companions", Co)
        rng = random.Random(7)
        print("days    ", compare(St, Co, lambda s: (s["meet"], s["day"]), rng))
        print("meetings", compare(St, Co, lambda s: s["meet"], rng))
        sizes = Counter(m for m, d in {(s["meet"], s["day"]) for s in St})
        top = sizes.most_common(1)[0][0]
        print("strangers without the longest meeting (%d days) %+.3f" % (sizes[top], corr(parts([s for s in St if s["meet"] != top], lambda s: 0))))

    # ---- Reviewer's attacks, all chosen AFTER the score. Earlier name first, day before by the clock.
    import copy
    rng = random.Random(11)
    day_of, meet_of = (lambda s: (s["meet"], s["day"])), (lambda s: s["meet"])

    def turned(S, key, n=9999):
        g = defaultdict(lambda: [0.0, 0.0])
        for s in S:
            (a, b), (c, d) = s["u"], s["v"]
            g[key(s)][0] += s["w"] * (a * c + b * d)
            g[key(s)][1] += s["w"] * (a * d - b * c)
        g = list(g.values())
        o, hit = sum(x for x, _ in g), 0
        for _ in range(n):
            t = 0
            for x, y in g:
                h = rng.random() * 2 * math.pi
                t += x * math.cos(h) + y * math.sin(h)
            hit += t >= o
        return (hit + 1) / (n + 1)

    def one(name, S):
        P, Q = parts(S, day_of), parts(S, meet_of)
        print("  %-52s %3d steps  %+.2f  by day %s p %.4f (%d)  by meeting %s p %.4f (%d)" % (
            name, len(S), corr(P), ci([corr(rng.choices(P, k=len(P))) for _ in range(4000)]), turned(S, day_of), len(P),
            ci([corr(rng.choices(Q, k=len(Q))) for _ in range(4000)]), turned(S, meet_of), len(Q)))

    year, keep, dropped, near, St, Co = study(W)
    long = Counter(m for m, d in {(s["meet"], s["day"]) for s in St}).most_common(1)[0][0]
    print("\n=== A. The planned variant 'direction only', with interval and the plan's decision rule")
    st, co = copy.deepcopy(St), copy.deepcopy(Co)
    for s in st + co:
        for k in "uv":
            r = math.hypot(*s[k])
            s[k] = [x / r for x in s[k]] if r else s[k]
    print(" ", compare(st, co, day_of, rng))
    x, y, z = corr(parts(st, meet_of)), corr(parts(co, meet_of)), corr(parts([s for s in st if s["meet"] != long], meet_of))
    print("  strangers %+.3f, half of companions %+.3f, strangers without the longest meeting %+.3f" % (x, y / 2, z))
    one("strangers, direction only", st)
    one("the same without the longest meeting (2011)", [s for s in st if s["meet"] != long])
    one("speed and direction, without 2011 (as on the page)", [s for s in St if s["meet"] != long])

    print("\n=== B. Is a shared course no sign of a tie? Share of steps with courses at most 30 / 90 degrees apart")

    def turn(s):
        (a, b), (c, d) = s["u"], s["v"]
        return abs(math.degrees(math.atan2(a * d - b * c, a * c + b * d)))
    for name, S in (("strangers", St), ("companions, same distances", Co)):
        print("  %-28s" % name, *("%.0f%%" % (100 * sum(s["w"] for s in S if turn(s) <= q) / sum(s["w"] for s in S)) for q in (30, 90)))

    print("\n=== C. Were the strangers strangers? Any day within 20 km before the step")
    hist = {}
    for a, b in {s["pair"] for s in St}:
        best = {}
        for t, i, j, g in moments(W[a], W[b]):
            d = int(t // DAY)
            if d not in best or g < best[d][0]:
                best[d] = (g, km(W[a][1][i], W[b][1][j]), t)
        hist[a, b] = [(t, k) for _, k, t in best.values()]
    month = [s for s in St if any(x <= 20 for x in s["past"])]
    print("  within 20 km on a day of the past month: %d of %d steps" % (len(month), len(St)))
    start = {}
    for s in sorted(St, key=lambda s: s["t"]):
        start.setdefault(s["pair"], s["t"])
    met = {p for p, t0 in start.items() if any(k <= 20 and t0 - t > DAY for t, k in hist[p])}
    print("  pairs already within 20 km on a day before their first step as strangers, at any time: %d of %d" % (len(met), len(start)))
    unit = {"2505" + x for x in ("655", "669", "670", "701", "709", "719", "720")}   # MMS 2008-006, section 4.5: social unit "A" with 2505655
    A = [s for s in St if set(s["pair"]) <= unit]
    print("  steps between whales the SWSS report puts together for 46 days in 2002 (unit A and 2505655):", len(A), "of", len(St), sorted({s["pair"] for s in A}))
    one("strangers without those", [s for s in St if s not in A])
    one("pairs not seen near before, without those", [s for s in St if s not in A and s["pair"] not in met])
    one("the same without 2011", [s for s in St if s not in A and s["pair"] not in met and s["meet"] != long])

    print("\n=== D. 20 to 40 km apart: who are 'whales that are not companions'?")
    comp = [s for s in near if s["cls"] == "companions"]
    mid = [s for s in keep if 20 < s["d0"] <= 40 and s["cls"] not in ("companions", "no past")]
    n = Counter((year[s["pair"][0]], s["day"]) for s in mid)
    for s in mid:
        s["meet"] = (year[s["pair"][0]], s["day"] // 7)     # blocks of a week, as in attack.py
    for name, S in (("all, as on the page", mid), ("strangers by the plan", [s for s in mid if s["cls"] == "strangers"]),
                    ("strangers without 2011", [s for s in mid if s["cls"] == "strangers" and year[s["pair"][0]] != 2011]),
                    ("in between: near on 25 to 50% of the past days", [s for s in mid if s["cls"] == "between"])):
        n = Counter(s["day"] for s in S)
        for s in S:
            s["w"] = 1 / n[s["day"]]
        one(name, S)
