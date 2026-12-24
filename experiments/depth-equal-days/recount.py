#!/usr/bin/env python3
"""Second count of depth.py --score, written apart from it, and checks chosen after the score. Standard library.

python3 -I recount.py"""
import csv, math, pathlib, random, statistics
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
FLOOR = dict(ble=868, sav=790, wil=460, chb=401)
SEASONS = {"2017-2018": ("season-minutes", "season-pairs"), "2018-2019": ("first-minutes", "first-pairs"), "2019-2020": ("vertical-minutes", "heading-pairs")}


def slant(d, h, F):
    """Depth from the published one: bisect for the depth whose echo path fits"""
    extra = math.sqrt(h * h + 4 * F * d) - h
    lo, hi = 0., 3 * F
    f = lambda x: math.hypot(h, F + x) - math.hypot(h, F - x) - extra
    if f(hi) < 0:
        return d
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return lo


def season(name):
    """Per station-day: list of (real product, strangers of other days, strangers of the same day but another recording or None)"""
    minutes, pairs = SEASONS[name]
    whales = {}
    with open(ADEON / f"{minutes}.csv", newline="") as f:
        for r in csv.DictReader(f):
            day, h = r["station_day"], float(r["range"])
            w = whales.setdefault((r["recording"], int(r["whale"])), dict(day=day, site=day[:3], h=h, m={}))
            w["m"][int(r["minute"])] = slant(float(r["depth"]), h, FLOOR[day[:3]])
    for s in {w["site"] for w in whales.values()}:
        v = [x for w in whales.values() if w["site"] == s for x in w["m"].values()]
        mean, sd = statistics.fmean(v), statistics.pstdev(v)
        for w in whales.values():
            if w["site"] == s:
                w["m"] = {k: (x - mean) / sd for k, x in w["m"].items()}
    with open(ADEON / f"{pairs}.csv", newline="") as f:
        couples = sorted({(r["recording"], *sorted((int(r["whale_a"]), int(r["whale_b"])))) for r in csv.DictReader(f)})

    def like(rec, w):
        away, here = defaultdict(list), defaultdict(list)
        for (r, _), x in whales.items():
            if x["site"] == w["site"] and abs(math.log(x["h"] / w["h"])) < .1:
                if x["day"] != w["day"]:
                    away[x["day"]] += x["m"].values()
                elif r != rec:
                    here[r] += x["m"].values()
        return away, here

    def cross(A, B):
        if min(sum(map(len, A.values())), sum(map(len, B.values()))) < 5:
            return None
        top = n = 0
        for i, x in A.items():
            for j, y in B.items():
                if i != j:
                    top += sum(x) * sum(y)
                    n += len(x) * len(y)
        return top / n if n else None

    memo, out = {}, defaultdict(list)
    for rec, i, j in couples:
        a, b = whales.get((rec, i)), whales.get((rec, j))
        both = sorted(a["m"].keys() & b["m"].keys()) if a and b else ()
        if not both:
            continue
        la, lb = (memo[k] if k in memo else memo.setdefault(k, like(rec, w)) for k, w in (((rec, i), a), ((rec, j), b)))
        away, here = cross(la[0], lb[0]), cross(la[1], lb[1])
        if away is not None:
            out[a["day"]] += [(a["m"][k] * b["m"][k], away, here) for k in both]
    return dict(sorted(out.items()))


def interval(x, seed=5):
    rng = random.Random(seed)
    v = sorted(statistics.fmean(rng.choices(x, k=len(x))) for _ in range(5000))
    return v[125], v[4874]


def line(label, x):
    x = list(x)
    print(f"  {label:46s}{len(x):3d} days  {statistics.fmean(x):+.3f} ({{:+.3f}} to {{:+.3f}})".format(*interval(x)))


def main():
    with ProcessPoolExecutor(3) as ex:
        every = dict(zip(SEASONS, ex.map(season, SEASONS)))
    day = {s: {d: statistics.fmean(a - b for a, b, _ in v) for d, v in x.items()} for s, x in every.items()}
    flat = {d: v for x in day.values() for d, v in x.items()}
    size = {d: len(v) for x in every.values() for d, v in x.items()}
    print(f"Second count: {sum(size.values())} minutes, {len(size)} days")
    line("primary", flat.values())
    for s in day:
        line(s, day[s].values())
    print("Chosen after the score")
    line("without 2018-2019, where it was first found", [*day["2017-2018"].values(), *day["2019-2020"].values()])
    order = sorted(flat, key=flat.get, reverse=True)
    for k in (3, 5, 8):
        line(f"without the {k} highest days", [flat[d] for d in order[k:]])
    line("each day cut off at 1 either way", [max(-1, min(1, v)) for v in flat.values()])
    x, y = [*day["2017-2018"].values(), *day["2018-2019"].values()], list(day["2019-2020"].values())
    rng = random.Random(9)
    gap = sorted(statistics.fmean(rng.choices(x, k=len(x))) - statistics.fmean(rng.choices(y, k=len(y))) for _ in range(5000))
    print(f"  two older seasons less 2019-2020: {statistics.fmean(x) - statistics.fmean(y):+.3f} ({gap[125]:+.3f} to {gap[4874]:+.3f})")
    low = sorted(day["2019-2020"], key=day["2019-2020"].get)
    print("  2019-2020, lowest days:", ", ".join(f"{d} {flat[d]:+.2f} ({size[d]})" for d in low[:6]))
    few = [d for d in day["2019-2020"] if size[d] < 10]
    line("2019-2020, days under 10 minutes", [flat[d] for d in few])
    line("2019-2020, days with 10 or more", [flat[d] for d in day["2019-2020"] if size[d] >= 10])
    same = {d: [(a - b, a - h) for a, b, h in v if h is not None] for x in every.values() for d, v in x.items()}
    same = {d: v for d, v in same.items() if v}
    print("  minutes that also have whales of the same day in other recordings, at the same range:", sum(map(len, same.values())))
    line("  less whales of other days", [statistics.fmean(a for a, _ in v) for v in same.values()])
    line("  less whales of the same day", [statistics.fmean(h for _, h in v) for v in same.values()])


if __name__ == "__main__":
    main()
