"""Does the second sperm whale stay up when its companion dives and a calf is beside them?

Rules: plan.md in this folder. Standard library only.

  python3 -I calf_guard.py PHOTOS.xlsx GENETICS.xlsx --design     counts, no outcome by calf
  python3 -I calf_guard.py PHOTOS.xlsx GENETICS.xlsx --simulate   made-up outcomes on the real design
  python3 -I calf_guard.py PHOTOS.xlsx GENETICS.xlsx --score      the frozen test
"""
import collections
import hashlib
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

SHA = {
    "photos": "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
    "genetics": "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1",
}
WINDOW = 60          # s after the first dive in which the others must have dived
NO_LIMIT = -0.19     # one group in three holds back: 0.33 x base rate 0.58
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def rows(path, sha):
    """First sheet of an xlsx file as lists of strings (numbers stay as written)."""
    with open(path, "rb") as handle:
        assert hashlib.sha256(handle.read()).hexdigest() == sha, "file differs from the plan"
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


def number(text):
    return str(int(float(text))) if re.fullmatch(r"\d+(\.0+)?", text) else text


def load(photo_path, genetics_path):
    genetics = list(rows(genetics_path, SHA["genetics"]))
    family = {number(r[0]): r[2] for r in genetics[1:] if len(r) > 2}
    table = rows(photo_path, SHA["photos"])
    head = next(table)
    col = {name: head.index(name) for name in
           ("DateTime", "Cluster", "Males", "Adults", "Calves", "Part", "Class", "IDN", "Year")}
    clusters = collections.defaultdict(list)
    for r in table:
        r += [""] * (len(head) - len(r))
        t = float(r[col["DateTime"]]) * 86400
        clusters[number(r[col["Cluster"]])].append(dict(
            t=round(t), day=int(t // 86400), males=number(r[col["Males"]]),
            adults=number(r[col["Adults"]]), calves=number(r[col["Calves"]]),
            part=r[col["Part"]].upper(), cls=r[col["Class"]].upper(),
            who=number(r[col["IDN"]]), year=int(float(r[col["Year"]]))))
    clusters.pop("", None)
    # adults seen in a cluster with a calf, by day: (day, adult) -> times
    near_calf = collections.defaultdict(list)
    for photos in clusters.values():
        if any(re.fullmatch(r"[1-9]\d*", p["calves"]) for p in photos):
            for p in photos:
                if p["cls"] in ("A", "AA") and p["who"]:
                    near_calf[p["day"], p["who"]].append(p["t"])
    cases, dropped = [], collections.Counter()
    for name, photos in clusters.items():
        first = {}
        for p in photos:
            if p["part"] == "F" and p["cls"] in ("A", "AA") and p["who"]:
                first[p["who"]] = min(p["t"], first.get(p["who"], p["t"]))
        if not first:
            continue
        dropped["clusters with a dive of a named adult"] += 1
        adults, calves, males = ({p[k] for p in photos} for k in ("adults", "calves", "males"))
        if len({p["day"] for p in photos}) > 1:
            dropped["out: cluster number on two days"] += 1
        elif males != {"0"} or any(p["cls"] in ("M", "MA", "M?") for p in photos):
            dropped["out: mature male, or males not counted"] += 1
        elif len(adults) > 1 or not next(iter(adults)).isdigit():
            dropped["out: number of adults unsure"] += 1
        elif len(calves) > 1 or not next(iter(calves)).isdigit():
            dropped["out: number of calves unsure"] += 1
        elif calves == {"0"} and any(p["cls"] in ("C", "CC", "CA", "C?") for p in photos):
            dropped["out: no calf counted but a calf photographed"] += 1
        else:
            n = int(next(iter(adults)))
            start, leader = min((t, w) for w, t in first.items())
            down = sum(t - start <= WINDOW for t in first.values())
            seen = near_calf.get((photos[0]["day"], leader), [])
            dropped["adults %s, %s calf" % (n if n < 4 else "4 or more", "no" if calves == {"0"} else "with")] += 1
            cases.append(dict(
                name=name, day=photos[0]["day"], year=photos[0]["year"], n=n,
                calf=int(calves != {"0"}), family=family.get(leader, "?"), leader=leader,
                elsewhere=int(calves == {"0"} and bool(seen)),
                before=int(any(t < start for t in seen)), after=int(any(t > start for t in seen)),
                empty=int(down >= n), second=int(down >= 2),
                nursing=int(any(re.search("NN|FC", p["part"]) for p in photos)),
                calf_dived=int(any(p["part"] == "F" and p["cls"] in ("C", "CC") for p in photos)),
                times=sorted(t - start for t in first.values())))
    return cases, dropped


FACTORS = (lambda c: min(c["n"], 4), lambda c: c["year"], lambda c: c["family"])


def level(values, groups):
    """Take out the mean of every group of every factor, in turn, until nothing changes."""
    x = list(values)
    for _ in range(200):
        moved = 0.0
        for members in groups:
            for idx in members:
                m = sum(x[i] for i in idx) / len(idx)
                moved = max(moved, abs(m))
                for i in idx:
                    x[i] -= m
        if moved < 1e-9:
            break
    return x


def compare(cases, mark, outcome):
    """Difference in outcome, marked minus unmarked, at equal number of adults,
    year and family (least squares). The error adds up whole days."""
    groups = []
    for factor in FACTORS:
        g = collections.defaultdict(list)
        for i, c in enumerate(cases):
            g[factor(c)].append(i)
        groups.append(list(g.values()))
    x = level([c[mark] for c in cases], groups)
    y = level([c[outcome] for c in cases], groups)
    sxx = sum(v * v for v in x)
    d = sum(a * b for a, b in zip(x, y)) / sxx
    day = collections.Counter()
    for c, a, b in zip(cases, x, y):
        day[c["day"]] += a * (b - d * a)
    k = len(day)
    se = math.sqrt(sum(v * v for v in day.values()) * k / (k - 1)) / sxx
    p = math.erfc(abs(d / se) / math.sqrt(2)) if se else 1.0
    n1 = sum(c[mark] for c in cases)
    return dict(d=d, se=se, low=d - 1.96 * se, high=d + 1.96 * se, p=p, n1=n1, n0=len(cases) - n1, days=k)


def verdict(r):
    if r["high"] < 0:
        return "YES"
    if r["low"] > 0:
        return "OPPOSITE"
    if r["low"] > NO_LIMIT:
        return "NO"
    return "UNDECIDED"


def main_set(cases):
    return [c for c in cases if c["n"] in (2, 3)]


def tests(cases):
    small = main_set(cases)
    calm = [c for c in small if not c["calf"]]
    same = [c for c in small if c["calf"] or c["elsewhere"]]
    big = [c for c in cases if c["n"] >= 3]
    return collections.OrderedDict([
        ("main: calf beside them, all adults gone in 60 s", compare(small, "calf", "empty")),
        ("same whale: calf here against calf elsewhere that day", compare(same, "calf", "empty")),
        ("company of calves: calf elsewhere against none", compare(calm, "elsewhere", "empty")),
        ("three or more adults: does a second one follow", compare(big, "calf", "second")),
    ])


def simulate(cases, runs=1000):
    rng = random.Random(20261224)
    logit = lambda p: math.log(p / (1 - p))
    base = {2: 0.66, 3: 0.34}
    share = collections.defaultdict(list)
    for c in main_set(cases):
        share[c["family"]].append(c["calf"])
    share = {f: sum(v) / len(v) for f, v in share.items()}
    mid = sum(share.values()) / len(share)
    worlds = [("no link", {}), ("no link, families with calves dive together less", dict(tilt=6)),
              ("no link, second dive missed in 10% more calf cases", dict(miss=.10)),
              ("no link, second dive missed in 25% more calf cases", dict(miss=.25)),
              ("whales that keep calves always dive together less (25%)", dict(state=.25)),
              ("1 in 7 holds back", dict(hold=.15)), ("1 in 4 holds back", dict(hold=.25)),
              ("1 in 3 holds back", dict(hold=.33)), ("1 in 2 holds back", dict(hold=.5))]
    print("%-58s %5s %5s %5s %5s | same<0  elsewh<0  second<0" % ("made-up world", "YES", "NO", "?", "OPP"))
    for label, w in worlds:
        count = collections.Counter()
        for _ in range(runs):
            fam = collections.defaultdict(lambda: rng.gauss(0, .5))
            yr = collections.defaultdict(lambda: rng.gauss(0, .3))
            day = collections.defaultdict(lambda: rng.gauss(0, .6))
            fake = []
            for c in cases:
                x = logit(base.get(c["n"], .10)) + fam[c["family"]] + yr[c["year"]] + day[c["day"]]
                x -= w.get("tilt", 0) * (share.get(c["family"], mid) - mid)
                x2 = x + (0 if c["n"] == 2 else 1.2 if c["n"] == 3 else 2.2)
                u = rng.random()
                empty, second = u < 1 / (1 + math.exp(-x)), u < 1 / (1 + math.exp(-x2))
                if c["calf"] and rng.random() < w.get("hold", 0):
                    empty = False                      # the last adult stays
                    second = second and c["n"] > 2     # with three or more, a second may still go
                if (c["calf"] or c["elsewhere"]) and rng.random() < w.get("state", 0):
                    empty = second = False
                if c["calf"] and rng.random() < w.get("miss", 0):
                    empty = second = False
                fake.append(dict(c, empty=int(empty), second=int(second)))
            r = list(tests(fake).values())
            count[verdict(r[0])] += 1
            for i in (1, 2, 3):
                count[i] += r[i]["high"] < 0
        print("%-58s %5.1f %5.1f %5.1f %5.1f | %5.1f %9.1f %9.1f" % (
            (label,) + tuple(100 * count[k] / runs for k in ("YES", "NO", "UNDECIDED", "OPPOSITE", 1, 2, 3))))


def line(name, r):
    print("%-56s %+.3f  (%+.3f to %+.3f)  p %.4f  %d against %d, %d days" % (
        name, r["d"], r["low"], r["high"], r["p"], r["n1"], r["n0"], r["days"]))


def score(cases):
    for n in (1, 2, 3, 4):
        for calf in (0, 1):
            g = [c for c in cases if (c["n"] == n if n < 4 else c["n"] >= 4) and c["calf"] == calf]
            print("adults %s calf %d: cases %3d days %3d  all gone %3d  a second gone %3d" % (
                n if n < 4 else "4+", calf, len(g), len({c["day"] for c in g}),
                sum(c["empty"] for c in g), sum(c["second"] for c in g)))
    result = tests(cases)
    for name, r in result.items():
        line(name, r)
    print("VERDICT", verdict(next(iter(result.values()))))
    print("\nplanned side checks of the main row")
    small = main_set(cases)

    def within(seconds):
        return [dict(c, empty=int(sum(t <= seconds for t in c["times"]) >= c["n"])) for c in small]

    checks = [("two adults only", [c for c in small if c["n"] == 2]),
              ("three adults only", [c for c in small if c["n"] == 3])]
    checks += [("window %d s" % w, within(w)) for w in (30, 120, 300)]
    checks += [("no photograph of the calf or of nursing", [c for c in small if not c["nursing"]]),
               ("without calves that dived too", [c for c in small if not c["calf_dived"]]),
               ("without 2015 (two cameras)", [c for c in small if c["year"] != 2015])]
    checks += [("without family " + f, [c for c in small if c["family"] != f])
               for f in sorted({c["family"] for c in small if c["calf"]})]
    for name, g in checks:
        line(name, compare(g, "calf", "empty"))
    calm = [c for c in small if not c["calf"]]
    for name, keep in (("calf elsewhere only earlier that day", lambda c: c["before"] and not c["after"]),
                       ("calf elsewhere only later that day", lambda c: c["after"] and not c["before"])):
        line(name, compare([c for c in calm if keep(c) or not c["elsewhere"]], "elsewhere", "empty"))


if __name__ == "__main__":
    all_cases, counts = load(sys.argv[1], sys.argv[2])
    if "--design" in sys.argv:
        for key, value in counts.items():
            print("%5d  %s" % (value, key))
        small = main_set(all_cases)
        for calf in (0, 1):
            g = [c for c in small if c["calf"] == calf]
            print("main set, calf %d: %d cases, %d days, %d with a family name" % (
                calf, len(g), len({c["day"] for c in g}), sum(c["family"] != "?" for c in g)))
        print("no calf here, first diver with a calf elsewhere that day:", sum(c["elsewhere"] for c in small))
        for n in (2, 3):
            g = [c for c in small if c["n"] == n]
            print("all cases together, %d adults: all gone in 60 s %.3f of %d" % (n, sum(c["empty"] for c in g) / len(g), len(g)))
        print("by year", {y: (sum(c["calf"] == 0 for c in small if c["year"] == y), sum(c["calf"] for c in small if c["year"] == y))
                          for y in sorted({c["year"] for c in small})})
    if "--simulate" in sys.argv:
        simulate(all_cases)
    if "--score" in sys.argv:
        score(all_cases)
