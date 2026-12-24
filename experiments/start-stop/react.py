"""Does a hunting whale change its click pace or its loudness when another whale starts or stops clicking?

    python3 react.py cases NAME WORK [NAME WORK ...] --out cases.csv [--pace 0.02] [--loud 1]    from the clicks of every recorder. Planted reactions
    python3 react.py score cases.csv [...]                                                       the rules of react-plan.md

Starts and stops are those of start_stop.py. The listener is a whale 30 degrees away or more that clicks through the event.
Pace: median of the logarithm of the steady gaps, 0.35 to 1.6 s and within 20% of the gap before. Loudness: median level in dB of the clicks that
would be heard in the noisiest second of both minutes, because the other whale's clicks raise the noise and hide faint ones.
Change: the minute after less the minute before, less the mean change of the same whale at all other moments of the recording 30 s away or more."""
import argparse
import csv
import gzip
import json
import re
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import start_stop as T

APART, M = 30, T.MINUTE
LIMIT = dict(pace=1.0, loudness=0.2)                                         # in % and in dB as measured
CUT = dict(pace=30.0, loudness=6.0)


def pace(t, a, b, c, need=12):
    i, j, k = np.searchsorted(t[0], [a, b, c])
    return np.median(t[1][j:k]) - np.median(t[1][i:j]) if min(j - i, k - j) >= need else np.nan


def loudness(t, noise, a, b, c, add=0.0, need=10):
    i, j, k = np.searchsorted(t[0], [a, b, c])
    floor = noise[a:c].max() + 12.5
    x, y = t[1][i:j], t[1][j:k] + add
    x, y = x[x > floor], y[y > floor]
    return np.median(y) - np.median(x) if min(len(x), len(y)) >= need else np.nan


def recording(a):
    name, path, cal, up, more = a
    stem, steps, n, events = T.recording((path, cal))
    if n < 2 or not events:
        return []
    z = np.load(path)
    d, u = T.lander.directions(z["d"], cal, 11.8)
    az, noise, t = T.lander.azel(u, cal["up"])[0], z["noise"], d[:, 0].astype(float)
    level = d[:, 1] + noise[np.clip(t.astype(int), 0, len(noise) - 1)]
    out = []
    for i, (c, x) in enumerate(T.whales(t, az)):
        near = [(j, kind, k) for j, b, kind, k in events if j != i and abs(T.turn(c - b)) >= APART]
        near = [e for e in near if not any(j == i and abs(k - e[2]) < M for j, _, _, k in events)]
        if not near:
            continue
        own = np.flatnonzero(abs(T.turn(az - c)) < 6)
        own = own[np.argsort(t[own])]
        g = np.diff(x)
        p, q = g[:-1], g[1:]
        ok = (p > .35) & (p < 1.6) & (q > .35) & (q < 1.6) & (abs(q - p) < .2 * q)
        gaps, loud = (x[1:-1][ok], np.log(q[ok])), (t[own], level[own])
        at = np.arange(M, steps - M + 1)
        w = [(5 * k - 60, 5 * k, 5 * k + 60) for k in at]
        P, L = np.array([pace(gaps, *v) for v in w]), np.array([loudness(loud, noise, *v) for v in w])
        for j, kind, k in near:
            s, row = 1 if kind == "start" else -1, [name, stem, i, j, kind, k]
            for D, f in ((P, lambda v: pace((gaps[0], gaps[1] + s * up * (gaps[0] > 5 * k)), *v)), (L, lambda v: loudness(loud, noise, *v, add=s * more))):
                rest = D[abs(at - k) >= 6]
                here = f((5 * k - 60, 5 * k, 5 * k + 60)) if up or more else D[k - M]
                row.append(here - np.nanmean(rest) if np.isfinite(here) and np.isfinite(rest).sum() >= 6 else np.nan)
            if np.isfinite(row[6:]).any():
                out.append(row)
    return out


def cases(pairs, out, up, more):
    arrays = {**json.loads((T.HERE / "array.json").read_text()), **json.loads((T.HERE / "others-array.json").read_text())}
    jobs = [(n, f, {k: np.array(v) for k, v in arrays[n].items()}, up, more) for n, w in zip(pairs[::2], pairs[1::2]) for f in sorted(Path(w).glob("clicks/*.npz"))]
    with open(out, "w") as f, Pool(4) as p:
        f.write("recorder,recording,listener,other,kind,step,pace_change,loudness_change\n")
        for r in p.imap(recording, jobs, chunksize=20):
            f.writelines(f"{','.join(map(str, x[:6]))},{x[6]:.4f},{x[7]:.2f}\n".replace("nan", "") for x in r)


def read(files):
    R = [r for f in files for r in csv.DictReader(gzip.open(f, "rt") if f.endswith(".gz") else open(f))]
    day = ["-".join(re.search(r"(\d{4})(\d\d)(\d\d)T", r["recording"]).groups()) for r in R]
    place = np.array([r["recorder"] if len(r["recorder"]) > 4 else "NEC" + r["recorder"] for r in R])
    week = np.array([p[:3] + str(int(np.datetime64(d).astype(int)) // 7) for p, d in zip(place, day)])
    x = {k: np.array([float(r[f"{k}_change"] or "nan") for r in R]) * (100 if k == "pace" else 1) for k in LIMIT}
    return place, week, np.array([r["kind"] == "start" for r in R]), x


def interval(week, start, x, level=95, reps=10000):
    """mean after a start, after a stop, and half their difference, weeks drawn with replacement"""
    u, g = np.unique(week, return_inverse=True)
    s, n = (np.stack([np.bincount(g[k], v[k] if v is not None else None, len(u)) for k in (start, ~start)]) for v in (x, None))
    f = lambda i: (lambda m: np.stack([m[0], m[1], (m[0] - m[1]) / 2]))(s[:, i].sum(-1) / n[:, i].sum(-1))
    r = f(np.random.default_rng(0).integers(0, len(u), (reps, len(u))))
    return f(np.arange(len(u))), np.nanpercentile(r, [50 - level / 2, 50 + level / 2], axis=1).T, n.sum(1).astype(int), len(u)


def score(files):
    place, week, start, X = read(files)
    for k, unit in (("pace", "%"), ("loudness", " dB")):
        ok = np.isfinite(X[k])
        x = np.clip(X[k], -CUT[k], CUT[k])
        m, c, n, w = interval(week[ok], start[ok], x[ok], 97.5)
        print(f"{k.upper()}, {n[0]} starts and {n[1]} stops of another whale, {w} weeks. Longer gaps or louder clicks are positive. 97.5% intervals")
        for name, a, b in zip(("after a start", "after a stop", "company"), m, c):
            print(f"  {name:14s} {a:+.2f}{unit} ({b[0]:+.2f} to {b[1]:+.2f})")
        a, b = c[2]
        print("  ->", "NO REACTION beyond the limit" if a > -LIMIT[k] and b < LIMIT[k] and a < 0 < b else "REACTION" if a > 0 or b < 0 else "UNDECIDED")
        for p in np.unique([q[:3] for q in place]):
            q = ok & np.char.startswith(place, p)
            if min(start[q].sum(), (~start[q]).sum()) >= 30:
                m, c, n, w = interval(week[q], start[q], x[q])
                print(f"     {p}: company {m[2]:+.2f} ({c[2][0]:+.2f} to {c[2][1]:+.2f}), {n.sum()} cases, {w} weeks")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("do", choices=("cases", "score"))
    a.add_argument("files", nargs="+")
    a.add_argument("--out")
    a.add_argument("--pace", type=float, default=0.0, help="planted lengthening of the gaps, 0.02 is 2%%")
    a.add_argument("--loud", type=float, default=0.0, help="planted loudness in dB")
    v = a.parse_args()
    cases(v.files, v.out, v.pace, v.loud) if v.do == "cases" else score(v.files)
