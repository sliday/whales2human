"""Do two neighbouring whales change course together? Second look, with the error of the bearing modelled.

    python3 -I experiments/unseen-turns/again.py fit             one whale at a time: real movement and bearing error
    python3 -I experiments/unseen-turns/again.py plant [N]       copied turns hidden in made-up whales, N runs
    python3 -I experiments/unseen-turns/again.py hide [N]        copied turns hidden in the real scatter, real neighbours scrambled
    python3 -I experiments/unseen-turns/again.py score           the planned score, once

Reads fine-*.csv beside it, made by rebuild.py from the public recordings. Needs numpy, `fit` also scipy. Every rule is in plan-2.md."""
import csv
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STEP, MEMORY, DELAY = 30.0, 120.0, 60.0        # s
PRIOR, CLIP, FREE = 3.0, 3.0, 100.0            # windows of prior for a whale's own scatter; clip in sd; variance left to its lasting course
# single-whale fit: lasting and turning in m2/s2, bearing error over tens of seconds (degrees, s), error of one click (degrees)
FIT = {"2017-2018": dict(lasting=0.367, turning=0.458, slow=1.043, over=15.7, click=0.05),
       "2018-2019": dict(lasting=0.275, turning=0.267, slow=0.752, over=26.8, click=1.04),
       "2019-2020": dict(lasting=0.219, turning=0.129, slow=0.671, over=20.7, click=1.45)}


def kernel(T, du=2.5):
    """Weights of a line fitted to bearings over T seconds: what it takes from the movement, what from the bearing error."""
    u = np.arange(du / 2, T, du)
    g = 6 * u * (T - u)
    return u, g / g.sum(), 12 * (u - T / 2) / T ** 3 * du


def moving(T, lag, memory):
    u, g, _ = kernel(T)
    return g @ np.exp(-abs(u[:, None] - u[None] - lag) / memory) @ g


def erring(T, lag, slow, over, click, rate=1.5, du=2.5):
    """Covariance of the fitted bearing rate, (rad/s)2: an error that lasts, and one new with every click."""
    u, _, w = kernel(T)
    d = abs(u[:, None] - u[None] - lag)
    own = np.radians(click) ** 2 * (w @ (d < du / 2) @ w) / (rate * du) if lag < T else 0.0
    return np.radians(slow) ** 2 * (w @ np.exp(-d / over) @ w) + own


def fit():
    """One whale at a time: covariance of its speed with itself, for lines over 30 to 180 s, three groups of range, lags to 420 s."""
    from scipy.optimize import least_squares
    rows = defaultdict(list)
    for r in csv.DictReader(open(HERE / "fine-steps.csv")):
        rows[r["season"]].append([float(r[k]) for k in ("window_s", "lag_s", "covariance", "error", "range")])
    for season, d in rows.items():
        d = np.array(d)
        def off(q, memory):
            lasting, turning, slow, over, click = np.exp(q)
            m = {(T, L): (moving(T, L, memory), erring(T, L, slow, over, click)) for T, L in {(x[0], x[1]) for x in d}}
            return np.array([(lasting + turning * m[T, L][0] + r * r * m[T, L][1] - c) / e for T, L, c, e, r in d])
        for memory in (30.0, 60.0, 120.0, 240.0):
            z = least_squares(off, np.log([.25, .3, .5, 15, .5]), args=(memory,), loss="soft_l1", bounds=(np.log([.01, .001, .01, 1, .05]), np.log([2, 8, 5, 200, 3])), max_nfev=60)
            print(f"{season} memory of a turn {memory:4.0f} s: lasting %.3f, turning %.3f m2/s2; bearing error %.3f degrees over %.1f s, %.2f per click; misfit {z.cost:.1f}" % tuple(np.exp(z.x)), flush=True)


def load():
    rows, pairs = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open(HERE / "fine-windows.csv")):
        rows[r["season"], r["station_day"], r["recording"]].append(r)
    for r in csv.DictReader(open(HERE / "fine-pairs.csv")):
        pairs[r["recording"]].append((int(r["whale_a"]), int(r["whale_b"]), float(r["degrees_apart"])))
    out = []
    for (season, day, rec), w in sorted(rows.items()):
        who = defaultdict(list)
        for r in w:
            who[int(r["whale"])].append([float(r[k]) for k in ("window", "speed", "bearing", "range")])
        who = {k: np.array(v) for k, v in who.items() if len(v) >= 3}
        out.append(dict(rec=rec, day=day, season=season, w=who, pairs=[p for p in pairs[rec] if p[0] in who and p[1] in who]))
    return [f for f in out if f["pairs"]]


def encounters(files):
    """Station-days up to three days apart at one site are one encounter."""
    out, last = {}, {}
    for d in sorted({f["day"] for f in files}):
        t = date(int(d[3:7]), int(d[7:9]), int(d[9:])).toordinal()
        name, before = last.get(d[:3], (d, -9))
        out[d] = name if t - before <= 3 else d
        last[d[:3]] = out[d], t
    return np.array([out[f["day"]] for f in files])


class Season:
    """Covariances by lag in windows, for one season."""
    def __init__(self, season, turning=None):
        p = FIT[season]
        self.lasting, self.turning = p["lasting"], p["turning"] if turning is None else turning
        lags = np.arange(40) * STEP
        self.turn = p["turning"] * np.array([moving(STEP, x, MEMORY) for x in lags])
        self.error = np.array([erring(STEP, x, p["slow"], p["over"], p["click"]) for x in lags])


def apart(k, m):
    return np.minimum(abs(k[:, None] - m[None]).astype(int), 39)


def prepare(files, degrees=0.0, limit=np.inf, side=None, everyone=False):
    """Everything that does not depend on the speeds. degrees: least difference of the two bearings. side: +1 same side of the recorder, -1 opposite."""
    sea, out = {s: Season(s) for s in FIT}, []
    for f in files:
        s, whales, links = sea[f["season"]], {}, []
        for q, x in f["w"].items():
            k, a, r = x[:, 0], x[:, 2], x[:, 3]
            whales[q] = dict(k=k, a=a, r=r, move=np.cos(a[:, None] - a[None]) * (s.turn[apart(k, k)] + FREE * s.lasting),
                             err=np.outer(r, r) * s.error[apart(k, k)], place=np.mean(r * np.exp(1j * a)),
                             step=np.flatnonzero(np.diff(k) == 1), sd=(s.lasting + s.turn[0] + r ** 2 * s.error[0]) ** 0.5)
            i = whales[q]["step"]
            c = np.cos(np.angle(np.exp(1j * (a[1:] - a[:-1]))))
            whales[q]["expect"] = ((r[1:] ** 2 + r[:-1] ** 2) * s.error[0] - 2 * r[1:] * r[:-1] * s.error[1] + 2 * s.turn[0] - 2 * c * s.turn[1])[i]
        near = defaultdict(list)
        for a, b, d in f["pairs"]:
            turn = np.cos(np.angle(whales[a]["place"]) - np.angle(whales[b]["place"]))
            if turn <= np.cos(np.radians(degrees)) and max(np.median(whales[a]["r"]), np.median(whales[b]["r"])) < limit and (side is None or turn * side > 0):
                gap = abs(whales[a]["place"] - whales[b]["place"])
                near[a].append((gap, b))
                near[b].append((gap, a))
        for i, v in near.items():
            for _, j in sorted(v)[:None if everyone else 1]:
                x, y = whales[i], whales[j]
                c = np.cos(x["a"][:, None] - y["a"][None])
                late = (x["k"][:, None] - y["k"][None]) * STEP
                links.append((i, j, c, late, np.outer(x["r"], y["r"]) * s.error[apart(x["k"], y["k"])]))
        out.append(dict(whales=whales, links=links, sea=s))
    return out


def follow(late, delay=DELAY):
    return np.exp(-abs(late - delay) / MEMORY)


def parts(ready, speeds, delay=DELAY):
    """Per recording: products of the two whales with a common turn and with a common bearing error, and what each is expected to give."""
    out = np.zeros((len(ready), 5))
    for n, f in enumerate(ready):
        z = {}
        for q in {q for x in f["links"] for q in x[:2]}:
            w, y = f["whales"][q], speeds[n][q]
            own = (PRIOR + (np.diff(y)[w["step"]] ** 2 / w["expect"]).sum()) / (PRIOR + len(w["step"]))    # this whale's own scatter
            y = np.clip(y, -CLIP * w["sd"] * max(own, 1) ** 0.5, CLIP * w["sd"] * max(own, 1) ** 0.5)
            m = np.linalg.inv(w["move"] + own * w["err"] + 1e-9 * np.eye(len(y)))
            h = (PRIOR + y @ m @ y) / (PRIOR + len(y) - 1.5)                  # and how well the whole model fits it
            z[q] = m / h, m @ y / h
        for i, j, c, late, e in f["links"]:
            k = f["sea"].turning * c * follow(late, delay)
            (mi, zi), (mj, zj) = z[i], z[j]
            a, b = mi @ k @ mj, mi @ e @ mj
            out[n] += zi @ k @ zj, zi @ e @ zj, (a * k).sum(), (a * e).sum(), (b * e).sum()
    return out


def solve(s):
    """Share of the turning that is common, with a common bearing error allowed for."""
    k, e, kk, ke, ee = np.moveaxis(s, -1, 0)
    return (k * ee - e * ke) / (kk * ee - ke ** 2)


def interval(p, unit, reps=2000, seed=0):
    u, i = np.unique(unit, return_inverse=True)
    s = np.array([np.bincount(i, p[:, q], len(u)) for q in range(5)]).T
    k = np.random.default_rng(seed).integers(len(u), size=(reps, len(u)))
    return solve(s.sum(0)), *np.percentile(solve(s[k].sum(1)), [2.5, 97.5])


# ------------------------------------------------------------------ made-up whales
def world(files, ready, rng, copies, size=1.0, lasting=True, scatter=None, tail=5.0):
    """Speeds of made-up whales at the real places and moments. copies as in plan.md. scatter: each whale's own size of bearing error."""
    out, course = [], {}
    for n, (f, g) in enumerate(zip(files, ready)):
        s, ids = g["sea"], sorted(g["whales"])
        turning, m, late = s.turning * size, 40, int(DELAY // STEP)
        keep = np.exp(-STEP / MEMORY)
        x = rng.normal(0, turning ** 0.5, (len(ids), m + late, 2))
        for t in range(1, m + late):
            x[:, t] = keep * x[:, t - 1] + (1 - keep ** 2) ** 0.5 * x[:, t]
        if copies == "together":
            x[:] = x[:1].copy()
        elif copies:
            place = np.array([g["whales"][q]["place"] for q in ids])
            gap = np.full((len(ids), len(ids)), np.inf)
            for a, b, _ in f["pairs"]:
                a, b = ids.index(a), ids.index(b)
                gap[a, b] = gap[b, a] = abs(place[a] - place[b])
            near, mine = gap.argmin(1), x.copy()
            has = np.isfinite(gap.min(1))
            for t in range(late, m + late):
                x[has, t] = copies * x[near[has], t - late] + (1 - copies ** 2) ** 0.5 * mine[has, t]
        c = course.setdefault(f["day"], rng.normal(0, s.lasting ** 0.5, 2))
        new = {}
        for q, i in zip(ids, range(len(ids))):
            w = g["whales"][q]
            v = x[i, late + w["k"].astype(int)] + (c if lasting else 0)
            y = -np.sin(w["a"]) * v[:, 0] + np.cos(w["a"]) * v[:, 1]
            if scatter is not None:
                e = np.linalg.cholesky(scatter[n][q] * w["err"] + 1e-9 * np.eye(len(y))) @ rng.normal(size=len(y))
                y = y + e * ((tail - 2) / rng.chisquare(tail, len(y))) ** 0.5
            new[q] = y
        out.append(new)
    return out


def own_scatter(files, ready):
    """Each real whale's own size of bearing error, for the made-up whales."""
    out = []
    for f, g in zip(files, ready):
        out.append({q: (PRIOR + (np.diff(f["w"][q][:, 1])[w["step"]] ** 2 / w["expect"]).sum()) / (PRIOR + len(w["step"])) for q, w in g["whales"].items()})
    return out


def real(files):
    return [{q: x[:, 1] for q, x in f["w"].items()} for f in files]


def scrambled(files, rng):
    """Real tracks, each whale's whole track kept or mirrored by a coin. Its scatter stays, what it shares with others goes."""
    return [{q: x[:, 1] * rng.choice([-1, 1]) for q, x in f["w"].items()} for f in files]


def hidden(files, ready, own, rng, mode, copies, size):
    if mode == "plant":
        return world(files, ready, rng, copies, size, True, own)
    y = scrambled(files, rng)
    if copies == 0:
        return y
    add = world(files, ready, rng, copies, size, False)
    return [{q: v[q] + w[q] for q in v} for v, w in zip(y, add)]


def one(a):
    global DATA
    mode, case, copies, size, n = a
    if "DATA" not in globals():
        files = load()
        ready = prepare(files)
        DATA = files, ready, own_scatter(files, ready), encounters(files)
    files, ready, own, unit = DATA
    return interval(parts(ready, hidden(files, ready, own, np.random.default_rng([2028, mode == "hide", case, n]), mode, copies, size)), unit, 400, n)


def trials(mode, runs):
    files = load()
    print(f"{mode}: {len(files)} recordings, {len(set(encounters(files)))} encounters, {runs} runs each. 'Seen': 95% interval above 0")
    print("copied      turns        average    sd    seen   95% of runs")
    with ProcessPoolExecutor() as pool:
        for case, (copies, size) in enumerate(((0, 1), (0.3, 1), (0.5, 1), (0.8, 1), ("together", 1), (0.5, 0.5), (0.8, 0.5))):
            r = np.array(list(pool.map(one, [(mode, case, copies, size, n) for n in range(runs)], chunksize=10)))
            print(f"{copies if isinstance(copies, str) else format(copies, '.0%'):10s}  {'as fitted' if size == 1 else 'half':10s}  {r[:, 0].mean():+.3f}   {r[:, 0].std():.3f}  {(r[:, 1] > 0).mean():4.0%}   {np.percentile(r[:, 0], 2.5):+.2f} to {np.percentile(r[:, 0], 97.5):+.2f}", flush=True)


# ------------------------------------------------------------------ the score
def show(label, p, unit):
    g = p[:, 2] > 0
    v, lo, hi = interval(p[g], unit[g])
    print(f"{label:46s} {v:+.3f} ({lo:+.3f} to {hi:+.3f})  {g.sum()} recordings, {len(set(unit[g]))} encounters", flush=True)
    return v


def score():
    files = load()
    unit, speeds = encounters(files), real(files)
    p = parts(prepare(files), speeds)
    v = show("all three seasons (the planned score)", p, unit)
    rng, ready = np.random.default_rng(2029), prepare(files)
    s = np.array([solve(parts(ready, scrambled(files, rng)).sum(0)) for _ in range(1000)])
    print(f"  tracks mirrored by a coin, 1,000 times: 95% within {np.percentile(s, 2.5):+.3f} to {np.percentile(s, 97.5):+.3f}, {np.mean(s >= v):.1%} as high as the real one")
    print("planned attempts to break it")
    show("  bearings at least 15 degrees apart", parts(prepare(files, 15.0), speeds), unit)
    load_of = {u: p[unit == u, 2].sum() for u in set(unit)}
    heavy = sorted(load_of, key=load_of.get)[::-1]
    for q in (1, 2):
        g = ~np.isin(unit, heavy[:q])
        show(f"  without {', '.join(heavy[:q])}", p[g], unit[g])
    season = np.array([f["season"] for f in files])
    for x in FIT:
        show(f"  {x} alone", p[season == x], unit[season == x])
    show("  both whales within 2.5 km", parts(prepare(files, limit=2500.0), speeds), unit)
    show("  same side of the recorder", parts(prepare(files, side=1), speeds), unit)
    show("  opposite sides", parts(prepare(files, side=-1), speeds), unit)
    print("described, not judged")
    show("  every neighbour, not only the nearest", parts(prepare(files, everyone=True), speeds), unit)
    for d in (0.0, 120.0, 240.0):
        show(f"  a turn copied {d:.0f} s later", parts(prepare(files), speeds, d), unit)
    q = p.sum(0)
    print(f"  without allowing for a common bearing error     {q[0] / q[2]:+.3f};  common bearing error itself {(q[1] * q[2] - q[0] * q[3]) / (q[2] * q[4] - q[3] ** 2):+.3f}")


if __name__ == "__main__":
    what = (sys.argv + ["score"])[1]
    if what == "fit":
        fit()
    elif what in ("plant", "hide"):
        trials(what, int(sys.argv[2]) if len(sys.argv) > 2 else 400)
    else:
        score()
