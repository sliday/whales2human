"""Who tells more about the next hunting whale: instruments at the same spot or whales heard earlier? plan.md

    python3 forecast.py HOURS.csv PACE.csv COURSE.csv              the planned score
    python3 forecast.py HOURS.csv PACE.csv COURSE.csv planted      a pace that follows one of the instruments, as strong as the real likeness: would it be found?

pace     logarithm of the median interval between clicks, less the mean of the season at the recorder
course   sideways drift of the bearing over its error, between -3 and 3
earlier  mean of all whales heard 0.2 to 1.5 hours before, 15 degrees away or more. For course each counts by the cosine of the angle between the two bearings.
instruments  echosounder, thermometer, clock, and for pace the noise and the loudness of the whale. Straight line and bend of the ranks of each, now, as a mean of
         three hours, and for the temperature as a change in a day. For course each of them turns or lengthens the common course.
Every forecast is a ridge regression. Its strength is chosen by eight folds of weeks within the training weeks. Every week is foretold from the others. A week weighs by
the square root of its whales. Intervals: whole weeks drawn again."""
import csv
import sys

import numpy as np

GRID = (1, 3, 10, 30, 100, 300, 1000, 1e9)
LO, HI, APART, REPS = 0.2, 1.5, 15.0, 10000
ECHO = "deep38 mid38 top38 depth38 deep125 mid125 depth125".split()


def read(path):
    r = list(csv.DictReader(open(path)))
    return {k: np.array([q[k] for q in r]) if k in ("season", "recording") else np.array([float(q[k] or "nan") for q in r]) for k in r[0]}


def bend(x):
    x = np.where(np.isfinite(x), x, np.nanmedian(x))
    r = (np.argsort(np.argsort(x, kind="stable"), kind="stable") + 0.5) / len(x) * 2 - 1
    return np.stack([r, r**2 - 1 / 3], 1)


def instruments(D, H):
    """D whales of one season, H hours of that season. Also returns which whales have an echosounder within 1.5 hours"""
    h, e = D["hour"], H["hour"]
    a = (h % 24) * np.pi / 12
    F = dict(clock=np.stack([np.cos(a), np.sin(a), np.cos(2 * a), np.sin(2 * a)], 1))
    three = [(e >= x - 3) & (e <= x) for x in h]
    F["echosounder"] = np.concatenate([bend(y) for k in ECHO for y in (np.interp(h, e, H[k]), np.array([H[k][m].mean() if m.any() else np.nan for m in three]))], 1)
    now = np.interp(h, e, H["celsius"])
    F["thermometer"] = np.concatenate([bend(now), bend(now - np.interp(h - 24, e, H["celsius"]))], 1)
    if "snr" in D:
        F["noise and loudness"] = np.concatenate([bend(D["noise"]), bend(D["snr"])], 1)
    return F, np.array([abs(e - x).min() < 1.5 for x in h])


def before(h, b, v, course, lo=LO, hi=HI, apart=APART):
    gap, a = h[:, None] - h, b[:, None] - b
    k = (gap >= lo) & (gap <= hi) & (abs((a + 180) % 360 - 180) >= apart)
    c = np.cos(np.radians(a)) if course else np.ones(a.shape)
    return np.array([(v[m] * c[i, m]).mean() if m.any() else np.nan for i, m in enumerate(k)])


def ridge(X, y, w, strength):
    W = w[:, None]
    return np.linalg.solve((X * W).T @ X + strength * np.eye(X.shape[1]), (X * W).T @ y)


def foretell(y, X, week, w):
    """error for every whale from weights that never saw its week"""
    e = np.empty(len(y))
    for u in np.unique(week):
        t = week != u
        f = np.unique(week[t], return_inverse=True)[1] % 8
        s = [sum((w[t][f == k] * (y[t][f == k] - X[t][f == k] @ ridge(X[t][f != k], y[t][f != k], w[t][f != k], g)) ** 2).sum() for k in range(8)) for g in GRID]
        e[~t] = y[~t] - X[~t] @ ridge(X[t], y[t], w[t], GRID[int(np.argmin(s))])
    return e


def table(path, H, what, make=None, **kind):
    """seasons put together: outcome, earlier whales, instruments, week"""
    D, out = read(path), []
    for n, s in enumerate(sorted(set(D["season"]))):
        d = {k: v[D["season"] == s] for k, v in D.items()}
        F, ok = instruments(d, {k: v[H["season"] == s] for k, v in H.items() if k != "season"})
        course = what == "course"
        y = d["z"] if course else np.log(d["pace"])
        if make:
            y = make(F, d)
        early = before(d["hour"], d["bearing"], y if course else y - y.mean(), course, **kind)
        if course:
            r = np.radians(d["bearing"])
            Q = np.stack([-np.sin(r), np.cos(r)], 1)
            F = {"one fixed course": Q, **{k: np.concatenate([v[:, [j]] * Q for j in range(v.shape[1])], 1) for k, v in F.items()}}
        m = ok & np.isfinite(early)
        if m.sum() < 5:
            continue
        week = (d["hour"][m] // 168).astype(int)
        i = np.unique(week, return_inverse=True)[1]
        w = 1 / np.sqrt(np.bincount(i))[i]
        less = (lambda x: x[m]) if course else (lambda x: x[m] - np.average(x[m], 0, w))
        out.append(dict(y=less(y) / y[m].std(), early=early[m] / y[m].std(), F={k: less(v) for k, v in F.items()}, week=week * 10 + n, season=np.full(m.sum(), s)))
    F = {k: np.concatenate([o["F"][k] for o in out]) for k in out[0]["F"]}
    return {k: np.concatenate([o[k] for o in out]) for k in ("y", "early", "week", "season")}, F


def errors(T, F):
    y, week = T["y"], T["week"]
    i = np.unique(week, return_inverse=True)[1]
    w = 1 / np.sqrt(np.bincount(i))[i]
    p, every = T["early"][:, None], np.concatenate(list(F.values()), 1)
    X = {**F, "all instruments": every, "earlier whales": p, "both": np.c_[every, 30 * p]}                # 30: the one weight of the whales is hardly shrunk
    return {"usual": y, **{k: foretell(y, v, week, w) for k, v in X.items()}}


def against(e, a, b, week, level, keep=None):
    k = slice(None) if keep is None else keep
    u, i = np.unique(week[k], return_inverse=True)
    w = 1 / np.sqrt(np.bincount(i))[i]
    r = np.r_[[np.arange(len(u))], np.random.default_rng(0).integers(len(u), size=(REPS, len(u)))]
    q = np.bincount(i, w * e[a][k] ** 2)[r].sum(1) / np.bincount(i, w * e[b][k] ** 2)[r].sum(1) - 1
    return q[0], *np.percentile(q[1:], [50 - level / 2, 50 + level / 2])


def show(name, T, F, level=97.5):
    e = errors(T, F)
    text = lambda a, b, **k: "{:+.1%} ({:+.1%} to {:+.1%})".format(*against(e, a, b, T["week"], level, **k))
    print(f"{name}: {len(T['y'])} whales with an earlier one, {len(np.unique(T['week']))} weeks, " + ", ".join(f"{s} {(T['season'] == s).sum()}" for s in np.unique(T["season"])))
    for k in e:
        if k != "usual":
            print(f"   {k:20s} against the usual value  {text(k, 'usual')}")
    print(f"   earlier whales beyond all instruments     {text('both', 'all instruments')}")
    for s in np.unique(T["season"]):
        k = T["season"] == s
        print(f"      {s}: all instruments {text('all instruments', 'usual', keep=k)}, earlier whales beyond them {text('both', 'all instruments', keep=k)}")
    return e


SHARE = 0.4


def planted(hours, path):
    H = read(hours)

    def follows(kind, j):
        def make(F, d):
            x = F[kind][:, j]
            return np.sqrt(SHARE) * (x - x.mean()) / x.std() + np.sqrt(1 - SHARE) * rng.normal(size=len(x))
        return make

    def hidden(F, d):
        k = np.unique(d["hour"] // 2, return_inverse=True)[1]
        return np.sqrt(SHARE) * rng.normal(size=k.max() + 1)[k] + np.sqrt(1 - SHARE) * rng.normal(size=len(k))

    cases = {"strength near the bottom": follows("echosounder", 0), "depth of the echo, three hours": follows("echosounder", 14), "temperature": follows("thermometer", 0),
             "a cause of two hours that no instrument sees": hidden}
    for name, make in cases.items():
        r = []
        for seed in range(10):
            rng = np.random.default_rng(seed)
            T, F = table(path, H, "pace", make)
            e = errors(T, F)
            r.append((against(e, "all instruments", "usual", T["week"], 95), against(e, "both", "all instruments", T["week"], 95)))
        a, b = (np.array([x[k] for x in r]) for k in (0, 1))
        print(f"{name:46s} instruments {np.median(a[:, 0]):+.0%} ({a[:, 0].min():+.0%} to {a[:, 0].max():+.0%} in ten runs), whales beyond them {np.median(b[:, 0]):+.0%} "
              f"({b[:, 0].min():+.0%} to {b[:, 0].max():+.0%}), below 0 with their interval in {(b[:, 2] < 0).sum()} of 10")


if __name__ == "__main__":
    if sys.argv[4:] == ["planted"]:
        planted(*sys.argv[1:3])
    else:
        H = read(sys.argv[1])
        for what, path in zip(("pace", "course"), sys.argv[2:4]):
            show(what, *table(path, H, what))
