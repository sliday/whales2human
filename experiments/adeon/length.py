"""Do whales that hunt together have bodies of similar length, and does that explain their common click pace? length-plan.md

    python3 length.py pull OUT WORK pace-table.csv [...]        streams the recordings with company, one file with mean cepstra per recording in OUT
    python3 length.py table out.csv OUT [OUT ...]               one row per whale: spacing of the pulses inside its clicks
    python3 length.py score lengths.csv pace-table.csv [...]    the planned score

A click of a sperm whale is a series of pulses. Their spacing is the time sound needs to run through the head and back, so it grows with the body.
The cepstrum of a click has a peak at the spacing. We average it over the clicks of a whale, for each hydrophone and each half of the clicks (every other click).
A reflection from the sea floor just below the recorder would come at a different delay on each hydrophone, the pulses do not."""
import argparse
import csv
import json
import os
import pickle
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import butter, find_peaks, sosfiltfilt

import lander
import pace as P

FS = lander.FS
SOS = butter(4, [1500, 7600], "band", fs=FS, output="sos")
FQ = np.fft.rfftfreq(1024, 1 / FS)
BAND, FINE = (FQ > 1800) & (FQ < 7400), 4096
LAG = np.arange(FINE) / (FINE * (FQ[1] - FQ[0]))                             # s
KEEP = LAG < 0.0125
MOST = 600                                                                   # clicks per whale
LOW, HIGH = 1.9, 9.0                                                         # ms, spacings from a calf of 7.5 m to the largest male
CLEAR = 6.0                                                                  # height of the peak over the scatter between 7 and 11 ms
HALVES, PHONES = 0.08, 0.12                                                  # ms, both halves and three of four hydrophones must agree this well


def cepstra(x, t):
    """(clicks, hydrophones, lags) of the recording x at the times t"""
    k = np.round(np.asarray(t)[np.linspace(0, len(t) - 1, min(len(t), MOST)).astype(int)] * FS).astype(int)
    k = k[(k > 110) & (k < x.shape[1] - 400)]
    out = []
    for q in np.array_split(k, max(len(k) // 100, 1)):
        w = np.stack([x[:, i - 64:i + 352] for i in q])
        f = np.log(abs(np.fft.rfft(w, 1024, axis=2)[:, :, BAND]) ** 2 + 1e-12)
        f = (f - f.mean(2, keepdims=True)) * np.hanning(BAND.sum())
        out.append(abs(np.fft.fft(f, FINE, axis=2)[:, :, KEEP]).astype("f4"))
    return np.concatenate(out)


def one(a):
    out, name, path, cal, trains = a
    if out.exists():
        return
    with np.load(path) as z:
        d = z["d"]
    d, u = lander.directions(d, cal, 11.8)
    d, u = d[d[:, 8] < P.KHZ], u[d[:, 8] < P.KHZ]
    az = lander.azel(u, cal["up"])[0]
    try:
        x = sosfiltfilt(SOS, lander.load(name), axis=1).astype("f4")
    except (OSError, RuntimeError, ValueError) as e:
        return f"{name} {e!r}"
    r = {}
    for n, w in trains:
        t = P.clicks(d, u, az, w)[0]
        if len(t) >= 60:
            c = cepstra(x, t)
            r[f"w{n}"], r[f"n{n}"] = np.stack([c[0::2].mean(0), c[1::2].mean(0)]), len(c)
    part = out.with_suffix(".part.npz")
    np.savez(part, **r)
    os.replace(part, out)


def pull(out, work, tables, jobs):
    d = P.read(tables)
    company = np.unique(P.pairs(d))
    far = pickle.load(open(work / "far.pkl", "rb"))
    full = {Path(x[0]).stem: x[0] for x in json.loads((work / "index.json").read_text())["files"]}
    want = {}
    for k in company:
        want.setdefault((d["recording"][k], d["station_day"][k]), []).append(int(d["whale"][k]))
    out.mkdir(exist_ok=True)
    todo = [(out / (name + ".npz"), full[name], work / "clicks" / (name + ".npz"), far["cal"], [(n, far["found"][0][name, day][n]) for n in v])
            for (name, day), v in sorted(want.items()) if name in full and (name, day) in far["found"][0]]
    print(out, len(todo), "recordings", flush=True)
    with Pool(jobs) as pool:
        for i, r in enumerate(pool.imap_unordered(one, todo)):
            if r:
                print(r, flush=True)
            if i % 50 == 49:
                print(i + 1, flush=True)
    print("done", out, flush=True)


def peak(y):
    """The most prominent peak between LOW and HIGH: spacing in ms, prominence"""
    q = LAG[KEEP] * 1e3
    k, about = find_peaks(y, prominence=0)
    m = (q[k] >= LOW) & (q[k] <= HIGH)
    if not m.any():
        return np.nan, 0.0
    k, v = k[m], about["prominences"][m]
    i = k[v.argmax()]
    a, b, c = y[i - 1:i + 2]
    return q[i] + 0.5 * (a - c) / (a - 2 * b + c) * (q[1] - q[0]), v.max()


def spacing(c):
    """c: (halves, hydrophones, lags). Spacing, height, and whether halves and hydrophones agree"""
    q = LAG[KEEP] * 1e3
    c = c / np.median(c[..., q > 5], axis=-1, keepdims=True)
    m = c.mean((0, 1))
    slow = median_filter(m, int(1.2 / (q[1] - q[0])) | 1)
    far = (m - slow)[(q > 7) & (q < 11)]
    s, v = peak(m - slow)
    h = [peak(x - slow)[0] for x in c.mean(1)]
    p = [peak(x - slow)[0] for x in c.mean(0)]
    height = v / (1.48 * np.median(abs(far - np.median(far))) + 1e-9)
    ok = height > CLEAR and max(abs(x - s) for x in h) < HALVES and sum(abs(x - s) < PHONES for x in p) >= 3
    return s, height, bool(ok)


def table(out, folders):
    with open(out, "w") as f:
        f.write("recording,whale,clicks,spacing,height,clear\n")
        for path in sorted(p for w in folders for p in w.glob("*.npz") if ".part" not in p.name):
            with np.load(path) as z:
                for k in sorted(x for x in z.files if x[0] == "w"):
                    s, h, ok = spacing(z[k])
                    f.write(f"{path.stem},{k[1:]},{int(z['n' + k[1:]])},{s:.3f},{h:.1f},{int(ok)}\n")


def read(path, tables):
    """The pace table with a column 'spacing', NaN where it is not clear"""
    d = P.read(tables)
    t = {(r["recording"], int(r["whale"])): float(r["spacing"]) for r in csv.DictReader(open(path)) if r["clear"] == "1"}
    d["spacing"] = np.array([t.get((r, int(w)), np.nan) for r, w in zip(d["recording"], d["whale"])])
    return d


def without_length(y, x):
    """log pace minus what a curve of second degree in log spacing tells, fitted to the same whales: as much as size can take"""
    X = np.c_[np.ones(len(x)), x, x ** 2]
    return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]


def score(path, tables):
    d = read(path, tables)
    p = P.pairs(d)
    x, y, clear = np.log(d["spacing"]), np.log(d["pace"]), np.isfinite(d["spacing"])
    q = p[clear[p].all(1)]
    k = np.unique(q)
    print(f"{path}: spacing clear in {clear[np.unique(p)].mean():.0%} of {len(np.unique(p))} whales with company. {len(q)} of {len(p)} pairs have both. "
          f"Spacing {np.percentile(d['spacing'][k], 10):.2f}, {np.median(d['spacing'][k]):.2f}, {np.percentile(d['spacing'][k], 90):.2f} ms (10%, middle, 90%)")
    z = P.centred(d, q, x)
    s, _ = P.line("length", d, z, q)
    v = P.strangers(d, z, q)
    print(f"  {'length, whales of other days':40s} {v.mean():+.2f}  95% below {np.percentile(v, 95):+.2f}, p {(1 + (v >= s).sum()) / (len(v) + 1):.4f}")
    small = q[(d["spacing"][q] < 3.4).all(1)]
    P.line("length, both spacings below 3.4 ms", d, P.centred(d, small, x), small)
    P.line("pace, the same pairs", d, P.centred(d, q, y), q)
    r = y.copy()
    r[k] = without_length(y[k], x[k])
    P.line("pace, length taken out", d, P.centred(d, q, r), q)
    u, i = np.unique(d["station_day"][k], return_inverse=True)
    w = 1 / np.bincount(i)[i]                                                 # every station-day counts once here too
    slope = lambda w: 1.1 ** np.polyfit(x[k], y[k], 1, w=np.sqrt(w))[0] - 1
    rng = np.random.default_rng(0)
    c = np.percentile([slope(w * np.bincount(rng.integers(len(u), size=len(u)), minlength=len(u))[i] + 1e-12) for _ in range(2000)], [2.5, 97.5])
    print(f"  the click interval grows by {slope(w):+.1%} [{c[0]:+.1%}, {c[1]:+.1%}] when the spacing grows by 10%, {len(k)} whales")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("stage", choices=("pull", "table", "score"))
    a.add_argument("paths", nargs="+")
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    if a.stage == "pull":
        pull(Path(a.paths[0]), Path(a.paths[1]), a.paths[2:], a.jobs)
    elif a.stage == "table":
        table(a.paths[0], [Path(x) for x in a.paths[1:]])
    else:
        score(a.paths[0], a.paths[1:])
