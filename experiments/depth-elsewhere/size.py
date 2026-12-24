"""Do whales that hunt together share a depth because they are of one size? Asked after the planned score, not part of plan.md.

    python3 size.py pull OUT NAME=tracks.pkl=WORK [...]   streams the recordings with hunting whales, one file with mean cepstra per recording in OUT
    python3 size.py table OUT.csv NAME=tracks.pkl=OUT [...]    depth, place and pulse spacing of every hunting whale
    python3 size.py check TABLE.csv                       what size and a companion tell about the depth of a whale

A click of a sperm whale is a series of pulses. Their spacing is the time that sound needs to run through the head and back, so it grows with the body."""
import csv
import json
import os
import pickle
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import butter, find_peaks, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import elsewhere as E  # noqa: E402
import lander  # noqa: E402

FS = lander.FS
SOS = butter(4, [1500, 7600], "band", fs=FS, output="sos")
FQ = np.fft.rfftfreq(1024, 1 / FS)
BAND, FINE = (FQ > 1800) & (FQ < 7400), 4096
LAG = np.arange(FINE) / (FINE * (FQ[1] - FQ[0])) * 1e3                       # ms
KEEP = LAG < 12.5
MOST, FEW = 600, 60                                                          # clicks per whale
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
    out, name, whales = a
    if out.exists():
        return
    try:
        x = sosfiltfilt(SOS, lander.load(name), axis=1).astype("f4")
    except (OSError, RuntimeError, ValueError) as e:
        return f"{name} {e!r}"
    r = {}
    for n, t in whales:
        c = cepstra(x, t)
        if len(c) >= FEW:
            r[f"w{n}"], r[f"n{n}"] = np.stack([c[0::2].mean(0), c[1::2].mean(0)]), len(c)
    part = out.with_suffix(".part.npz")
    np.savez(part, **r)
    os.replace(part, out)


def hunters(path):
    """recording: [(number, track, depth)] for whales with a hunting depth"""
    files = pickle.load(open(path, "rb"))["files"]
    q = {k: [(n, w, E.hunting(w)) for n, w in enumerate(files[k][0])] for k in sorted(files)}
    return {k: [x for x in v if x[2] is not None] for k, v in q.items() if any(x[2] is not None for x in v)}


def pull(out, sources, jobs=4):
    for s in sources:
        name, path, work = s.split("=")
        full = {Path(x[0]).stem: x[0] for x in json.loads((Path(work) / "index.json").read_text())["files"]}
        to = Path(out) / name
        to.mkdir(parents=True, exist_ok=True)
        todo = [(to / (Path(k).stem + ".npz"), full[Path(k).stem], [(n, w["t"]) for n, w, _ in v if len(w["t"]) >= FEW]) for k, v in hunters(path).items()]
        print(name, len(todo), "recordings", flush=True)
        with Pool(jobs) as pool:
            for r in pool.imap_unordered(one, todo):
                if r:
                    print(r, flush=True)
        print(name, len(list(to.glob("*Z.npz"))), "read", flush=True)


def peak(y):
    """the most prominent peak between LOW and HIGH: spacing in ms, prominence"""
    q = LAG[KEEP]
    k, about = find_peaks(y, prominence=0)
    m = (q[k] >= LOW) & (q[k] <= HIGH)
    if not m.any():
        return np.nan, 0.0
    k, v = k[m], about["prominences"][m]
    i = k[v.argmax()]
    a, b, c = y[i - 1:i + 2]
    return q[i] + 0.5 * (a - c) / (a - 2 * b + c) * (q[1] - q[0]), v.max()


def spacing(c):
    """c: (halves, hydrophones, lags). Spacing in ms, NaN unless it is clear and halves and hydrophones agree"""
    q = LAG[KEEP]
    c = c / np.median(c[..., q > 5], axis=-1, keepdims=True)
    m = c.mean((0, 1))
    slow = median_filter(m, int(1.2 / (q[1] - q[0])) | 1)
    far = (m - slow)[(q > 7) & (q < 11)]
    s, v = peak(m - slow)
    h = [peak(x - slow)[0] for x in c.mean(1)]
    p = [peak(x - slow)[0] for x in c.mean(0)]
    ok = v / (1.48 * np.median(abs(far - np.median(far))) + 1e-9) > CLEAR and max(abs(x - s) for x in h) < HALVES and sum(abs(x - s) < PHONES for x in p) >= 3
    return s if ok else np.nan


def table(out, sources):
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(["deployment", "file", "depth", "range", "bearing", "spacing", "loudness"])
        for s in sources:
            name, path, got = s.split("=")
            for k, v in hunters(path).items():
                p = Path(got) / name / (Path(k).stem + ".npz")
                z = np.load(p) if p.exists() else {}
                for n, w, depth in v:
                    p, a = w["paired"], np.radians(w["az"])
                    q = spacing(z[f"w{n}"]) if f"w{n}" in z else np.nan
                    o.writerow([name, re.search(r"\d{8}T\d{6}", k).group(), f"{depth:.0f}", f"{np.median(w['r'][p]):.0f}",
                                f"{np.degrees(np.arctan2(np.sin(a[p]).mean(), np.cos(a[p]).mean())):.1f}", "" if np.isnan(q) else f"{q:.3f}", f"{np.median(w['snr']):.1f}"])


def check(path):
    r = list(csv.DictReader(open(path)))
    W = E.Whales([(q["deployment"], q["file"], float(q["depth"]), float(q["range"]), float(q["bearing"])) for q in r])
    s, d = np.log([float(q["spacing"] or "nan") for q in r]), W.plain()
    m = np.isfinite(s)
    ms = np.exp(np.percentile(s[m], [5, 50, 95]))
    print(f"{path}: {len(r)} whales, spacing clear in {m.sum()} on {len(set(W.day[m]))} days, {ms[0]:.1f}, {ms[1]:.1f}, {ms[2]:.1f} ms (5%, middle, 95%)")
    rng = np.random.default_rng(0)

    def slope(x, y, w):
        x = x - (w * x).sum() / w.sum()
        return (w * x * y).sum() / (w * x * x).sum()
    for name, group in (("all", None), ("within one recording", W.file)):
        x, y, day = s[m] / np.log(1.1), d[m], W.day[m]
        if group is not None:
            f = np.unique(group[m], return_inverse=True)[1]
            n = np.bincount(f)
            x, y, day = [v[n[f] > 1] for v in (x - (np.bincount(f, x) / n)[f], y - (np.bincount(f, y) / n)[f], day)]
        k = np.unique(day, return_inverse=True)[1]
        q = k.max() + 1
        c = np.percentile([slope(x, y, np.bincount(rng.integers(q, size=q), minlength=q)[k] + 1e-9) for _ in range(2000)], [2.5, 97.5])
        print(f"  spacing 10% longer, {name}: depth {slope(x, y, np.ones(len(x))):+.3f} of its spread ({c[0]:+.3f} to {c[1]:+.3f}), {len(x)} whales on {q} days")
    b = m[W.i] & m[W.j]
    i, j, w = W.i[b], W.j[b], W.w[b]
    a = np.expm1(abs(s[i] - s[j]))
    for name, g in (("both sizes known", a >= 0), ("sizes within 10%", a < 0.1), ("sizes 10% or more apart", a >= 0.1), ("sizes 25% or more apart", a >= 0.25)):
        W.i, W.j, W.w = i[g], j[g], w[g]
        print(f"  two whales alike in depth, {name:24s}", E.text(W.alike(d)))
    # what foretells the depth of a whale? Fitted without its day
    I, J, w = np.r_[i, j], np.r_[j, i], np.r_[w, w]
    k, y = np.unique(W.day[I], return_inverse=True)[1], d[I]

    def error(*X):
        A, p = np.column_stack([np.ones(len(y)), *X]), np.zeros(len(y))
        for q in range(k.max() + 1):
            t, v = k != q, np.sqrt(w[k != q])
            p[~t] = A[~t] @ np.linalg.lstsq(A[t] * v[:, None], y[t] * v, rcond=None)[0]
        return np.bincount(k, w * (y - p) ** 2)
    own, other = (s[I], s[I] ** 2), (d[J],)
    e = {"nothing": error(), "its own size": error(*own), "the depth of the other whale": error(*other), "both": error(*own, *other)}
    q = rng.integers(k.max() + 1, size=(4000, k.max() + 1))
    for x, base in (("its own size", "nothing"), ("the depth of the other whale", "nothing"), ("both", "nothing"), ("both", "the depth of the other whale")):
        v = np.percentile(1 - e[x][q].sum(1) / e[base][q].sum(1), [2.5, 97.5])
        print(f"  squared error of the depth, {x} against {base}: {1 - e[x].sum() / e[base].sum():.0%} less ({v[0]:.0%} to {v[1]:.0%})")


if __name__ == "__main__":
    {"pull": lambda a: pull(a[0], a[1:]), "table": lambda a: table(a[0], a[1:]), "check": lambda a: check(*a)}[sys.argv[1]](sys.argv[2:])
