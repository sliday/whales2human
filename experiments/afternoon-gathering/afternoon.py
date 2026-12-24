"""Do sperm whales gather in the afternoon by the clock, or the longer a boat follows them?

Rules: plan.md in this folder. Standard library only.

  python3 -I afternoon.py PHOTOS.xlsx --design     counts, nothing split by hour or by time followed
  python3 -I afternoon.py PHOTOS.xlsx --simulate   made-up whales and boats
  python3 -I afternoon.py PHOTOS.xlsx --score [GALAPAGOS.csv]   the frozen test
"""
import collections
import csv
import hashlib
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
SHA_GAL = "1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18"
STEP = 1200                       # s, one step of 20 minutes
LOST = 7200                       # s without a photograph: the boat has lost the whales
MANY = 3                          # adults in one cluster: a gathering
NIGHT = 42470                     # 10 April 2016: ten photographs with the sun 19 degrees down
PUBLISHED = math.log(2.9) / 9     # log-odds per hour: 2.9 times from 6-9 h to 15-18 h
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def rows(path):
    with open(path, "rb") as handle:
        assert hashlib.sha256(handle.read()).hexdigest() == SHA, "file differs from the plan"
    with zipfile.ZipFile(path) as z:
        shared = ["".join(t.text or "" for t in si.iter(NS + "t"))
                  for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
            out = []
            for cell in row:
                col = 0
                for ch in re.match(r"[A-Z]+", cell.get("r")).group():
                    col = col * 26 + ord(ch) - 64
                v = cell.find(NS + "v")
                text = "" if v is None or v.text is None else v.text
                if cell.get("t") == "s" and text:
                    text = shared[int(text)]
                out += [""] * (col - 1 - len(out)) + [text.strip()]
            yield out


def count(text):
    m = re.match(r"\d+", text)
    return int(m.group()) if m else None


def load(path, night=False, late2016=0):
    """Days with their photograph times and clusters: [first s, last s, adults, male]."""
    table = rows(path)
    head = next(table)
    col = {n: head.index(n) for n in ("DateTime", "Cluster", "Males", "Adults", "Year", "Organization")}
    days = {}
    for r in table:
        r += [""] * (len(head) - len(r))
        t = round(float(r[col["DateTime"]]) * 86400)
        if t // 86400 == NIGHT and not night:
            continue
        if r[col["Year"]].startswith("2016"):
            t -= late2016
        day = days.setdefault(t // 86400, dict(year=0, org="", times=[], clusters={}))
        s = t % 86400
        day["times"].append(s)
        day["year"] = day["year"] or int(float(r[col["Year"]] or 0))
        day["org"] = day["org"] or r[col["Organization"]]
        if r[col["Cluster"]]:
            c = day["clusters"].setdefault(r[col["Cluster"]], [s, s, 0, 0])
            c[0], c[1] = min(c[0], s), max(c[1], s)
            c[2] = max(c[2], count(r[col["Adults"]]) or 0)
            c[3] = max(c[3], count(r[col["Males"]]) or 0)
    return days


def follows(times, lost=LOST):
    times = sorted(times)
    out = [[times[0], times[0]]]
    for t in times[1:]:
        if t - out[-1][1] > lost:
            out.append([t, t])
        out[-1][1] = t
    return out


def steps(days, many=MANY, lost=LOST, from_first=False):
    """One entry for each 20 minutes that the boat was with whales."""
    out = []
    for name in sorted(days):
        d = days[name]
        runs = follows(d["times"], lost)
        for number, (a, b) in enumerate(runs):
            n = (b - a) // STEP + 1
            for j in range(n):
                lo, hi = a + j * STEP, a + (j + 1) * STEP
                on = [c for c in d["clusters"].values() if c[2] >= many and c[0] < hi and c[1] >= lo]
                out.append(dict(day=name, run=(name, number), year=d["year"], org=d["org"],
                                clock=(lo + STEP / 2) / 3600, start=a / 3600,
                                followed=(lo - (runs[0][0] if from_first else a)) / 3600,
                                first=float(j == 0), left=(n - 1 - j) * STEP / 3600, male=any(c[3] for c in d["clusters"].values()),
                                seen=int(any(lo <= t < hi for t in d["times"])), y=int(bool(on))))
    trip, last = 0, None
    for c in out:                 # days that follow each other without a gap are one trip
        trip += last is not None and c["day"] - last > 1
        c["trip"], last = trip, c["day"]
    return out


def solve(m, v):
    n = len(v)
    a = [row[:] + [x] for row, x in zip(m, v)]
    for i in range(n):
        k = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[k] = a[k], a[i]
        for r in range(n):
            if r != i:
                f = a[r][i] / a[i][i]
                a[r] = [p - f * q for p, q in zip(a[r], a[i])]
    return [a[i][n] / a[i][i] for i in range(n)]


def fit(cells, names, by="year", unit="day"):
    """Logistic regression of a gathering on the named hours, one level per group (year).
    Groups without a gathering, or with nothing else, say nothing and drop out.
    Errors add up whole days before squaring. Returns name -> (slope, error)."""
    groups = collections.defaultdict(list)
    for c in cells:
        groups[c[by]].append(([c[n] for n in names], c["y"], c[unit]))
    groups = {g: v for g, v in groups.items() if 0 < sum(y for _, y, _ in v) < len(v)}
    k = len(names)
    beta = [0.0] * k
    level = {g: math.log(sum(y for _, y, _ in v) / (len(v) - sum(y for _, y, _ in v))) for g, v in groups.items()}
    mid = [sum(x[i] for v in groups.values() for x, _, _ in v) / sum(map(len, groups.values())) for i in range(k)]
    groups = {g: [([a - m for a, m in zip(x, mid)], y, d) for x, y, d in v] for g, v in groups.items()}
    pairs = [(i, j) for i in range(k) for j in range(i, k)]
    for turn in range(40):
        info = [[0.0] * k for _ in range(k)]
        score = [0.0] * k
        day = collections.defaultdict(lambda: [0.0] * k)
        keep = {}
        for g, v in groups.items():
            s0 = r0 = 0.0
            s1, r1, s2 = [0.0] * k, [0.0] * k, [0.0] * len(pairs)
            seen = []
            for x, y, d in v:
                z = level[g] + sum(b * a for b, a in zip(beta, x))
                p = 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))
                w, r = p * (1 - p), y - p
                s0 += w
                r0 += r
                for i in range(k):
                    s1[i] += w * x[i]
                    r1[i] += r * x[i]
                for q, (i, j) in enumerate(pairs):
                    s2[q] += w * x[i] * x[j]
                seen.append(r)
            for q, (i, j) in enumerate(pairs):
                info[i][j] += s2[q] - s1[i] * s1[j] / s0
                info[j][i] = info[i][j]
            for i in range(k):
                score[i] += r1[i] - s1[i] * r0 / s0
            keep[g] = (s0, r0, s1, seen)
        move = solve(info, score)
        size = max(map(abs, move))
        if size > 1:
            move = [m / size for m in move]
        beta = [b + m for b, m in zip(beta, move)]
        shift = 0.0
        for g, (s0, r0, s1, _) in keep.items():
            step = r0 / s0 - sum(m * a for m, a in zip(move, s1)) / s0
            step = max(-1.0, min(1.0, step))
            level[g] += step
            shift = max(shift, abs(step))
        if size < 1e-7 and shift < 1e-7:
            break
    for g, v in groups.items():
        s0, _, s1, seen = keep[g]
        for (x, y, d), r in zip(v, seen):
            for i in range(k):
                day[d][i] += r * (x[i] - s1[i] / s0)
    inverse = [solve(info, [float(i == j) for i in range(k)]) for j in range(k)]
    n = len(day)
    out = {}
    for i, name in enumerate(names):
        var = sum(sum(a * b for a, b in zip(inverse[i], u)) ** 2 for u in day.values()) * n / (n - 1)
        out[name] = (beta[i], math.sqrt(var))
    return out


def limits(r):
    return r[0] - 2 * r[1], r[0] + 2 * r[1]


def verdict(r):
    low, high = limits(r["clock"])
    if low > 0:
        return "CLOCK"
    if high < 0:
        return "OPPOSITE"
    if high < PUBLISHED:
        return "NO"
    return "UNDECIDED"


MAIN = ["clock", "followed", "first"]          # first: 1 in the first step of a follow, where the boat met the whales


# ---------------------------------------------------------------- made-up whales

def invent(rng, days, base, spread, slope=0.0, boat=None, bout=1.75, lose=None, find=1.0, slow=0.0):
    """Gatherings that come and go. All rates are per 20-minute step.
    slope   log-odds per hour of the clock for a gathering to begin
    slow    size of a mood that also changes within the day, over about 3 h
    boat    function of hours followed: added log-odds
    lose    (p, q): the boat loses scattered whales with p and gathered ones with q per step
    find    how much likelier the boat is to meet gathered whales first"""
    out = []
    for name in sorted(days):
        d = days[name]
        mood = rng.gauss(0, spread)
        for number, (a, b) in enumerate(follows(d["times"])):
            n = (b - a) // STEP + 1
            if lose:
                n = max(1, int((18.3 * 3600 - a) // STEP) + 1)
            hour = rng.gauss(0, slow)
            chance = lambda s, f: 1 / (1 + math.exp(-(base + mood + hour + slope * (s - 12) + (boat(f) if boat else 0))))
            here = chance(a / 3600, 0) * bout
            here = here * find / (1 + here * find)
            on = rng.random() < here
            for j in range(n):
                clock, f = (a + (j + .5) * STEP) / 3600, j * STEP / 3600
                if j:
                    hour = .895 * hour + rng.gauss(0, slow * .446)
                    on = rng.random() < (1 - 1 / bout) if on else rng.random() < chance(clock, f)
                out.append(dict(day=name, run=(name, number), year=d["year"], clock=clock, followed=f, first=float(j == 0), y=int(on)))
                if lose and rng.random() < lose[on]:
                    break
    return out


def simulate(days, runs):
    rng = random.Random(1991)
    grow = lambda f: 0.25 * f
    jump = lambda f: 1.5 * min(f, 2) / 2
    p = PUBLISHED
    worlds = [
        ("no link", {}),
        ("no link, days differ more", dict(spread=1.8, base=-4.3)),
        ("no link, mood changes within the day", dict(spread=.9, slow=1.2, base=-4.1)),
        ("no link, gatherings last 2 h", dict(bout=6.0, base=-4.9)),
        ("only the time followed, steady", dict(boat=grow, base=-4.4)),
        ("only the time followed, all in 2 h", dict(boat=jump, base=-4.7)),
        ("boat loses scattered whales, keeps gathered", dict(lose=(.08, .01))),
        ("the same, and gatherings last 2 h", dict(lose=(.08, .01), bout=6.0, base=-4.9)),
        ("boat meets gathered whales 5 times as easily", dict(find=5.0)),
        ("clock, 2 times", dict(slope=math.log(2) / 9)),
        ("clock, 2.9 times (published)", dict(slope=p)),
        ("clock, 2.9 times, mood changes in the day", dict(slope=p, spread=.9, slow=1.2, base=-4.1)),
        ("clock, 2.9 times, boat loses scattered", dict(slope=p, lose=(.08, .01))),
        ("clock, 5 times", dict(slope=math.log(5) / 9)),
        ("both, 2.9 times and steady", dict(slope=p, boat=grow, base=-4.4)),
    ]
    print("%-46s %6s %5s %5s %5s %5s | %6s %6s | %8s %5s" % (
        "made-up world", "CLOCK", "NO", "?", "OPP", "BOAT", "clock", "boat", "steps on", "days"))
    for label, w in worlds:
        n = collections.Counter()
        total = collections.Counter()
        for _ in range(runs):
            args = dict(base=-3.65, spread=1.15)
            args.update(w)
            cells = invent(rng, days, **args)
            r = fit(cells, MAIN)
            n[verdict(r)] += 1
            n["boat"] += limits(r["followed"])[0] > 0
            total["c"] += math.exp(9 * r["clock"][0])
            total["b"] += math.exp(3 * r["followed"][0])
            total["on"] += sum(c["y"] for c in cells) / len(cells)
            total["days"] += len({c["day"] for c in cells if c["y"]})
        print("%-46s %6.1f %5.1f %5.1f %5.1f %5.1f | %6.2f %6.2f | %7.1f%% %5.0f" % (
            (label,) + tuple(100 * n[k] / runs for k in ("CLOCK", "NO", "UNDECIDED", "OPPOSITE", "boat")) +
            (total["c"] / runs, total["b"] / runs, 100 * total["on"] / runs, total["days"] / runs)), flush=True)


# ---------------------------------------------------------------- output

def describe(cells, days):
    print("days %d, follows %d, steps of 20 min %d" % (len(days), len({c["run"] for c in cells}), len(cells)))
    print("steps with a gathering %d on %d days, in %d follows" % (
        sum(c["y"] for c in cells), len({c["day"] for c in cells if c["y"]}), len({c["run"] for c in cells if c["y"]})))
    for name in ("start", "clock", "followed"):
        v = sorted(c[name] for c in cells if name != "start" or c["followed"] == 0)
        print("%-9s 10%% %.1f  median %.1f  90%% %.1f" % (name, v[len(v) // 10], v[len(v) // 2], v[9 * len(v) // 10]))
    mc, mf = (sum(c[n] for c in cells) / len(cells) for n in MAIN[:2])
    cov = sum((c["clock"] - mc) * (c["followed"] - mf) for c in cells)
    print("correlation of clock and time followed %.2f" % (cov / math.sqrt(
        sum((c["clock"] - mc) ** 2 for c in cells) * sum((c["followed"] - mf) ** 2 for c in cells))))
    length, last = [], None
    for c in cells:
        if c["y"] and last and last[0] == c["run"] and last[1]:
            length[-1] += 1
        elif c["y"]:
            length.append(1)
        last = (c["run"], c["y"])
    print("unbroken stretches of gathering %d, mean %.1f steps" % (len(length), sum(length) / len(length)))
    print("gathering by year", dict(sorted(collections.Counter(c["year"] for c in cells if c["y"]).items())))


def line(name, r, cells):
    text = []
    for key, hours in (("clock", 9), ("followed", 3), ("left", 3)):
        if key in r:
            low, high = limits(r[key])
            text.append("%s x%.2f (%.2f to %.2f) per %d h" % (
                key, math.exp(hours * r[key][0]), math.exp(hours * low), math.exp(hours * high), hours))
    print("%-44s %s | %d on, %d days" % (name, ", ".join(text), sum(c["y"] for c in cells),
                                         len({c["day"] for c in cells if c["y"]})))


def table(cells):
    hours = ((5, 9), (9, 12), (12, 15), (15, 19))
    since = ((0, 1), (1, 3), (3, 6), (6, 14))
    print("\nshare of steps with any photograph: " + ", ".join("%d to %d h %.0f%%" % (a, b, 100 * sum(
        c["seen"] for c in cells if a <= c["clock"] < b) / sum(a <= c["clock"] < b for c in cells)) for a, b in hours))
    print("\nshare of steps with a gathering: clock across, hours followed down")
    print("%-8s" % "" + "".join("%16s" % ("%d to %d h" % h) for h in hours) + "%16s" % "all")
    for lo, hi in since + ((0, 14),):
        out = "%-8s" % ("%d to %d" % (lo, hi) if (lo, hi) != (0, 14) else "all")
        for a, b in hours + ((5, 19),):
            g = [c["y"] for c in cells if lo <= c["followed"] < hi and a <= c["clock"] < b]
            out += "%16s" % ("%d/%d %.1f%%" % (sum(g), len(g), 100 * sum(g) / len(g)) if g else "none")
        print(out)


def score(days, path, galapagos):
    cells = steps(days)
    r = fit(cells, MAIN)
    line("MAIN: clock and time followed", r, cells)
    print("VERDICT", verdict(r), "| time followed", "YES" if limits(r["followed"])[0] > 0 else "not shown")
    table(cells)
    print("\nplanned rows")
    line("clock alone", fit(cells, ["clock"]), cells)
    line("days in a row counted as one", fit(cells, MAIN, unit="trip"), cells)
    seen = [c for c in cells if c["seen"]]
    line("only steps with a photograph", fit(seen, MAIN), seen)
    line("with hours left before the boat goes", fit(cells, MAIN + ["left"]), cells)
    line("same day only (clock and following together)", fit(cells, ["clock"], by="day"), cells)
    first = [c for c in cells if c["followed"] < 1]
    line("first hour of a follow only", fit(first, ["clock"]), first)
    for c in cells:
        f = c["followed"]
        c["f1"], c["f3"], c["f6"] = float(f >= 1), float(f >= 3), float(f >= 6)
    line("time followed in four classes", fit(cells, ["clock", "first", "f1", "f3", "f6"]), cells)
    for label, keep in (("no mature male that day", lambda c: not c["male"]),
                        ("2005 to 2010", lambda c: c["year"] <= 2010),
                        ("2011 to 2016", lambda c: c["year"] >= 2011),
                        ("Dalhousie team", lambda c: c["org"] == "DAL"),
                        ("Aarhus team", lambda c: c["org"] == "AU"),
                        ("before 17:00", lambda c: c["clock"] < 17)):
        g = [c for c in cells if keep(c)]
        line(label, fit(g, MAIN), g)
    for label, args in (("two or more adults", dict(many=2)), ("four or more adults", dict(many=4)),
                        ("five or more adults", dict(many=5)),
                        ("lost after 1 h", dict(lost=3600)), ("lost after 4 h", dict(lost=14400)),
                        ("followed since the first photograph of the day", dict(from_first=True))):
        g = steps(days, **args)
        line(label, fit(g, MAIN), g)
    for year in sorted({c["year"] for c in cells}):
        g = [c for c in cells if c["year"] != year]
        line("without %d" % year, fit(g, MAIN), g)
    for label, args in (("with 10 April 2016, its clock as it stands", dict(night=True)),
                        ("all of 2016 moved back an hour", dict(night=True, late2016=3600))):
        g = steps(load(path, **args))
        line(label, fit(g, MAIN), g)
    top = collections.Counter(c["day"] for c in cells if c["y"]).most_common(5)
    for day, n in top:
        g = [c for c in cells if c["day"] != day]
        line("without the day with %d steps on" % n, fit(g, MAIN), g)
    if galapagos:
        g = other_ocean(galapagos)
        print("\nGalapagos 2023, planned, no part in the verdict")
        line("largest cluster of 4 or more adults", fit(g, MAIN, by="all"), g)
        for c in g:
            c["y"] = c["social"]
        line("noted as socialising or resting", fit(g, MAIN, by="all"), g)
        line("the same, same day only", fit(g, ["clock"], by="day"), g)


def other_ocean(path):
    with open(path, "rb") as handle:
        assert hashlib.sha256(handle.read()).hexdigest() == SHA_GAL, "file differs from the plan"
    scans = collections.defaultdict(lambda: [0, 0])
    with open(path, newline="") as handle:
        for r in csv.DictReader(handle):
            h, m = map(int, r["interval_start"][11:16].split(":"))
            s = scans[r["Date"], h * 3600 + m * 60]
            s[0] = max(s[0], int(count(r["Ad"]) or 0))
            s[1] = max(s[1], int("Soc" in r["Behaviour.state"] or "Res" in r["Behaviour.state"]))
    by_day = collections.defaultdict(list)
    for (day, s), v in scans.items():
        by_day[day].append((s, v))
    out = []
    for day, v in by_day.items():
        start = {}
        for a, b in follows([s for s, _ in v]):
            start.update({s: a for s, _ in v if a <= s <= b})
        for s, (adults, social) in sorted(v):
            out.append(dict(day=day, all=0, year=2023, clock=s / 3600, followed=(s - start[s]) / 3600, first=float(s == start[s]),
                            y=int(adults >= 4), social=social))
    return out


if __name__ == "__main__":
    archive = load(sys.argv[1])
    if "--design" in sys.argv:
        describe(steps(archive), archive)
    if "--simulate" in sys.argv:
        simulate(archive, int(sys.argv[3]) if len(sys.argv) > 3 else 400)
    if "--score" in sys.argv:
        score(archive, sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)
