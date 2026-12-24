#!/usr/bin/env python3
"""How often do intervals from station-days drawn again contain the truth, when few days carry the weight? Plan: plan.md. Needs numpy.
depth.py is the program of #2713, unchanged, for the values of the shared depth by day.

python3 -I cover.py --check   the published values again and the made-up worlds. No new interval
python3 -I cover.py --score   the same findings with the interval chosen by the plan"""
import csv, hashlib, importlib.util, math, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ADEON = HERE.parent / "adeon"
SHA = {"season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8", "season-pairs.csv": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
       "heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f", "heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
       "season-forecasts.csv": "b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa", "later-forecasts.csv": "700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b",
       "formation-days.csv": "11f4bf0cb71cf34e00f6dfaf45d40cffa8b39cc1ddccc7271208052330611a5f"}


def table(name):
    data = (ADEON / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[name]:
        raise SystemExit(name + ": input digest differs")
    return list(csv.DictReader(data.decode().splitlines()))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def course(kind):
    L = module("leverage", ADEON / "heading_leverage.py")
    L.rows = lambda what: table(f"{kind}-{what}.csv")
    return [(b, c) for _, b, c in L.totals(L.pair_windows())["common"].values()]


def forecast(given):
    rows = table("season-forecasts.csv") + table("later-forecasts.csv")
    c, clip = lambda k: np.array([float(r[k]) for r in rows]), lambda v: np.clip(v, -2.5, 2.5)
    x, near = clip(np.stack([c(k) for k in given], 1)), clip(c("neighbours_x") * c("axis_x") + c("neighbours_y") * c("axis_y"))
    left = lambda v: v - x @ np.linalg.lstsq(x, v, rcond=None)[0]
    a, b = left(clip(c("next"))), left(near)
    day = np.unique([r["station_day"] for r in rows], return_inverse=True)[1]
    return list(zip(np.bincount(day, a * b / a.std() / b.std()), np.bincount(day)))


def findings():
    """name: published value and interval, list of (numerator, weight) by station-day"""
    D = module("depth", HERE / "depth.py")
    depth = lambda s: [(n * (real - other), n) for _, n, real, other in (lambda x: x.score(x.z))(D.Season(s, False))]
    side = [(float(r["weight"]) * float(r["score"] or 0), float(r["weight"])) for r in table("formation-days.csv") if float(r["weight"]) > 0]
    own = ("own_last", "own_mean")
    out = {
        "course 2017-2018": ("+0.42 (0.35 to 0.52)", course("season")),
        "course 2019-2020": ("+0.173 (0.062 to 0.263)", course("heading")),
        "depth less strangers 2017-2018": ("+0.23 (0.16 to 0.57)", depth("2017-2018")),
        "depth less strangers 2018-2019": ("+0.42 (0.20 to 0.65)", depth("2018-2019")),
        "depth less strangers 2019-2020": ("+0.14 (-0.13 to 0.55)", depth("2019-2020")),
        "side by side 2019-2020": ("-0.496 (-0.602 to -0.281)", side),
        "forecast beside own movement": ("+0.23 (0.14 to 0.32)", forecast(own)),
        "forecast and older course": ("+0.10 (0.05 to 0.16)", forecast((*own, "older"))),
        "forecast and pooled course": ("+0.01 (-0.03 to 0.06)", forecast((*own, "pooled")))}
    return {k: (p, *(np.array(v, float).T)) for k, (p, v) in out.items()}


def t_point(df, p=.975):
    """Quantile of Student's t, by adding up its density"""
    x = np.linspace(0, 1, 200_001)[:-1] + .5 / 200_000                     # t = x / (1 - x)
    t = x / (1 - x)
    d = np.exp(-(df + 1) / 2 * np.log1p(t * t / df)) / (1 - x) ** 2
    c = np.cumsum(d) / d.sum()
    return t[np.searchsorted(c, 2 * p - 1)]


def drawn(m, w, draws=2000, seed=0):
    """As published: days drawn again, middle 95% of the weighted means. m: worlds x days"""
    k = np.random.default_rng(seed).multinomial(len(w), np.full(len(w), 1 / len(w)), size=draws) * w
    v = (m @ k.T) / k.sum(1)
    return np.percentile(v, [2.5, 97.5], axis=1)


def few(m, w, power):
    """Mean -+ t * error. Error from the days' distances to the mean, each widened for the pull of the day on the mean (power .5 or 1).
    Degrees of freedom and scale as if all days had one variance (Satterthwaite)."""
    h = w / w.sum()
    g = (h / (1 - h) ** power)[:, None] * (np.eye(len(w)) - h)
    a = g.T @ g
    df, scale = np.trace(a) ** 2 / np.trace(a @ a), (h @ h) / np.trace(a)
    mean, err = m @ h, np.sqrt(np.einsum("ij,jk,ik->i", m, a, m) * scale)
    return np.stack([mean - t_point(df) * err, mean + t_point(df) * err]), df


def reach(m, w):
    """How many times the arm of the interval on the side of the truth (0) the truth lies away from the mean"""
    lo, hi = drawn(m, w)
    mean = m @ w / w.sum()
    return np.where(mean > 0, mean / np.maximum(mean - lo, 1e-12), -mean / np.maximum(hi - mean, 1e-12))


def world(rng, w, kind, shape, runs):
    """Day values around a truth of 0. kind: how much of the spread is of the day (1) and how much falls with its weight (0)"""
    n = len(w)
    if shape == "bell":
        e = rng.normal(size=(runs, n))
    else:                                              # product of two values that share 0.4, as in a likeness, standardised
        a, b = rng.normal(size=(2, runs, n))
        e = (a * (.4 * a + math.sqrt(.84) * b) - .4) / math.sqrt(1 + .16)
    inv = np.minimum(w.mean() / w, 100)                # a day with next to no weight has a wild value, but not endlessly
    return e * np.sqrt(kind + (1 - kind) * inv / inv.mean())


KINDS, SHAPES, RUNS = (1, .5, 0), ("bell", "skewed"), 4000


def factor(w, seed=11):
    """Widening both arms by this holds the truth in 95% of the worst of the six kinds of worlds"""
    rng = np.random.default_rng(seed)
    return max(np.quantile(reach(world(rng, w, k, s, RUNS), w), .95) for s in SHAPES for k in KINDS)


def coverage(job):
    name, w = job
    c, rng, rows = factor(w), np.random.default_rng(1), []
    for s in SHAPES:
        for k in KINDS:
            m = world(rng, w, k, s, RUNS)              # fresh worlds, not those that gave the factor
            r, (a, b) = reach(m, w), few(m, w, 1)[0]
            rows.append([100 * (r <= 1).mean(), 100 * (r <= c).mean(), 100 * ((a <= 0) & (b >= 0)).mean()])
    return name, c, np.array(rows).T


def main():
    F = findings()
    if "--score" in sys.argv:
        for name, (p, top, w) in F.items():
            m, mean, c = (top / w)[None], top.sum() / w.sum(), factor(w)
            (a, b), ((lo, hi), df) = drawn(m, w, 20_000), few(m, w, 1)
            print(f"{name:32s}published {p:26s} again {mean:+.3f} ({a[0]:+.3f} to {b[0]:+.3f})  WIDENED x{c:.2f} ({mean - c * (mean - a[0]):+.3f} to {mean + c * (b[0] - mean):+.3f})"
                  f"  few-days t ({lo[0]:+.3f} to {hi[0]:+.3f})")
        return
    print("Published values again, and how many equal days would weigh as much")
    for name, (p, top, w) in F.items():
        print(f"  {name:32s}published {p:26s} here {top.sum() / w.sum():+.3f}, {len(w)} days, like {w.sum() ** 2 / (w ** 2).sum():.1f} equal ones, heaviest {w.max() / w.sum():.0%}")
    print("Made-up worlds, 4,000 each: how often a 95% interval contains the truth, %. Spread of the day itself, half, falling with weight. Bell, then skewed")
    with ProcessPoolExecutor(5) as ex:
        res = list(ex.map(coverage, [(k, v[2]) for k, v in F.items()]))
    for name, c, rows in res:
        print("  " + name)
        for label, r in zip(("days drawn again, as published", f"the same, arms x{c:.2f}", "few-days t"), rows):
            print(f"    {label:32s}", "  ".join(f"{x:5.1f}" for x in r))
    print("lowest and highest of all:", "; ".join(f"{k} {min(r[2][i].min() for r in res):.1f} to {max(r[2][i].max() for r in res):.1f}" for i, k in enumerate(("as published", "widened", "few-days t"))))


if __name__ == "__main__":
    main()
