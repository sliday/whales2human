"""Checks of pace.py made after the scores.

    python3 pace_after.py twins out.csv WORK [WORK ...]                     is a pair one whale heard twice? One row per pair
    python3 pace_after.py report twins.csv table.csv [table.csv ...]        scores without suspicious pairs
    python3 pace_after.py last table.csv [table.csv ...]                    how long a company keeps its pace, and what else could make it
    python3 pace_after.py ranged out.csv tracks.pkl [tracks.pkl ...]        the same whales counted by scan.py, with depth
    python3 pace_after.py depth ranged.csv                                  likeness by difference in depth
    python3 pace_after.py figure out.png development.csv table.csv [table.csv ...]

An echo of whale A follows it with a delay that drifts slowly. 'echo' is the largest share of B's clicks that have one delay to a click of A within 16 ms, middle of
all windows of 10 s. A whale whose bearing scatters could fill two beams. Then both trains together make one steady train: 'joint' is the number of steady intervals
of both together, while both are heard, over the sum of both. 'echo_moved' and 'joint_moved' are the same after B is turned round by 37 s within their common time,
so that it can be neither. A pair is suspicious above 99% of these."""
import argparse
import csv
import pickle
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import lander
import pace as P


def delay(a, b, width=0.016, most=2.6):
    out = []
    for s in np.arange(max(a[0], b[0]), min(a[-1], b[-1]) - 10, 10.0):
        y = b[(b >= s) & (b < s + 10)]
        x = a[(a >= s - most) & (a < s + 10 + most)]
        if len(y) >= 6 and len(x) >= 6:
            v = np.sort((x[None] - y[:, None]).ravel())
            v = v[abs(v) < most]
            if len(v):
                out.append((np.searchsorted(v, v + width, "right") - np.arange(len(v))).max() / len(y))
    return np.median(out) if len(out) >= 4 else np.nan


def joint(x, y):
    """Clicks of both within 30 ms count once, as an echo would"""
    both = np.sort(np.r_[x, y])
    return len(steady(both[np.r_[True, np.diff(both) > 0.03]])) / max(len(steady(x)) + len(steady(y)), 1)


def steady(t):
    return P.pace(t)[0] if len(t) > 3 else []


def one(a):
    path, cal, day, whales, rows = a
    with np.load(path) as z:
        d = z["d"]
    d, u = lander.directions(d, cal, 11.8)
    d, u = d[d[:, 8] < P.KHZ], u[d[:, 8] < P.KHZ]
    az, el = lander.azel(u, cal["up"])
    t = {n: P.clicks(d, u, az, whales[n])[0] for n in {x for r in rows for x in r}}
    out = []
    for i, j in rows:
        x, y = t[i], t[j]
        lo, hi = max(x[0], y[0]), min(x[-1], y[-1])
        x, y = (k[(k >= lo) & (k <= hi)] for k in (x, y))
        if min(len(x), len(y)) < 20:
            continue
        turned = np.sort(lo + (y - lo + 37) % (hi - lo))
        out.append((path.stem, i, j, *(f"{k:.3f}" for k in (max(delay(x, y), delay(y, x)), max(delay(x, turned), delay(turned, x)), joint(x, y), joint(x, turned)))))
    return out


def twins(out, works, jobs):
    with open(out, "w", newline="") as f:
        f.write("recording,a,b,echo,echo_moved,joint,joint_moved\n")
        for w in works:
            p = pickle.load(open(w / "far.pkl", "rb"))
            P.table(out + ".tmp", [w], jobs)
            d = P.read([out + ".tmp"])
            Path(out + ".tmp").unlink()
            want = {}
            for i, j in P.pairs(d) if len(d["pace"]) else []:
                want.setdefault(d["recording"][i], []).append((int(d["whale"][i]), int(d["whale"][j])))
            todo = [(w / "clicks" / (name + ".npz"), p["cal"], day, v, want[name]) for (name, day), v in p["found"][0].items() if name in want]
            with Pool(jobs) as pool:
                for r in pool.imap(one, todo, chunksize=4):
                    f.writelines(",".join(map(str, x)) + "\n" for x in r)


def report(path, tables):
    t = {(r["recording"], int(r["a"]), int(r["b"])): [float(r[k]) for k in ("echo", "echo_moved", "joint", "joint_moved")] for r in csv.DictReader(open(path))}
    d = P.read(tables)
    p = P.pairs(d)
    z = P.centred(d, p)
    v = np.array([t.get((d["recording"][i], int(d["whale"][i]), int(d["whale"][j])), [np.nan] * 4) for i, j in p])
    ok = np.isfinite(v).all(1)
    print(f"{len(p)} pairs, {ok.sum()} checked")
    for k, name in ((0, "one delay"), (2, "one steady train")):
        limit = np.nanpercentile(v[:, k + 1], 99)
        print(f"  {name:20s} middle {np.nanmedian(v[:, k]):.2f}, moved {np.nanmedian(v[:, k + 1]):.2f}, 99% of the moved below {limit:.2f}, pairs above it {np.nanmean(v[:, k] > limit):.1%}")
        ok &= ~(v[:, k] > limit)
    P.line("all pairs", d, z, p)
    P.line("without unchecked and suspicious pairs", d, z, p[ok])
    gap = abs(P.turn(d["bearing"][p[:, 0]] - d["bearing"][p[:, 1]]))
    near = abs(np.log(d["pace"][p[:, 0]] / d["pace"][p[:, 1]]))
    for lo, hi in ((12, 20), (20, 45), (45, 90), (90, 181)):
        m = (gap >= lo) & (gap < hi)
        P.line(f"kept, {lo} to {min(hi, 180)} degrees apart", d, z, p[ok & m])
        if (ok & m).any():
            print(f"      paces within 1%: {np.mean(near[ok & m] < 0.01):.1%}, within 3%: {np.mean(near[ok & m] < 0.03):.1%}")


LAGS = ((0, 0), (0.05, 1.5), (1.5, 6), (6, 24), (24, 72), (72, 240))     # hours


def lags(d):
    """Score between whales of different recordings of one recorder, by the time between them. The first row is the same recording."""
    p = P.pairs(d)
    z = P.centred(d, p)
    k = np.flatnonzero(np.isfinite(z))
    same = d["season"][k][:, None] == d["season"][k][None]
    dt = abs(d["hour"][k][:, None] - d["hour"][k][None])
    out = []
    for lo, hi in LAGS:
        q = p
        if hi:
            a, b = np.nonzero(same & (dt > lo) & (dt <= hi))
            q = np.c_[k[a[a < b]], k[b[a < b]]]
        s, c, N, _ = P.score_of(d["station_day"][q[:, 0]], z[q[:, 0]], z[q[:, 1]])
        out.append((s, c[0], c[1], len(q), len(N)))
    return out


def last(tables):
    d = P.read(tables)
    print(" ".join(tables))
    for (lo, hi), (s, a, b, n, m) in zip(LAGS, lags(d)):
        print(f"  {'same recording' if not hi else f'{lo:g} to {hi:g} hours apart':28s} {s:+.2f}  95% [{a:+.2f}, {b:+.2f}]  {n} pairs, {m} station-days")
    p = P.pairs(d)
    z, near = P.centred(d, p), {}
    for i, j in p:
        near.setdefault(i, []).append(j)
        near.setdefault(j, []).append(i)
    rows = []
    for i, js in near.items():
        dt = d["hour"][i] - d["hour"]
        o = np.isfinite(z) & (d["season"] == d["season"][i]) & (dt >= 1) & (dt <= 24)
        if o.any():
            rows.append((d["station_day"][i], z[i], z[js].mean(), z[o].mean()))
    x = np.array([r[1:] for r in rows])
    u, i = np.unique([r[0] for r in rows], return_inverse=True)
    w = 1 / np.bincount(i)[i]
    fit = lambda w: np.linalg.lstsq(x[:, 1:] * np.sqrt(w)[:, None], x[:, 0] * np.sqrt(w), rcond=None)[0]
    rng = np.random.default_rng(0)
    q = np.percentile([fit(w * np.bincount(rng.integers(len(u), size=len(u)), minlength=len(u))[i]) for _ in range(1000)], [2.5, 97.5], axis=0)
    f = fit(w)
    print(f"  weight of the neighbours now {f[0]:.2f} ({q[0, 0]:.2f} to {q[1, 0]:.2f}), of whales heard 1 to 24 hours before {f[1]:.2f} ({q[0, 1]:.2f} to {q[1, 1]:.2f}), {len(x)} whales")
    h, y = 2 * np.pi * d["hour"], np.log(d["pace"])
    at, many = np.unique(d["recording"], return_inverse=True, return_counts=True)[1:]
    for name, c in (("noise", [d["noise"]]), ("number of whales", [np.log(many[at])]), ("loudness", [d["snr"]]), ("missed clicks", [d["steady"] / (d["end"] - d["start"] + 60) * d["pace"]]),
                    ("time of day", [f(k * h / 24) for f in (np.sin, np.cos) for k in (1, 2)]), ("time of year", [f(k * h / 8766) for f in (np.sin, np.cos) for k in (1, 2)])):
        r = y.copy()
        for s in np.unique(d["season"]):
            m = d["season"] == s
            if m.sum() > 40:
                X = np.c_[np.ones(m.sum()), np.array([v[m] - v[m].mean() for v in c]).T]
                r[m] = y[m] - X @ np.linalg.lstsq(X, y[m], rcond=None)[0]
        P.line(name + " taken out, by season", d, P.centred(d, p, r), p)


def ranged(out, paths):
    from neighbours import copy_share, separation, sperm, tracks
    with open(out, "w") as f:
        f.write("recording,station_day,whale,pace,depth,pairs\n")
        for path in paths:
            d = tracks(path)
            for name, (w, _, _) in sorted(d["files"].items()):
                w = [x for x in w if sperm(x)]
                for n, a in enumerate(w):
                    i = np.diff(a["t"])
                    i = i[(i > 0.25) & (i < 2.5)]
                    if len(i) < 40:
                        continue
                    two = [m for m, b in enumerate(w[:n]) if min(a["t"][-1], b["t"][-1]) - max(a["t"][0], b["t"][0]) >= P.OVERLAP and separation(a, b) >= P.APART
                           and max(copy_share(a["t"], b["t"]), copy_share(b["t"], a["t"])) < 0.25]
                    f.write(f"{name.replace('.flac', '')},{d['station'].split('/')[0] + name.split('.')[-2][:8]},{n},{np.median(i):.4f},{np.median(a['dep']):.0f},{' '.join(map(str, two))}\n")


def depth(path):
    r = list(csv.DictReader(open(path)))
    at = {(x["recording"], x["whale"]): k for k, x in enumerate(r)}
    p = np.array([(k, at[x["recording"], m]) for k, x in enumerate(r) for m in x["pairs"].split() if (x["recording"], m) in at])
    day, y, z = np.array([x["station_day"] for x in r]), np.log([float(x["pace"]) for x in r]), np.array([float(x["depth"]) for x in r])
    layer = np.minimum(z // 75, 11).astype(int)
    y = y - (np.bincount(layer, y) / np.maximum(np.bincount(layer), 1))[layer]                                # the usual pace at that depth is taken out
    c = np.unique(p)
    i = np.unique(day[c], return_inverse=True)[1]
    y = np.clip(y - (np.bincount(i, y[c]) / np.bincount(i)).mean(), -P.CUT, P.CUT)
    gap = abs(z[p[:, 0]] - z[p[:, 1]])
    print(path)
    for lo, hi in ((0, 900), (0, 75), (75, 200), (200, 900)):
        q = p[(gap >= lo) & (gap < hi)]
        s, c, N, _ = P.score_of(day[q[:, 0]], y[q[:, 0]], y[q[:, 1]])
        print(f"  depth differs by {lo} to {hi} m  {s:+.2f}  95% [{c[0]:+.2f}, {c[1]:+.2f}]  {len(q)} pairs, {len(N)} station-days")


def figure(out, old, new):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, soft, blue, orange = "#1f2328", "#59636e", "#257de0", "#f47230"
    fig, ax = plt.subplots(figsize=(8, 4.4), dpi=200)
    ax.axhline(0, color="#c5cbd1", lw=1, zorder=0)
    x = np.arange(len(LAGS))
    for name, c, dx, t in (("2018 to 2020, where we found it", blue, -0.09, old), ("Recordings kept for the tests", orange, 0.09, new)):
        v = np.array(lags(P.read(t)))
        ax.vlines(x + dx, v[:, 1], v[:, 2], color=c, lw=2)
        ax.plot(x + dx, v[:, 0], "o", color=c, ms=9, mec="white", mew=1.5, label=name)
    ax.set_xticks(x, ["same\nrecording", "up to\n1.5 hours", "1.5 to 6\nhours", "6 to 24\nhours", "1 to 3\ndays", "3 to 10\ndays"], color=soft, fontsize=9)
    ax.set_yticks([0, 0.25, 0.5, 0.75], ["0", "0.25", "0.5", "0.75"], color=soft, fontsize=9)
    ax.set_ylim(-0.25, 0.8)
    ax.set_ylabel("Likeness of click pace, with 95% interval", color=soft, fontsize=9)
    ax.set_xlabel("Time between the two whales", color=soft, fontsize=9)
    ax.tick_params(length=0)
    for k in ax.spines.values():
        k.set_visible(False)
    ax.legend(frameon=False, fontsize=9.5, labelcolor=ink, loc="upper right")
    fig.tight_layout()
    fig.savefig(out)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("stage", choices=("twins", "report", "last", "ranged", "depth", "figure"))
    a.add_argument("paths", nargs="+")
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    one_, rest = a.paths[0], a.paths[1:]
    if a.stage == "twins":
        twins(one_, [Path(x) for x in rest], a.jobs)
    elif a.stage == "figure":
        figure(one_, rest[:1], rest[1:])
    else:
        {"report": lambda: report(one_, rest), "last": lambda: last(a.paths), "ranged": lambda: ranged(one_, rest), "depth": lambda: depth(one_)}[a.stage]()
