"""Could the ADEON tables have shown a whale following its neighbour's turn? And how much of a whale's lasting course is shared?

    python3 -I experiments/unseen-turns/score.py turns           one whale at a time: scatter, slow turning, lasting course
    python3 -I experiments/unseen-turns/score.py plant [N]       copied turns hidden in made-up whales, N runs (about 1.5 s each)
    python3 -I experiments/unseen-turns/score.py calibrate [N]   made-up whales with a known shared part
    python3 -I experiments/unseen-turns/score.py share           the planned score

Reads only tables that experiments/adeon already holds. Needs numpy. Every rule and constant is in plan.md."""
import csv
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

ADEON = Path(__file__).resolve().parent.parent / "adeon"
SEASONS = {"2017-2018": ("season", 60), "2019-2020": ("heading", 30)}       # table, seconds per window
SHARED = {"2017-2018": 0.42, "2019-2020": 0.173}                            # m2/s2 per axis, published by T-1522 and T-1254
LAGS = {"2017-2018": (120, 180, 240), "2019-2020": (60, 90, 120, 150, 180, 210, 240)}   # s, never the adjacent window
MEMORY, DELAY = 120.0, 60                                                   # s: how long a turn lasts, how late it is copied
FLOOR = 500.0                                                               # m, ranges below count as this in the weights


def axis(a):
    return np.stack([-np.sin(a), np.cos(a)], -1)


def load(season, degrees=0.0):
    """Recordings with speed, error, bearing, range [whale, window], NaN when missing, and which whales count as a pair."""
    name, step = SEASONS[season]
    rows, pairs = defaultdict(list), defaultdict(list)
    with open(ADEON / f"{name}-windows.csv") as f:
        for r in csv.DictReader(f):
            rows[r["recording"]].append(r)
    with open(ADEON / f"{name}-pairs.csv") as f:
        for r in csv.DictReader(f):
            if float(r["degrees_apart"]) >= degrees:
                pairs[r["recording"]].append((int(r["whale_a"]), int(r["whale_b"])))
    out = []
    for rec in sorted(rows):
        w = rows[rec]
        n, m = max(int(r["whale"]) for r in w) + 1, int(w[0]["windows"])
        v, ok = np.full((4, n, m), np.nan), np.zeros((n, n), bool)
        for r in w:
            v[:, int(r["whale"]), int(r["window"])] = [float(r[k]) for k in ("speed", "error", "bearing", "range")]
        for a, b in pairs[rec]:
            if max(a, b) < n:
                ok[a, b] = ok[b, a] = True
        out.append(dict(rec=rec, day=w[0]["station_day"], season=season, step=step, v=v, ok=ok))
    return out


def encounters(files):
    """Station-days up to three days apart at one site are one encounter."""
    out, last = {}, {}
    for d in sorted({f["day"] for f in files}):
        t = date(int(d[3:7]), int(d[7:9]), int(d[9:])).toordinal()
        name, before = last.get(d[:3], (d, -9))
        out[d] = name if t - before <= 3 else d
        last[d[:3]] = out[d], t
    return np.array([out[f["day"]] for f in files])


def ratio(unit, num, den, reps=2000, seed=0):
    """Ratio of sums and its 95% interval from drawing whole units again."""
    u, i = np.unique(unit, return_inverse=True)
    n, d = np.bincount(i, num), np.bincount(i, den)
    k = np.random.default_rng(seed).integers(len(u), size=(reps, len(u)))
    return n.sum() / d.sum(), *np.percentile(n[k].sum(1) / d[k].sum(1), [2.5, 97.5])


# ------------------------------------------------------------------ one whale at a time
def memory(files, speeds=None, reps=1000):
    """Covariance of a whale's speed with itself by lag, the split into lasting course and slow turning, and its upper limit."""
    step, days = files[0]["step"], sorted({f["day"] for f in files})
    lags = np.arange(0, 421, step)
    num, den = np.zeros((2, len(days), len(lags)))
    for n, f in enumerate(files):
        s, d = f["v"][0] if speeds is None else speeds[n], days.index(f["day"])
        for q in range(min(len(lags), s.shape[1])):
            x = s[:, :s.shape[1] - q] * s[:, q:]
            num[d, q] += np.nansum(x)
            den[d, q] += np.isfinite(x).sum()
    k = np.random.default_rng(0).integers(len(days), size=(reps, len(days)))
    c, draws = num.sum(0) / den.sum(0), num[k].sum(1) / den[k].sum(1)
    use = lags >= 2 * step                                                  # neighbouring windows share smoothed bearings
    a, w = np.c_[np.ones(use.sum()), np.exp(-lags[use] / MEMORY)], np.sqrt(den.sum(0)[use])
    fit = lambda y: positive(a * w[:, None], y[use] * w)
    parts = fit(c)
    return lags, c, den.sum(0), parts, np.percentile([fit(y)[1] for y in draws], 95)


def positive(a, y):
    """Least squares for two unknowns that cannot be negative."""
    x = np.linalg.lstsq(a, y, rcond=None)[0]
    if (x >= 0).all():
        return x
    one = [max(a[:, k] @ y / (a[:, k] @ a[:, k]), 0) for k in (0, 1)]
    cost = [((y - a[:, k] * one[k]) ** 2).sum() for k in (0, 1)]
    return np.array([one[0], 0.0]) if cost[0] <= cost[1] else np.array([0.0, one[1]])


def scatter(files, bins=6):
    """Mean square speed by range, and half the mean square step between neighbouring windows."""
    s, e, r = (np.concatenate([f["v"][k].ravel() for f in files]) for k in (0, 1, 3))
    g = np.isfinite(s)
    s, e, r = s[g], e[g], r[g]
    edge = np.quantile(r, np.linspace(0, 1, bins + 1))
    half, at = [], []
    for f in files:
        d = np.diff(f["v"][0], axis=1) ** 2 / 2
        g = np.isfinite(d)
        half.append(d[g])
        at.append(f["v"][3][:, :-1][g])
    half, at = np.concatenate(half), np.concatenate(at)
    return [(r[m].mean(), (s[m] ** 2).mean(), half[(at >= a) & (at <= b)].mean(), (e[m] ** 2).mean())
            for a, b in zip(edge[:-1], edge[1:]) for m in [(r >= a) & (r <= b)]]


# ------------------------------------------------------------------ made-up whales
def world(files, rng, model, turn, copies=0.0, lasting=None):
    """Shared course + own lasting course + slow turning + scatter, seen sideways at the real bearings, ranges and times.
    copies: share of a whale's turning that repeats what its nearest neighbour showed a minute ago; 'together': one turning for all."""
    out, course = [], {}
    own = model["own"] if lasting is None else lasting
    for f in files:
        _, e, a, r = f["v"]
        n, m = e.shape
        late, keep = DELAY // f["step"], np.exp(-f["step"] / MEMORY)
        c = course.setdefault(f["day"], rng.normal(0, model["shared"] ** 0.5, 2))
        x = rng.normal(0, turn ** 0.5, (n, m + late, 2))
        for t in range(1, m + late):
            x[:, t] = keep * x[:, t - 1] + (1 - keep ** 2) ** 0.5 * x[:, t]
        if copies == "together":
            x[:] = x[:1].copy()
        elif copies:
            near = nearest(f)
            mine, has = x.copy(), near >= 0
            for t in range(late, m + late):
                x[has, t] = copies * x[near[has], t - late] + (1 - copies ** 2) ** 0.5 * mine[has, t]
        v = c + rng.normal(0, own ** 0.5, (n, 1, 2)) + x[:, late:]
        z = rng.normal(size=(n, m + 1))
        z = (z[:, 1:] - model["theta"] * z[:, :-1]) / (1 + model["theta"] ** 2) ** 0.5
        rough = np.interp(np.nan_to_num(r, nan=2000.0), model["range"], np.maximum(model["square"] - model["shared"] - own - turn, 0.05))
        out.append(np.where(np.isfinite(e), (axis(a) * v).sum(-1) + z * rough ** 0.5, np.nan))
    return out


def nearest(f):
    """Index of the nearest eligible whale by the middle place of each track, -1 without one."""
    place = f["v"][3] * np.exp(1j * f["v"][2])
    place = np.array([np.nanmean(x) if np.isfinite(x).any() else np.nan for x in place])
    gap = abs(place[:, None] - place[None])
    gap[~f["ok"] | np.isnan(gap)] = np.inf
    return np.where(np.isfinite(gap.min(1)), gap.argmin(1), -1)


def model(files):
    """Numbers for the made-up whales, all from single whales except the published shared velocity."""
    s = files[0]["season"]
    _, c, _, (steady, turn), top = memory(files)
    rows = scatter(files)
    rough = c[0] - steady - turn
    rho = (c[1] - steady - turn * np.exp(-files[0]["step"] / MEMORY)) / rough  # neighbouring windows scatter opposite ways
    rho = np.clip(rho, -0.45, 0.0)
    return dict(shared=SHARED[s], own=max(steady - SHARED[s], 0.0), theta=(1 - (1 - 4 * rho ** 2) ** 0.5) / (-2 * rho) if rho < 0 else 0.0,
                range=[x[0] for x in rows], square=np.array([x[1] for x in rows]), turn=turn, top=top)


# ------------------------------------------------------------------ the published test of copied turns
def windows(files, lags, near_only=False, forward=False):
    """Rows: recording, whale a, whale b, window of a, window of b, cos of bearings, weights by listed error and by range."""
    out = []
    for n, f in enumerate(files):
        _, e, a, r = f["v"]
        seen, close = np.isfinite(e), nearest(f)
        for i, j in np.argwhere(f["ok"]):                                    # j first, i later
            if near_only and close[i] != j:
                continue
            for lag in lags:
                q = lag // f["step"]
                for k in np.flatnonzero(seen[j, :max(e.shape[1] - q, 0)] & seen[i, q:]):
                    w = 1 / ((e[j, k] ** 2 + 0.49) * (e[i, k + q] ** 2 + 0.49))
                    out.append((n, j, i, k, k + q, np.cos(a[j, k] - a[i, k + q]), w, 1e6 / (max(r[j, k], FLOOR) * max(r[i, k + q], FLOOR))))
    return np.array(out)


def turned(files, speeds, z, weight, reps=2000, seed=0):
    """Shared changes of course: each whale's own mean over the recording is taken off first."""
    n, j, i, k, t = (z[:, q].astype(int) for q in range(5))
    y = np.empty(len(z))
    for q in np.unique(n):
        x = speeds[q] - np.nansum(speeds[q], 1, keepdims=True) / np.maximum(np.isfinite(speeds[q]).sum(1, keepdims=True), 1)
        m = n == q
        y[m] = x[j[m], k[m]] * x[i[m], t[m]]
    day = np.array([f["day"] for f in files])[n]
    return ratio(day, z[:, weight] * z[:, 5] * y, z[:, weight] * z[:, 5] ** 2, reps, seed)


def plant(sets, runs):
    last = sets["2019-2020"]
    z = windows(last, (30, 60, 90, 120))
    print("published test on the real table: %+.4f (%+.4f to %+.4f), %d rows" % (*turned(last, [f["v"][0] for f in last], z, 6), len(z)))
    both = [f for s in sets.values() for f in s]
    parts = [windows(s, (60, 120) if k == "2017-2018" else (30, 60, 90, 120), True, True) for k, s in sets.items()]
    parts[1][:, 0] += len(sets["2017-2018"])
    sharp, models = np.concatenate(parts), {k: model(s) for k, s in sets.items()}
    print(f"{runs} runs each. 'Seen': interval above 0. Sharper: nearest neighbour first, both seasons, weights by range")
    print("size of real turns   copied        published test: mean, sd, seen      sharper test: mean, sd, seen")
    for q, size in enumerate(("turn", "top")):
        for c, copies in enumerate((0.0, 0.3, 0.5, 0.8, "together")):
            a, b = [], []
            for n in range(runs):
                rng = np.random.default_rng([2026, q, c, n])
                w = {k: world(s, rng, models[k], models[k][size], copies) for k, s in sets.items()}
                a.append(turned(last, w["2019-2020"], z, 6, 400, n))
                b.append(turned(both, w["2017-2018"] + w["2019-2020"], sharp, 7, 400, n))
            a, b = np.array(a), np.array(b)
            name = copies if copies == "together" else f"{copies:.0%}"
            print(f"{'as fitted' if size == 'turn' else 'upper limit':20s} {name:10s}  " + "   ".join(
                f"{x[:, 0].mean():+.4f} {x[:, 0].std():.4f} {(x[:, 1] > 0).mean():4.0%}        " for x in (a, b)), flush=True)


# ------------------------------------------------------------------ how much of the lasting course is shared
def triples(files, lags=None, near=None):
    """Rows: recording, whale j, whale i, window t, window t + lag, cos for j, cos for i itself, weight, range of i, distance."""
    out = []
    for n, f in enumerate(files):
        _, e, a, r = f["v"]
        seen, place = np.isfinite(e), r * np.exp(1j * a)
        for i, j in np.argwhere(f["ok"]):
            for lag in lags or LAGS[f["season"]]:
                q = lag // f["step"]
                m = max(e.shape[1] - q, 0)
                for k in np.flatnonzero(seen[j, :m] & seen[i, :m] & seen[i, q:q + m]):
                    out.append((n, j, i, k, k + q, np.cos(a[j, k] - a[i, k + q]), np.cos(a[i, k] - a[i, k + q]),
                                1e6 / (max(r[j, k], FLOOR) * max(r[i, k + q], FLOOR)), r[i, k + q], abs(place[i, k] - place[j, k])))
    return np.array(out)


def share(speeds, z, unit, keep=slice(None), reps=2000, seed=0):
    """Course shared with the neighbour, the whale's own lasting course and their ratio, with intervals over whole units."""
    z = z[keep]
    n, j, i, k, t = (z[:, q].astype(int) for q in range(5))
    now, me, later = (np.array([speeds[a][b, c] for a, b, c in zip(n, x, y)]) for x, y in ((j, k), (i, k), (i, t)))
    c, own, w = z[:, 5], z[:, 6], z[:, 7]
    u, q = np.unique(unit[n], return_inverse=True)
    s = np.array([np.bincount(q, w * x) for x in (c * now * later, c * c, own * me * later, own * own)])
    f = lambda x: np.array([x[0] / x[1], x[2] / x[3], (x[0] / x[1]) / (x[2] / x[3])])
    draw = np.random.default_rng(seed).integers(len(u), size=(reps, len(u)))
    return f(s.sum(1)), np.percentile(f(s[:, draw].sum(2)), [2.5, 97.5], axis=1).T, len(u), len(z)


def together(sets, speeds=None):
    """Both seasons as one list, windows numbered through."""
    files = [f for s in sets.values() for f in s]
    return files, [f["v"][0] for f in files] if speeds is None else speeds


def show(label, x):
    v, ci, units, rows = x
    print(f"{label:44s} neighbour {v[0]:+.3f} ({ci[0][0]:+.3f} to {ci[0][1]:+.3f})  itself {v[1]:+.3f} ({ci[1][0]:+.3f} to {ci[1][1]:+.3f})  "
          f"ratio {v[2]:+.2f} ({ci[2][0]:+.2f} to {ci[2][1]:+.2f})  {rows} rows, {units} units")


def calibrate(sets, runs):
    files, _ = together(sets)
    z, unit = triples(files), encounters(files)
    print(f"{runs} runs each: true ratio, mean estimate, interval holds the truth, interval above 1/2, interval below 1/2")
    for q, target in enumerate((0.25, 0.5, 0.75, 1.0)):
        rows = []
        for n in range(runs):
            rng, sp, top, low = np.random.default_rng([2027, q, n]), [], 0.0, 0.0
            for k, s in sets.items():
                m = model(s)
                steady = m["shared"] + m["own"] + m["turn"] * np.exp(-150 / MEMORY)
                m["shared"], own = target * steady, (1 - target) * steady
                sp += world(s, rng, m, 0.0, lasting=own)
            rows.append(share(sp, z, unit, reps=400, seed=n))
        r = np.array([(x[0][2], *x[1][2]) for x in rows])
        print(f"  {target:.2f}  {np.median(r[:, 0]):.2f}  {((r[:, 1] <= target) & (r[:, 2] >= target)).mean():.0%}  {(r[:, 1] > .5).mean():.0%}  {(r[:, 2] < .5).mean():.0%}", flush=True)


def strangers(files, z, rng):
    """The same rows with every neighbour replaced by a whale from another encounter of the same season and site."""
    group, out = encounters(files), []
    key = z[:, 0] * 10000 + z[:, 1] * 100 + z[:, 2]
    for q in np.unique(key):
        rows = z[key == q]
        n, i = int(rows[0, 0]), int(rows[0, 2])
        far = [m for m, f in enumerate(files) if group[m] != group[n] and f["season"] == files[n]["season"] and f["day"][:3] == files[n]["day"][:3]]
        if not far:
            continue
        m = far[rng.integers(len(far))]
        s, _, a, r = files[m]["v"]
        j, k, t = rng.integers(len(s)), rows[:, 3].astype(int), rows[:, 4].astype(int)
        g = k < s.shape[1]
        g[g] &= np.isfinite(s[j, k[g]])
        new = rows[g].copy()
        k, t, mine = k[g], t[g], files[n]["v"]
        new[:, 5] = np.cos(a[j, k] - mine[2][i, t])
        new[:, 7] = 1e6 / (np.maximum(r[j, k], FLOOR) * np.maximum(mine[3][i, t], FLOOR))
        out.append(np.c_[new, np.full(len(new), m), np.full(len(new), j)])
    return np.concatenate(out)


def stranger_ratio(files, speeds, z, rng):
    x = strangers(files, z, rng)
    now = np.array([speeds[int(m)][int(j), int(k)] for m, j, k in zip(x[:, 10], x[:, 11], x[:, 3])])
    n, i, k, t = (x[:, q].astype(int) for q in (0, 2, 3, 4))
    me, later = (np.array([speeds[a][b, c] for a, b, c in zip(n, i, y)]) for y in (k, t))
    c, own, w = x[:, 5], x[:, 6], x[:, 7]
    return ((w * c * now * later).sum() / (w * c * c).sum()) / ((w * own * me * later).sum() / (w * own * own).sum())


def planned(sets):
    files, speeds = together(sets)
    z, unit = triples(files), encounters(files)
    show("both seasons (the planned score)", share(speeds, z, unit))
    first = np.array([f["season"] for f in files])[z[:, 0].astype(int)] == "2017-2018"
    show("  2017-2018", share(speeds, z, unit, first))
    show("  2019-2020", share(speeds, z, unit, ~first))
    s = [stranger_ratio(files, speeds, z, np.random.default_rng(k)) for k in range(200)]
    real = share(speeds, z, unit, reps=2)[0][2]
    print(f"whales of other encounters instead: ratio {np.mean(s):+.2f} on average, 95% of 200 draws {np.percentile(s, 2.5):+.2f} to {np.percentile(s, 97.5):+.2f}, "
          f"{np.mean(np.array(s) >= real):.1%} as high as the real one")
    print("planned attempts to break it")
    wide = [f for k in sets for f in load(k, 15.0)]
    show("  at least 15 degrees apart", share(speeds, triples(wide), unit))
    load_of = np.bincount(np.unique(unit[z[:, 0].astype(int)], return_inverse=True)[1], z[:, 7])
    heavy = np.unique(unit[z[:, 0].astype(int)])[np.argsort(-load_of)]
    for q in (1, 2):
        show(f"  without {', '.join(heavy[:q])}", share(speeds, z, unit, ~np.isin(unit[z[:, 0].astype(int)], heavy[:q])))
    show("  whale and neighbour within 2.5 km range", share(speeds, z, unit, near_recorder(files, z, 2500.0)))
    show("  days as units", share(speeds, z, np.array([f["day"] for f in files])))


def near_recorder(files, z, limit):
    return np.array([files[int(n)]["v"][3][int(j), int(k)] < limit and r < limit for n, j, k, r in zip(z[:, 0], z[:, 1], z[:, 3], z[:, 8])])


def main():
    what, n = (sys.argv + ["turns"])[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100
    sets = {s: load(s) for s in SEASONS}
    if what == "turns":
        for k, s in sets.items():
            lags, c, m, (steady, turn), top = memory(s)
            print(f"{k}: windows of {s[0]['step']} s, m2/s2\n  lag, s     " + " ".join(f"{x:5d}" for x in lags) + "\n  covariance " + " ".join(f"{x:5.2f}" for x in c))
            print(f"  lasting course {steady:.3f}, slow turning {turn:.3f} (upper 95% limit {top:.3f}), scatter {c[0] - steady - turn:.3f}")
            for r, sq, half, err in scatter(s):
                print(f"    range {r:5.0f} m: mean square speed {sq:.2f}, half square step {half:.2f}, square of the listed error {err:.3f}")
    if what == "plant":
        plant(sets, n)
    if what == "calibrate":
        calibrate(sets, n)
    if what == "share":
        planned(sets)


if __name__ == "__main__":
    main()
