"""Do two hunting whales turn, dive or rise in the same minutes?

    python3 moves.py tracks.pkl [tracks.pkl ...] [--strangers] [--away 0.2 1.5] [--plant 0.1] [--table out.csv]

tracks.pkl are made by ../adeon/scan.py. One row per pair of whales of one recording whose bearings from the recorder differ by 15 degrees or
more, so that no echo of one whale can pose as the second: all echoes of a whale come from its own bearing.

turns     sideways speed in each minute, less the whale's own mean in the recording. Two whales that turn alike by the same change of velocity
          show it times the cosine of the angle between them. Given as a share of their own variance: 1 is the same turns, 0 none in common.
vertical  speed up or down in each minute, less what is usual at that depth, in units of its spread. The mean product of a pair is a correlation."""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adeon"))
import heading                                                             # noqa: E402

heading.STEP = 60.0
import vertical                                                            # noqa: E402

vertical.STEP = 60.0
APART, LEAST = 15.0, 4                                                     # degrees, minutes in common
LAGS = range(0, 6)


def bearing(x):
    a = np.radians(x["az"])
    return np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean()))


def usual(files):
    """vertical speed left after a cubic in depth, in units of its spread, site by site"""
    for s in sorted({f["station"] for f in files}):
        w = [m for f in files if f["station"] == s for m in f["minutes"]]
        a = np.array([p for m in w for p in m if np.isfinite(p[0])])
        if len(a) < 30:
            curve, spread = np.zeros(1), np.nan
        else:
            x = np.minimum(a[:, 1], 700) / 500
            curve = np.polyfit(x, a[:, 0], 3)
            spread = (a[:, 0] - np.polyval(curve, x)).std()
        for f in files:
            if f["station"] == s:
                f["rate"] = [np.array([(p[0] - np.polyval(curve, min(p[1], 700) / 500)) / spread if np.isfinite(p[0]) else np.nan for p in m]) for m in f["minutes"]]


def product(x, y, lag):
    """mean product of two series at this lag, both ways round, and the number of terms"""
    n = min(len(x), len(y))
    if n <= lag:
        return np.nan, 0
    z = [x[:n] * y[:n]] if lag == 0 else [x[:n - lag] * y[lag:n], y[:n - lag] * x[lag:n]]
    z = np.concatenate(z)
    z = z[np.isfinite(z)]
    return (z.mean(), len(z)) if len(z) else (np.nan, 0)


def mix(own, share, common, sd=None):
    """a share of the variance of a whale's movement becomes common"""
    if sd is None:
        sd = np.nanstd(own) if np.isfinite(own).any() else 0
    n = min(len(own), len(common))
    return np.sqrt(1 - share) * own[:n] + np.sqrt(share) * sd * common[:n]


def pairs(files, plant=0.0, seed=0, away=None):
    """One row per pair. With away=(a, b) the second whale is taken from a recording of the same site a to b hours before or after."""
    rng, out = np.random.default_rng(seed), []
    whales = []
    for f in files:
        for i, x in enumerate(f["whales"]):
            v = f["v"][i][:, 0].copy()
            if np.isfinite(v).any():
                v -= np.nanmean(v)
            whales.append(dict(f=id(f), site=f["station"], hour=f["hour"], v=v, rate=f["rate"][i], a=np.radians(bearing(x))))
    at, count = {}, 0
    for f in files:
        at[id(f)] = count
        count += len(f["whales"])
    hours, sites = np.array([w["hour"] for w in whales]), np.array([w["site"] for w in whales])
    for f in files:
        common = rng.normal(size=(20, 3))
        common -= common.mean(0)
        common[:, 2] = rng.normal()                                        # up or down for the whole recording
        for i in range(len(f["whales"])):
            for j in range(i):
                if not f["apart"][i, j]:
                    continue
                p, q = whales[at[id(f)] + i], whales[at[id(f)] + j]
                if away:
                    gap = abs(hours - f["hour"])
                    k = np.flatnonzero((sites == f["station"]) & (gap >= away[0]) & (gap <= away[1]))
                    if not len(k):
                        continue
                    q = whales[rng.choice(k)]
                d = abs((np.degrees(p["a"] - q["a"]) + 180) % 360 - 180)
                if d < APART:
                    continue
                c = np.cos(p["a"] - q["a"])
                x, y, r1, r2 = p["v"], q["v"], p["rate"], q["rate"]
                if plant:
                    x, y = [mix(w["v"], plant, common[:, :2] @ [-np.sin(w["a"]), np.cos(w["a"])]) for w in (p, q)]
                    r1, r2 = [mix(w["rate"], plant, common[:, 2], 1.0) for w in (p, q)]
                r = dict(recording=f["name"].split("/")[-1], station_day=f["day"], whale_a=j, whale_b=i, degrees=round(d, 1), cosine=c)
                g = np.isfinite(x).sum() >= LEAST and np.isfinite(y).sum() >= LEAST
                own = np.nanstd(x) * np.nanstd(y) if g else np.nan
                for lag in LAGS:
                    m, n = product(x, y, lag) if g else (np.nan, 0)
                    r[f"turn{lag}"], r[f"turn_n{lag}"] = m / own if n else np.nan, n
                    r[f"vertical{lag}"], r[f"vertical_n{lag}"] = product(r1, r2, lag)
                near = [(r[f"vertical{k}"], r[f"vertical_n{k}"]) for k in range(4) if r[f"vertical_n{k}"]]
                n = sum(k for _, k in near)
                r["verticalnear"], r["vertical_nnear"] = sum(m * k for m, k in near) / n if n else np.nan, n
                out.append(r)
    return out


def boot(day, num, den, reps=4000):
    u, i = np.unique(day, return_inverse=True)
    n, d = np.bincount(i, num), np.bincount(i, den)
    k = np.random.default_rng(0).integers(len(u), size=(reps, len(u)))
    return n.sum() / d.sum(), *np.percentile(n[k].sum(1) / d[k].sum(1), [2.5, 97.5]), len(u)


def score(rows, kind, lag=0, keep=None):
    """pairs weigh by their minutes, days by the square root of that"""
    day = np.array([r["station_day"] for r in rows])
    y = np.array([r[f"{kind}{lag}"] for r in rows], float)
    n = np.array([r[f"{kind}_n{lag}"] for r in rows], float)
    c = np.array([r["cosine"] for r in rows]) if kind == "turn" else np.ones(len(rows))
    g = np.isfinite(y) & (n > 0) & (True if keep is None else keep)
    day, y, n, c = day[g], y[g], n[g], c[g]
    i = np.unique(day, return_inverse=True)[1]
    w = n / np.sqrt(np.bincount(i, n)[i])
    return *boot(day, w * y * c, w * c * c), len(y), int(n.sum())


def load(paths):
    files = [f for f in vertical.load(paths) if len(f["whales"])]
    usual(files)
    return files


def report(rows):
    e, lo, hi, days, n, m = score(rows, "vertical", "near")
    print(f"vertical  within 3 min  {e:+.3f} ({lo:+.3f} to {hi:+.3f})  {n} pairs, {m} products, {days} station-days")
    for kind in ("turn", "vertical"):
        for lag in LAGS:
            e, lo, hi, days, n, m = score(rows, kind, lag)
            print(f"{kind:9s} {lag} min apart  {e:+.3f} ({lo:+.3f} to {hi:+.3f})  {n} pairs, {m} minutes, {days} station-days")
    deg = np.array([r["degrees"] for r in rows])
    for a, b in ((15, 40), (40, 90), (90, 181)):
        for kind in ("turn", "vertical"):
            e, lo, hi, days, n, m = score(rows, kind, 0, (deg >= a) & (deg < b))
            print(f"{kind:9s} same minute, {a} to {min(b, 180)} degrees apart  {e:+.3f} ({lo:+.3f} to {hi:+.3f})  {n} pairs, {days} station-days")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--plant", type=float, default=0.0)
    p.add_argument("--strangers", action="store_true", help="second whale from three days away or more")
    p.add_argument("--away", type=float, nargs=2, help="second whale from this many hours away")
    p.add_argument("--runs", type=int, default=100)
    p.add_argument("--table")
    a = p.parse_args()
    files = load(a.tracks)
    print(f"{len(files)} recordings with a whale, {sum(len(f['whales']) > 1 for f in files)} with two or more")
    if a.strangers or a.plant or a.away:
        runs = [pairs(files, a.plant, seed, tuple(a.away) if a.away else (72, 1e9)) for seed in range(a.runs)]
        for kind, lag in (("turn", 0), ("vertical", "near")):
            z = np.array([score(r, kind, lag)[:3] for r in runs])
            print(f"{kind:9s} second whale {a.away or 'three days away or more'}, planted {a.plant:.2f}: mean {z[:, 0].mean():+.3f}, sd {z[:, 0].std():.3f}, 95% below {np.percentile(z[:, 0], 95):+.3f}, interval above 0 in {np.mean(z[:, 1] > 0):.0%} of {a.runs} runs")
        return
    rows = pairs(files)
    if a.table:
        with open(a.table, "w", newline="") as g:
            w = csv.DictWriter(g, rows[0].keys())
            w.writeheader()
            w.writerows({k: (f"{x:.4f}" if isinstance(x, float) else x) for k, x in r.items()} for r in rows)
    report(rows)


if __name__ == "__main__":
    main()
