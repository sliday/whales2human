#!/usr/bin/env python3
"""Does a stay of several days make the recorder findings less sure? Plan: plan.md. Needs numpy.
cover.py (#2716), depth.py (#2713) and forecast.py (#2714) are copied unchanged.

python3 -I runs.py --check   runs of days, the known values again, made-up days. No new score
python3 -I runs.py --score"""
import datetime as dt, importlib.util, math, os, pathlib, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")      # the workers share the work, not the threads of numpy
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C, D, F = module("cover"), module("depth"), module("forecast")
GAP = 2                                                # days: 1 means neighbouring dates
OWN = ("own movement", "own and older course")


def course(kind, fixed):
    L = C.module("leverage", C.ADEON / "heading_leverage.py")

    def rows(what):
        out = C.table(f"{kind}-{what}.csv")
        if fixed and what == "windows":                # range fault of #2272, as in days.py of #2711
            for r in out:
                h = float(r["range"])
                k = math.hypot(h, D.FLOOR[r["station_day"][:3]] - float(r["depth"])) / h
                r["speed"], r["error"] = float(r["speed"]) * k, float(r["error"]) * k
        return out
    L.rows = rows
    return {d: (b, c) for d, (_, b, c) in L.totals(L.pair_windows())["common"].items() if c > 0}


def depth(season, fixed):
    s = D.Season(season, fixed)
    return {d: (n * (real - other), n) for d, n, real, other in s.score(s.z)}


def alike(days):
    return {d: (a / b, 1.) for d, (a, b) in days.items()}


def forecast(given, equal):
    names, day, xs, near, y = F.load()
    n, keep, *_ = F.groups(names, day)
    if equal:                                          # slope: sums of the day means, days with five forecasts or more
        top, low = F.slope_parts(day, xs[given], near, y)
        return {d: (a, b) for d, a, b, k in zip(names, top, low, keep) if k}
    a, b = F.left(xs[given], y), F.left(xs[given], near)
    return dict(zip(names, zip(np.bincount(day, a * b / a.std() / b.std()), n)))


def findings():
    """name: (known value and interval, {station-day: (numerator, weight)})"""
    side = {r["station_day"]: (float(r["weight"]) * float(r["score"] or 0), float(r["weight"])) for r in C.table("formation-days.csv") if float(r["weight"]) > 0}
    three = {k: v for s in D.SEASONS for k, v in alike(depth(s, True)).items()}
    return {
        "course 2017-2018": ("+0.422 (+0.349 to +0.520)", course("season", False)),
        "course 2019-2020": ("+0.173 (+0.062 to +0.263)", course("heading", False)),
        "side by side 2019-2020": ("-0.496 (-0.602 to -0.281)", side),
        "depth 2017-2018": ("+0.23 (+0.16 to +0.57)", depth("2017-2018", False)),
        "depth 2018-2019": ("+0.42 (+0.20 to +0.65)", depth("2018-2019", False)),
        "depth 2019-2020": ("+0.14 (-0.13 to +0.55)", depth("2019-2020", False)),
        "forecast beside own movement": ("+0.23 (+0.14 to +0.32)", forecast(OWN[0], False)),
        "forecast and older course": ("+0.10 (+0.05 to +0.16)", forecast(OWN[1], False)),
        "DAYS ALIKE course 2017-2018": ("+0.466 (+0.165 to +0.791)", alike(course("season", True))),
        "DAYS ALIKE depth, three seasons": ("+0.290 (+0.130 to +0.443)", three),
        "DAYS ALIKE forecast beside own": ("+0.560 (+0.341 to +0.775)", forecast(OWN[0], True)),
        "DAYS ALIKE forecast and older": ("+0.310 (+0.060 to +0.561)", forecast(OWN[1], True))}


def date(d):
    return dt.date(int(d[3:7]), int(d[7:9]), int(d[9:11]))


def stays(names, gap=GAP):
    """Number of the run each station-day is in: same site, next day in the table at most gap days on"""
    order = sorted(range(len(names)), key=lambda i: (names[i][:3], date(names[i])))
    run, k = np.zeros(len(names), int), 0
    for i, j in zip(order, order[1:]):
        same = names[i][:3] == names[j][:3] and (date(names[j]) - date(names[i])).days <= gap
        k += not same
        run[j] = k
    return run


def like(w):
    return w.sum() ** 2 / (w ** 2).sum()


def interval(top, w, unit):
    """Whole units drawn again, both arms widened by the factor of #2716 for the weights of these units"""
    t, u = np.bincount(unit, top), np.bincount(unit, w)
    mean, c, (a, b) = t.sum() / u.sum(), C.factor(u), C.drawn((t / u)[None], u, 20_000)
    return a[0], b[0], c, mean - c * (mean - a[0]), mean + c * (b[0] - mean)


class Neighbours:
    """Are days at most GAP apart at one site more alike than other days of that site and season? 1 = the same value."""
    def __init__(self, names):
        season = [(d[:3], date(d).year + (date(d).month >= 11)) for d in names]          # a year from 1 November. The first score had 1 November in the year before
        self.g = np.unique([f"{a}{b}" for a, b in season], return_inverse=True)[1]
        self.pairs = np.array([(i, j) for i in range(len(names)) for j in range(i) if names[i][:3] == names[j][:3] and abs((date(names[i]) - date(names[j])).days) <= GAP]).T

    def value(self, v):                                # v: worlds x days
        n = np.bincount(self.g)
        hot = np.eye(len(n))[self.g]
        e = v - (v @ hot / n) @ hot.T
        return (e[:, self.pairs[0]] * e[:, self.pairs[1]]).mean(1) / (e ** 2).mean(1)

    def mixed(self, v, rng, draws):                    # days change places within site and season
        order = np.lexsort((rng.random((draws, len(v))), np.broadcast_to(self.g, (draws, len(v)))), axis=1)
        home = np.argsort(self.g, kind="stable")
        out = np.empty((draws, len(v)))
        out[:, home] = v[order]
        return self.value(out)


def influence(days):
    top, w = np.array(list(days.values()), float).T
    return top - top.sum() / w.sum() * w               # what a day adds to the result, beside the mean


def world(job):
    """Made-up days: how often each interval holds the truth 0 if days of a run share a part s of their value, and how often the likeness is seen"""
    name, names, w, s = job
    rng, run, runs = np.random.default_rng([7, int(10 * s)]), stays(names), 4000
    cd, ur = C.factor(w), np.bincount(run, w)
    cr = C.factor(ur)
    m = math.sqrt(s) * rng.normal(size=(runs, run.max() + 1))[:, run] + math.sqrt(1 - s) * rng.normal(size=(runs, len(w)))
    r = C.reach(m, w)
    q = C.reach((m * w) @ np.eye(run.max() + 1)[run] / ur, ur)
    seen = np.nan
    if name.startswith("DAYS"):
        N = Neighbours(names)
        x = m[:400] - m[:400].mean(1)[:, None]
        got = N.value(x)
        seen = np.mean([(N.mixed(a, rng, 400) >= b).mean() <= .05 for a, b in zip(x, got)])
    return [100 * (r <= 1).mean(), 100 * (r <= cd).mean(), 100 * (q <= 1).mean(), 100 * (q <= cr).mean(), 100 * seen]


def main():
    f = findings()
    if "--score" in sys.argv:
        print(f"Runs of days at one site, at most {GAP} days apart, drawn whole")
        for name, (known, days) in f.items():
            (top, w), names = np.array(list(days.values()), float).T, list(days)
            out = [interval(top, w, u) for u in (np.arange(len(w)), stays(names), stays(names, 1), stays(names, 3))]
            print(f"  {name:32s}{top.sum() / w.sum():+.3f}  days, widened ({out[0][3]:+.3f} to {out[0][4]:+.3f})  runs ({out[1][0]:+.3f} to {out[1][1]:+.3f})"
                  f"  RUNS WIDENED x{out[1][2]:.2f} ({out[1][3]:+.3f} to {out[1][4]:+.3f})  gap 1 ({out[2][3]:+.3f} to {out[2][4]:+.3f})  gap 3 ({out[3][3]:+.3f} to {out[3][4]:+.3f})")
        print("Likeness of days at most 2 days apart, 1 = the same value, against days that change places within site and season")
        for name in [k for k in f if k.startswith("DAYS")]:
            days = f[name][1]
            N, v = Neighbours(list(days)), influence(days)
            got, null = N.value(v[None])[0], N.mixed(v, np.random.default_rng(0), 20_000)
            print(f"  {name:32s}{N.pairs.shape[1]:3d} pairs of days  {got:+.3f}, mixed {null.mean():+.3f} (95% {np.percentile(null, 2.5):+.3f} to {np.percentile(null, 97.5):+.3f}), p {(1 + (null >= got).sum()) / 20_001:.3f}")
        return
    print("Known values again. Days, and runs of days at most 2 apart, with how many equal ones they are worth")
    jobs = []
    for name, (known, days) in f.items():
        (top, w), run = np.array(list(days.values()), float).T, stays(list(days))
        u = np.bincount(run, w)
        print(f"  {name:32s}known {known:27s}here {top.sum() / w.sum():+.3f}  {len(w):2d} days like {like(w):4.1f}  {len(u):2d} runs like {like(u):4.1f}, longest {np.bincount(run).max()}, factor x{C.factor(u):.2f}")
        jobs += [(name, list(days), w, s) for s in (0, .3, .6, 1)]
    print("Made-up days, 4,000 worlds each. s: part of the spread that days of one run share. How often the interval holds the truth, %")
    print("                                    s     days  days widened   runs  runs widened   likeness seen (p <= 0.05)")
    with ProcessPoolExecutor(8) as ex:
        for (name, _, _, s), r in zip(jobs, ex.map(world, jobs)):
            print(f"  {name:32s}{s:4.1f}  {r[0]:6.1f}  {r[1]:12.1f}  {r[2]:5.1f}  {r[3]:12.1f}" + (f"  {r[4]:12.1f}" if r[4] == r[4] else ""))


if __name__ == "__main__":
    main()
