"""Do sperm whales that hunt at the same time click at a similar pace? pace-plan.md

    python3 pace.py table out.csv WORK [WORK ...]           after far.py track: one row per whale and recording
    python3 pace.py score table.csv [table.csv ...]         the planned score

The pace of a whale is the median interval between its clicks, from intervals of 0.35 to 2 s that differ by less than a fifth from the one before. Only the bearing
is needed to tell whales apart, no distance. Only whales with company count, that is with another whale in the same recording. z is the logarithm of the pace minus
the mean of all whales with company in that season at that recorder, every station-day counted once.
For whales that hunt at the same time the score is the mean of z1 * z2 over the mean of their squares, first within a station-day, then over station-days:
1 if they always share a pace, 0 if they are as different as whales of different days."""
import argparse
import csv
import json
import pickle
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import lander
from far import APART, HALF, KHZ, OVERLAP, turn
from neighbours import copy_share

LEAST, PART = 60, 25                           # steady intervals in all, and in each half of the recording
CUT = 0.5                                      # largest |z|, a pace 1.65 times the usual
AWAY = 72.0                                    # hours, whales of another visit
FIELDS = "recording station_day hour whale start end bearing pace steady early late snr noise".split()


def clicks(d, u, az, w):
    """Times and loudness of the clicks in the beam that follows one whale"""
    t = d[:, 0].astype(float)
    k = (t >= w[0, 0] - 30) & (t <= w[-1, 0] + 30)
    k[k] = abs(turn(az[k] - np.interp(t[k], w[:, 0], w[:, 1]))) < HALF
    t, s = t[k], d[k, 1]
    o = np.argsort(t)
    t, s = t[o], s[o]
    first = np.r_[True, np.diff(t) > 0.12] if len(t) else np.zeros(0, bool)
    return t[first], s[first]


def pace(t):
    """Steady intervals and when they ended"""
    i = np.diff(t)
    ok = (i > 0.35) & (i < 2)
    k = ok[1:] & ok[:-1] & (abs(np.diff(i)) < 0.2 * i[1:])
    return i[1:][k], t[2:][k]


def one(a):
    path, cal, day, whales = a
    with np.load(path) as z:
        d, noise, seconds = z["d"], np.median(z["noise"]), len(z["noise"])
    d, u = lander.directions(d, cal, 11.8)
    d, u = d[d[:, 8] < KHZ], u[d[:, 8] < KHZ]
    az = lander.azel(u, cal["up"])[0]
    stamp = path.stem.split(".")[1][:15]
    hour = (np.datetime64(f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}T{stamp[9:11]}:{stamp[11:13]}") - np.datetime64("2017-01-01")) / np.timedelta64(1, "h")
    rows, kept = [], []
    trains = sorted(((*clicks(d, u, az, w), w, n) for n, w in enumerate(whales)), key=lambda x: -len(x[0]))
    for t, s, w, n in trains:
        i, when = pace(t) if len(t) > 3 else ([], [])
        if len(i) < LEAST or any(max(copy_share(t, x), copy_share(x, t)) >= 0.25 for x in kept if x[0] < t[-1] and t[0] < x[-1]):
            continue                                                          # an echo or a second track of the same whale
        kept.append(t)
        half = ["" if k.sum() < PART else f"{np.median(i[k]):.4f}" for k in (when < seconds / 2, when - i >= seconds / 2)]
        rows.append((path.stem, day, f"{hour:.2f}", n, f"{w[0, 0]:.0f}", f"{w[-1, 0]:.0f}", f"{w[:, 1].mean():.1f}", f"{np.median(i):.4f}", len(i),
                     *half, f"{np.median(s):.1f}", f"{noise:.1f}"))
    return rows


def table(out, works, jobs):
    with open(out, "w", newline="") as f:
        f.write(",".join(FIELDS) + "\n")
        for w in works:
            p = pickle.load(open(w / "far.pkl", "rb"))
            todo = [(w / "clicks" / (name + ".npz"), p["cal"], day, v) for (name, day), v in p["found"][0].items()]
            with Pool(jobs) as pool:
                for rows in pool.imap(one, todo, chunksize=4):
                    f.writelines(",".join(map(str, r)) + "\n" for r in rows)


def read(paths):
    r = [x for p in paths for x in csv.DictReader(open(p))]
    d = {k: np.array([x[k] if k in ("recording", "station_day") else float(x[k] or "nan") for x in r]) for k in FIELDS}
    d["season"] = np.array([a.split(".")[0] + b[:3] for a, b in zip(d["recording"], d["station_day"])])
    return d


def pairs(d):
    """Row numbers of two whales heard together for two minutes or more, at least 12 degrees apart"""
    out = []
    o = np.argsort(d["recording"], kind="stable")
    for g in np.split(o, np.flatnonzero(np.diff(np.unique(d["recording"][o], return_inverse=True)[1])) + 1):
        for x, i in enumerate(g):
            for j in g[:x]:
                if min(d["end"][i], d["end"][j]) - max(d["start"][i], d["start"][j]) >= OVERLAP and abs(turn(d["bearing"][i] - d["bearing"][j])) >= APART:
                    out.append((i, j))
    return np.array(out, int).reshape(-1, 2)


def centred(d, p, y=None, cut=CUT):
    y, company = np.log(d["pace"]) if y is None else y, np.isin(np.arange(len(d["pace"])), p)
    z = np.full(len(y), np.nan)
    for s in np.unique(d["season"][company]):
        m = company & (d["season"] == s)
        u, i = np.unique(d["station_day"][m], return_inverse=True)
        z[m] = y[m] - (np.bincount(i, y[m]) / np.bincount(i)).mean()
    return np.clip(z, -cut, cut)


def score_of(day, a, b, reps=4000, seed=0):
    """Mean over station-days, each counted once"""
    u, i = np.unique(day, return_inverse=True)
    n = np.bincount(i)
    N, M = np.bincount(i, a * b) / n, np.bincount(i, (a * a + b * b) / 2) / n
    k = np.random.default_rng(seed).integers(0, len(u), (reps, len(u)))
    return N.sum() / M.sum(), np.percentile(N[k].sum(1) / M[k].sum(1), [2.5, 97.5]), N, M


def strangers(d, z, p, reps=2000, seed=0):
    """One whale of every pair is replaced by a whale of the same recorder and season, that had company at least three days before or after"""
    rng, choice = np.random.default_rng(seed), []
    for i, j in p:
        m = np.flatnonzero((d["season"] == d["season"][i]) & (abs(d["hour"] - d["hour"][i]) >= AWAY) & np.isfinite(z))
        choice.append(m)
    keep = np.array([len(m) > 0 for m in choice])
    q, choice, day = p[keep], [m for m in choice if len(m)], d["station_day"][p[keep, 0]]
    out = np.zeros(reps)
    for r in range(reps):
        side = rng.integers(2, size=len(q))
        a = z[q[np.arange(len(q)), side]]
        b = z[[m[rng.integers(len(m))] for m in choice]]
        out[r] = score_of(day, a, b, 1)[0]
    return out


def line(name, d, z, p):
    if len(p) < 3:
        return print(f"  {name:40s} {len(p)} pairs")
    s, q, N, M = score_of(d["station_day"][p[:, 0]], z[p[:, 0]], z[p[:, 1]])
    print(f"  {name:40s} {s:+.2f}  95% [{q[0]:+.2f}, {q[1]:+.2f}]  {len(p)} pairs, {len(N)} station-days, {(N > 0).sum()} of them above 0")
    return s, q


def score(paths):
    d = read(paths)
    p = pairs(d)
    z = centred(d, p)
    print(f"{len(z)} whales in {len(np.unique(d['recording']))} recordings, {len(np.unique(d['station_day']))} station-days. Middle pace {np.exp(np.median(np.log(d['pace']))):.2f} s, with company {np.exp(np.median(np.log(d['pace'][np.unique(p)]))):.2f} s")
    s, q = line("whales that hunt at the same time", d, z, p)
    v = strangers(d, z, p)
    print(f"  {'whales of other days':40s} {v.mean():+.2f}  95% below {np.percentile(v, 95):+.2f}, p {(1 + (v >= s).sum()) / (len(v) + 1):.4f}")
    forecast(d, p)
    side(d, z, p)


# frozen on the development recordings: weight of the neighbours alone, of the own pace alone, and of both together
ALONE, OWN, BOTH = 0.494, 0.599, (0.502, 0.228)


def forecast(d, p, fit=False):
    """Pace of B in the second half of a recording, from its neighbours in the first half. Every station-day counts once."""
    early, late, near = np.log(d["early"]), np.log(d["late"]), {}
    for i, j in p:
        near.setdefault(i, []).append(j)
        near.setdefault(j, []).append(i)
    mean = np.log(d["pace"]) - centred(d, p, cut=9)                               # the middle of the season, NaN without company
    rows = [(d["station_day"][i], late[i] - mean[i], early[i] - mean[i], np.nanmean(early[js]) - mean[i]) for i, js in sorted(near.items())
            if np.isfinite(late[i] + early[i]) and np.isfinite(early[js]).any()]
    day, x = np.array([r[0] for r in rows]), np.clip(np.array([r[1:] for r in rows]), -CUT, CUT)
    u, i = np.unique(day, return_inverse=True)
    w = 1 / np.bincount(i)[i]
    if fit:
        k = lambda c: np.linalg.lstsq(x[:, c] * np.sqrt(w)[:, None], x[:, 0] * np.sqrt(w), rcond=None)[0].round(3)
        return print("  weights: neighbours alone", k([2]), "own and neighbours", k([1, 2]), "own alone", k([1]))
    for name, a, b in (("neighbours against the season's middle", x[:, 0], x[:, 0] - ALONE * x[:, 2]),
                       ("neighbours beyond the own pace", x[:, 0] - OWN * x[:, 1], x[:, 0] - x[:, 1:] @ np.array(BOTH))):
        e0, e1 = np.bincount(i, w * a ** 2), np.bincount(i, w * b ** 2)
        k = np.random.default_rng(0).integers(0, len(u), (4000, len(u)))
        q = np.percentile(1 - e1[k].sum(1) / e0[k].sum(1), [2.5, 97.5])
        print(f"  forecast, {name:40s} {1 - e1.sum() / e0.sum():+.1%} squared error less  95% [{q[0]:+.1%}, {q[1]:+.1%}]  {len(x)} whales, {len(u)} station-days")


def side(d, z, p):
    for site in np.unique([x[:3] for x in d["station_day"]]):
        line(site, d, z, p[np.char.startswith(d["station_day"][p[:, 0]], site)])
    day = d["station_day"][p[:, 0]]
    a, b = z[p[:, 0]], z[p[:, 1]]
    print(f"  {'every pair counted once':40s} {(a * b).sum() / ((a * a + b * b) / 2).sum():+.2f}")
    u, n = np.unique(day, return_counts=True)
    line("without the two fullest days", d, z, p[~np.isin(day, u[np.argsort(-n)][:2])])
    y = np.log(d["pace"])
    X = np.c_[np.ones(len(y)), d["noise"], d["snr"], d["steady"] / (d["end"] - d["start"] + 60) * d["pace"], np.sin(np.pi * d["hour"] / 12), np.cos(np.pi * d["hour"] / 12)]
    r = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    line("noise, loudness, gaps, clock taken out", d, centred(d, p, r), p)
    gap = abs(turn(d["bearing"][p[:, 0]] - d["bearing"][p[:, 1]]))
    for lo, hi in ((12, 45), (45, 181)):
        line(f"{lo} to {min(hi, 180)} degrees apart", d, z, p[(gap >= lo) & (gap < hi)])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("stage", choices=("table", "score", "fit"))
    a.add_argument("paths", nargs="+")
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    if a.stage == "table":
        table(a.paths[0], [Path(x) for x in a.paths[1:]], a.jobs)
    elif a.stage == "score":
        score(a.paths)
    else:
        d = read(a.paths)
        forecast(d, pairs(d), True)


if __name__ == "__main__":
    main()
