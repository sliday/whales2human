"""Do hunting whales of the western and central Pacific click faster by day? See plan.md.

    python3 -I score.py supply      counts and the spread of paces, never by the hour
    python3 -I score.py worlds      made-up whales, false yes and power
    python3 -I score.py score       the planned test, once
Needs numpy."""
import csv
import functools
import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
SMALL = .8                                      # s; longer intervals are left to large males
COAST = np.log(.96)                             # the smaller of the two published differences
CROWD = np.log(1.02)                            # crowds alone can move the result by one or two percent (plant.txt)
DRAWS = 4000


def load():
    out = []
    for r in csv.DictReader(open(HERE / "pieces.csv")):
        if r["pace"]:
            dep = r["deployment"][6:]
            day = np.datetime64(r["day"])
            out.append((dep, dep.split("_")[0], day, float(r["solar_hour"]), float(r["pace"]), float(r["noise"]), int(r["sounds"]), float(r["level"]), r["utc"]))
    return out


def units(rows, keep=lambda r: r[4] < SMALL, half=lambda h: h < 15):
    """mean log pace of a site, a solar day and a half of the day: deployment, site-week, is it by day, value, day"""
    d = {}
    for r in rows:
        if keep(r):
            d.setdefault((r[0], r[1], r[2], half(r[3])), []).append(np.log(r[4]))
    k = sorted(d, key=str)
    week = [f"{s} {(t - np.datetime64('2005-01-03')).astype(int) // 7}" for _, s, t, _ in k]
    return (np.array([x[0] for x in k]), np.unique(week, return_inverse=True)[1], np.array([x[3] for x in k], bool),
            np.array([np.mean(d[x]) for x in k]), np.array([str(x[2]) for x in k]))


def slope(dep, w, day, y, weight=None):
    """difference day minus evening inside deployments; weight is how often each unit is drawn"""
    g = np.unique(dep, return_inverse=True)[1]
    c = np.ones(len(y)) if weight is None else weight
    n1, n0 = np.bincount(g, c * day), np.bincount(g, c * ~day)
    s1, s0 = np.bincount(g, c * day * y), np.bincount(g, c * ~day * y)
    ok = (n1 > 0) & (n0 > 0)
    v = n1[ok] * n0[ok] / (n1[ok] + n0[ok])
    return (v * (s1[ok] / n1[ok] - s0[ok] / n0[ok])).sum() / v.sum() if ok.any() else np.nan


@functools.lru_cache(40)
def drawn(W, draws, seed):
    """how often each week is drawn"""
    rng = np.random.default_rng(seed)
    return np.stack([np.bincount(rng.integers(W, size=W), minlength=W) for _ in range(draws)]).astype(float)


def interval(u, draws=DRAWS, seed=0, level=95):
    """whole weeks of a site drawn again"""
    dep, w, day, y, _ = u
    W = w.max() + 1
    g = np.unique(dep, return_inverse=True)[1]
    G = g.max() + 1
    # sums for each week and deployment, so that a draw is one product
    def table(v):
        t = np.zeros((W, G))
        np.add.at(t, (w, g), v)
        return t
    T = [table(v) for v in (day * 1., ~day * 1., day * y, ~day * y)]
    C = drawn(W, draws, seed)
    n1, n0, s1, s0 = (C @ t for t in T)
    with np.errstate(all="ignore"):
        v = n1 * n0 / (n1 + n0)
        e = s1 / n1 - s0 / n0
        ok = (n1 > 0) & (n0 > 0)
        b = np.where(ok, v * e, 0).sum(1) / np.where(ok, v, 0).sum(1)
    return slope(dep, w, day, y), np.nanpercentile(b, [50 - level / 2, 50 + level / 2])


def verdict(u, draws=DRAWS, seed=0):
    """the whole rule of plan.md"""
    d, (lo, hi) = interval(u, draws, seed)
    side = -1 if d < 0 else 1
    firm = abs(d) >= CROWD
    if lo > 0 or hi < 0:
        sites = np.array([x.split("_")[0] for x in u[0]])
        for s in np.unique(sites):              # without any one site the difference keeps its sign
            k = sites != s
            if slope(*(x[k] for x in u[:4])) * side <= 0:
                firm = False
    words = []
    if hi < 0 and firm:
        words.append("faster by day")
    if lo > 0 and firm:
        words.append("slower by day")
    if lo > COAST:
        words.append("4% or more faster by day is excluded")
    return d, lo, hi, words or ["undecided"]


def say(name, u, draws=DRAWS):
    d, (lo, hi) = interval(u, draws)
    p = lambda x: f"{100 * (np.exp(x) - 1):+.1f}%"
    print(f"{name:44s} {p(d)} ({p(lo)} to {p(hi)})  by day {u[2].sum()}, evening {(~u[2]).sum()}, weeks {len(np.unique(u[1]))}")


def supply():
    R = load()
    P = [(r["deployment"], v) for r in csv.DictReader(open(HERE / "days.csv")) for k, v in r.items() if k[0] == "h" and v != "-"]
    H = {k: [v for r in csv.DictReader(open(HERE / "days.csv")) for v in [r[k]] if v != "-"] for k in ("h6_9", "h9_12", "h12_15", "h18_20", "h20_22", "h22_24")}
    print("windows heard", len(P), "with a steady row", sum(v == "1" for _, v in P), "| share by window", " ".join(f"{k[1:]} {np.mean([x == '1' for x in v]):.3f}" for k, v in H.items()))
    print("pieces with a pace", len(R), "below 0.8 s", sum(r[4] < SMALL for r in R))
    u, a = units(R), units(R, keep=lambda r: True)
    print("site-days by half", len(u[3]), "by day", u[2].sum(), "evening", (~u[2]).sum(), "weeks", u[1].max() + 1, "| all paces", len(a[3]))
    for s in ("wake", "saipan", "phr", "kauai"):
        k = np.array([x.startswith(s) for x in u[0]])
        v = [x for d, x in P if d[6:].startswith(s)]
        print(f"  {s:7s} windows {len(v)}, with a row {v.count('1')}, by day {u[2][k].sum()}, evening {(~u[2])[k].sum()}")
    e = u[3] - np.array([u[3][u[0] == d].mean() for d in u[0]])
    print("spread of log pace: all %.3f, inside deployments %.3f" % (u[3].std(), e.std()))
    print("percentiles of the interval", np.round(np.percentile([r[4] for r in R], [2, 10, 25, 50, 75, 90, 98]), 2))


def worlds(reps=1000):
    """The real days, weeks and halves with paces drawn: a part for the week, a part for the day, a part of its own"""
    u = units(load())
    dep, w, day, y, date = u
    e = y - np.array([y[dep == d].mean() for d in dep])
    sd = e.std()
    print("spread used", round(float(sd), 3))
    rng = np.random.default_rng(1)
    names = np.unique([f"{a.split('_')[0]} {b}" for a, b in zip(dep, date)], return_inverse=True)[1]
    def study(diff, week=.3, one=.2, some=1.):
        s = sd * (np.sqrt(week) * rng.normal(size=w.max() + 1)[w] + np.sqrt(one) * rng.normal(size=names.max() + 1)[names] + np.sqrt(1 - week - one) * rng.normal(size=len(y)))
        kind = rng.random(w.max() + 1)[w] < some            # only some weeks show it
        return dep, w, day, s + np.log(1 + diff) * day * kind, date
    print(f"{'made-up whales':52s} faster  slower  4%+ excluded  undecided")
    for name, kw in (("no difference", dict(diff=0)), ("no difference, weeks set half of the pace", dict(diff=0, week=.5, one=.3)),
                     ("no difference, every unit on its own", dict(diff=0, week=0, one=0)),
                     ("9% faster by day (entrance of the Gulf of Maine)", dict(diff=-.09)), ("8%", dict(diff=-.08)), ("6%", dict(diff=-.06)), ("5%", dict(diff=-.05)),
                     ("4% (off Virginia to Florida)", dict(diff=-.04)), ("3%", dict(diff=-.03)), ("8%, but only in half of the weeks", dict(diff=-.08, some=.5)),
                     ("4% slower by day", dict(diff=.04)),
                     ("fault: crowds make the day 1.6% faster", dict(diff=-.016)), ("fault: crowds make it slower, and 4% is real", dict(diff=-.024))):
        r = [verdict(study(**kw), 400, k % 25)[3] for k in range(reps)]
        print(f"{name:52s} " + "  ".join(f"{100 * np.mean([k in x for x in r]):5.1f}%" for k in ("faster by day", "slower by day", "4% or more faster by day is excluded", "undecided")))


def score():
    R = load()
    u = units(R)
    d, lo, hi, words = verdict(u)
    say("PLANNED: interval by day against evening", u)
    print("VERDICT:", " and ".join(words))
    print("\nwithout a vote")
    say("all paces, large males too", units(R, keep=lambda r: True))
    say("intervals 0.8 s and more only", units(R, keep=lambda r: r[4] >= SMALL)) if sum(r[4] >= SMALL for r in R) > 20 else None
    for s in ("wake", "saipan", "phr", "kauai"):
        say(f"only {s}", units(R, keep=lambda r: r[4] < SMALL and r[1] == s))
        say(f"without {s}", units(R, keep=lambda r: r[4] < SMALL and r[1] != s))
    m = np.median([r[5] for r in R])
    say("quieter half of the pieces", units(R, keep=lambda r: r[4] < SMALL and r[5] <= m))
    say("noisier half", units(R, keep=lambda r: r[4] < SMALL and r[5] > m))
    c = np.median([r[6] for r in R])
    say("fewer sounds in the piece (alone or nearly)", units(R, keep=lambda r: r[4] < SMALL and r[6] <= c))
    say("more sounds", units(R, keep=lambda r: r[4] < SMALL and r[6] > c))
    say("false split: 6 to 10.5 h against 10.5 to 15 h", units(R, keep=lambda r: r[4] < SMALL and r[3] < 15, half=lambda h: h < 10.5))
    say("false split: 18 to 21 h against 21 to 24 h", units(R, keep=lambda r: r[4] < SMALL and r[3] >= 18, half=lambda h: h < 21))
    print("\nmean interval by solar hour, below 0.8 s, against the deployment")
    S = [r for r in R if r[4] < SMALL]
    base = {k: np.mean([np.log(r[4]) for r in S if r[0] == k]) for k in {r[0] for r in S}}
    for a, b in ((6, 9), (9, 12), (12, 15), (18, 20), (20, 22), (22, 24)):
        v = [np.log(r[4]) - base[r[0]] for r in S if a <= r[3] < b]
        print(f"  {a:2d} to {b:2d} h  {100 * (np.exp(np.mean(v)) - 1):+.1f}%  ({len(v)} pieces)")
    print("\nare two whales of one day alike, and does the clock explain it? 1 the same, 0 as strangers")
    alike(S)


def alike(S, draws=2000):
    dep = np.array([r[0] for r in S])
    y = np.array([np.log(r[4]) for r in S])
    t = np.array([np.datetime64(r[8]) for r in S]).astype("datetime64[s]").astype(float) / 3600
    h = np.array([r[3] for r in S])
    week = np.unique([f"{r[1]} {(r[2] - np.datetime64('2005-01-03')).astype(int) // 7}" for r in S], return_inverse=True)[1]
    e = y - np.array([y[dep == d].mean() for d in dep])
    cut = np.digitize(h, [9, 12, 15, 20, 22])
    f = e - np.array([e[(cut == c) & (week != w)].mean() for c, w in zip(cut, week)])       # the clock taken out, learnt from other weeks
    site = np.array([r[1] for r in S])
    i, j = np.triu_indices(len(S), 1)
    gap = abs(t[i] - t[j])
    near = site[i] == site[j]
    for name, k in (("1 to 3 hours apart", near & (gap >= 1) & (gap < 3)), ("3 to 18 hours apart", near & (gap >= 3) & (gap < 18)),
                    ("1 to 7 days apart, hour within 2", near & (gap >= 18) & (gap < 24 * 7.5) & (np.minimum(gap % 24, 24 - gap % 24) <= 2))):
        a, b = i[k], j[k]
        if len(a) < 10:
            print(f"  {name:34s} only {len(a)} pairs")
            continue
        def r(z, c):
            return (c[week[a]] * z[a] * z[b]).sum() / (c[week[a]] * (z[a] ** 2 + z[b] ** 2) / 2).sum()
        one = np.ones(week.max() + 1)
        rng = np.random.default_rng(0)
        B = np.array([[r(z, c) for z in (e, f)] for c in (np.bincount(rng.integers(len(one), size=len(one)), minlength=len(one)).astype(float) for _ in range(draws))])
        q = np.nanpercentile(B, [2.5, 97.5], axis=0)
        print(f"  {name:34s} {r(e, one):+.2f} ({q[0, 0]:+.2f} to {q[1, 0]:+.2f}), without the clock {r(f, one):+.2f} ({q[0, 1]:+.2f} to {q[1, 1]:+.2f}), {len(a)} pairs in {len(np.unique(week[a]))} weeks")


if __name__ == "__main__":
    {"supply": supply, "worlds": worlds, "score": score}[sys.argv[1]]()
