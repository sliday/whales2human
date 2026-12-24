"""Pace and body size of sperm whales at NOAA's drifting buoys in the California Current. plan.md

    python3 buoys.py choose LISTING MARKS > files.csv     files with at least 20 published sperm whale clicks, by encounter
    python3 buoys.py detect files.csv PART OUT            streams the audio, one table of clicks per file in OUT
    python3 buoys.py whales files.csv PART OUT table.csv  one row per whale and file

LISTING and MARKS are made as in ../california_files.py, whose encounters and split into development and held-out are used.
A buoy carries two hydrophones, one above the other. The delay between them tells how far above or below the horizon a click comes from.
A whale is a line of clicks whose delay changes slowly. Its rhythm is not used to find it."""
import argparse
import bisect
import csv
import io
import os
import re
import sys
import time
import urllib.request
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt

BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
MARKS = 20                                             # published clicks in a file of two minutes
LAG = 0.0068                                           # s, longest delay between the hydrophones
GATE, GROW, WAIT = 0.05, 0.006, 12.0                   # ms, ms per s, s: how far and how long a line is followed
LEAST, APART, OVERLAP = 20, 0.3, 20.0                  # steady intervals of a whale; ms and s between two whales
LOW, HIGH, CLEAR, AGREE = 2.0, 10.0, 8.0, 0.12         # ms, ms, height, ms: pulse spacing


def choose(listing, marks):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import california_files as C

    files, found = C.recordings(listing), C.detections(marks)
    old = {r["object"]: r["part"] for r in csv.DictReader(open(Path(C.__file__).with_name("california-codas-files.csv")))}
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("encounter part drift hour marks bytes md5 object".split())
    for g, group in enumerate(C.encounters(found)):
        rows, parts = [], set()
        for drift, r in group:
            t = [x[0] for x in r]
            for start, name, size, md5 in files.get(drift, []):
                n = bisect.bisect_left(t, start + C.LONG / 3600) - bisect.bisect_left(t, start)
                if n and name in old:
                    parts.add(old[name])
                if n >= MARKS:
                    rows.append((drift, f"{start:.3f}", n, size, md5, name))
        if len(parts) > 1:
            raise SystemExit(f"encounter {g} is in both parts")
        for r in sorted(rows, key=lambda r: r[-1]):
            out.writerow((g, *(parts or {"none"}), *r))


def key(name):
    return name.split("/")[3].split("-")[-1] + "__" + Path(name).stem


def clicks(x, fs):
    """Table: s, delay in ms (upper to lower), dB over noise, correlation, share above 12 kHz, level, second best correlation, centroid in kHz.
    And the waveforms of the loud ones, -2 to 14 ms, on both hydrophones"""
    q = max(int(fs // 64000), 1)
    x = np.stack([resample_poly(c - c.mean(), 1, q).astype("f4") for c in x])
    fs /= q
    y = sosfiltfilt(butter(4, [2000, 20000], "band", fs=fs, output="sos"), x, axis=1).astype("f4")
    e = np.stack([uniform_filter1d(c * c, int(0.0008 * fs)) for c in y])
    half = int(fs / 2)
    n = e.shape[1] // half
    noise = np.median(e[:, :n * half].reshape(2, n, half), 2)
    ground = np.stack([np.interp(np.arange(e.shape[1]), (np.arange(n) + 0.5) * half, v) for v in noise]) + 1e-20
    s = 10 * np.log10(np.maximum(e, 1e-30) / ground)
    a, L = int(0.001 * fs), int(LAG * fs)
    p = find_peaks(s[0], height=9, distance=int(0.004 * fs))[0]
    p = p[(p > a + L + 2) & (p < y.shape[1] - 2 * a - L - 2)]
    total = np.concatenate([[0], np.cumsum(y[1].astype("f8") ** 2)])
    hz = np.fft.rfftfreq(3 * a, 1 / fs)
    out = []
    for i in p:
        r, z = y[0, i - a:i + a], y[1, i - a - L:i + a + L]
        d = total[i - a - L + 2 * a:i + a + L + 1] - total[i - a - L:i - a + L + 1]
        c = np.correlate(z, r, "valid") / np.sqrt(np.maximum(d, 1e-20) * (r @ r) + 1e-20)
        k, j = int(c.argmax()), 0.0
        if c[k] < 0.5:
            continue
        if 0 < k < len(c) - 1 and (b := c[k - 1] - 2 * c[k] + c[k + 1]) < 0:
            j = 0.5 * (c[k - 1] - c[k + 1]) / b
        f = abs(np.fft.rfft(y[0, i - a:i + 2 * a])) ** 2
        rest = c.copy()
        rest[max(0, k - 6):k + 7] = 0
        out.append((i / fs, (k + j - L) / fs * 1e3, min(s[0, i], s[1, min(max(i + k - L, 0), s.shape[1] - 1)]), c[k], f[hz > 12000].sum() / f.sum(),
                    10 * np.log10(e[0, i] + 1e-20), rest.max(), (f * hz).sum() / f.sum() / 1e3))
    d = np.array(out, "f4").reshape(-1, 8)
    b0, b1 = int(0.002 * fs), int(0.014 * fs)
    at = np.round(d[:, 0].astype(float) * fs)
    index = np.flatnonzero((d[:, 4] < 0.35) & (d[:, 3] > 0.6) & (d[:, 2] > 12) & (at > b0 + L + 1) & (at < y.shape[1] - b1 - L - 1))
    waves = np.zeros((len(index), 2, b0 + b1), "i2")
    for m, i in enumerate(index):
        p0 = int(round(out[i][0] * fs))
        p1 = p0 + int(round(out[i][1] * fs / 1e3))
        w = np.stack([y[0, p0 - b0:p0 + b1], y[1, p1 - b0:p1 + b1]])
        waves[m] = np.round(w / (abs(w).max() + 1e-12) * 32000)
    return d, 10 * np.log10(noise.mean(0) + 1e-20), index, waves, fs


def fetch(name, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(BASE + name, timeout=120).read()
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(2 ** k)


def one(a):
    import soundfile as sf

    out, name = a
    if out.exists():
        return
    try:
        x, fs = sf.read(io.BytesIO(fetch(name)), dtype="float32", always_2d=True)
        d, noise, index, waves, low = clicks(x[:, :2].T, fs)
    except (OSError, RuntimeError, ValueError, IndexError) as e:
        return f"{name} {e!r}"
    part = out.with_suffix(".part.npz")
    np.savez(part, d=d, noise=noise, fs=fs, low=low, index=index, waves=waves, seconds=len(x) / fs, channels=x.shape[1])
    os.replace(part, out)


def detect(files, part, out, jobs):
    out.mkdir(parents=True, exist_ok=True)
    todo = [(out / (key(r["object"]) + ".npz"), r["object"]) for r in csv.DictReader(open(files)) if r["part"] == part]
    with Pool(jobs) as pool:
        for r in pool.imap_unordered(one, todo):
            if r:
                print(r, flush=True)
    print(part, len(todo), "files,", sum(o.exists() for o, _ in todo), "read")


def follow(t, y):
    """Lines of slowly changing delay. Every click goes to the nearest expected delay"""
    lines, live = [], []
    for i, (a, b) in enumerate(zip(t, y)):
        live = [k for k in live if a - k[2] <= WAIT]
        best = min(((abs(b - k[0] - k[1] * (a - k[2])), n) for n, k in enumerate(live)
                    if abs(b - k[0] - k[1] * (a - k[2])) < GATE + GROW * min(a - k[2], 8)), default=None)
        if best is None:
            lines.append([b, 0.0, a, [i]])
            live.append(lines[-1])
            continue
        k = live[best[1]]
        wait, n = a - k[2], len(k[3])
        expected = k[0] + k[1] * wait
        r = b - expected
        k[0] = expected + max(0.25, 1 / (n + 1)) * r
        if n > 5:
            k[1] = float(np.clip(k[1] + 0.03 * r / max(wait, 0.3), -0.05, 0.05))
        k[2] = a
        k[3].append(i)
    out = []
    for k in sorted((k[3] for k in lines if len(k[3]) >= 8), key=lambda k: t[k[0]]):
        for m in out:                                  # pieces of one line
            if 0 < t[k[0]] - t[m[-1]] < 25 and abs(np.median(y[k[:6]]) - np.median(y[m[-6:]])) < 0.12:
                m.extend(k)
                break
        else:
            out.append(list(k))
    return [np.array(k) for k in out]


def steady(t):
    """Intervals of 0.35 to 2 s that differ by less than a fifth from the one before"""
    i = np.diff(t)
    ok = (i > 0.35) & (i < 2)
    return i[1:][ok[1:] & ok[:-1] & (abs(np.diff(i)) < 0.2 * i[1:])]


def share(a, b, width=0.004, most=6.0):
    """Largest share of the clicks of b, in any 40 s, at one fixed time from a click of a, and that time"""
    top, lag = 0.0, 0.0
    for s in np.arange(max(a[0], b[0]), min(a[-1], b[-1]), 40.0):
        x, y = b[(b >= s) & (b < s + 40)], a[(a >= s - most) & (a < s + 40 + most)]
        if len(x) >= 10 and len(y) >= 10:
            d = (y[None] - x[:, None]).ravel()
            h = np.histogram(d[abs(d) < most], np.arange(-most, most + width, width))[0]
            h = h + np.r_[h[1:], 0]
            if h.max() / len(x) > top:
                top, lag = h.max() / len(x), -most + width * (h.argmax() + 1)
    return top, lag


def echo(a, b):
    """The surface echo of a buoy at 100 m comes within 0.133 s, one from the bottom within 6 s"""
    s = share(a, b), share(b, a)
    return max(s)[0] >= 0.5 or any(v >= 0.3 and abs(w) < 0.14 for v, w in s)


def cepstrum(w, fs):
    """Lags in ms, and per half of the clicks and hydrophone the mean cepstrum"""
    n, fine = 2048, 8192
    f = np.fft.rfftfreq(n, 1 / fs)
    b = (f > 2500) & (f < 16000)
    x = w.astype("f4") * np.r_[np.ones(w.shape[2] - 60), np.linspace(1, 0, 60)]
    s = np.log(abs(np.fft.rfft(x, n, axis=2)[:, :, b]) ** 2 + 1e-3)
    s = (s - s.mean(2, keepdims=True)) * np.hanning(b.sum())
    c = abs(np.fft.fft(s, fine, axis=2))
    q = np.arange(fine) / (fine * (f[1] - f[0])) * 1e3
    c = c[:, :, q < 12.5]
    return q[q < 12.5], np.stack([c[0::2].mean(0), c[1::2].mean(0)])


def spacing(w, fs):
    """Spacing in ms of the pulses inside the clicks, and whether it is clear: it must show on both hydrophones and in both halves of the clicks"""
    q, c = cepstrum(w, fs)
    step = q[1] - q[0]

    def common(x):
        x = gaussian_filter1d(x / np.median(x[:, q > 10], axis=1, keepdims=True), 0.04 / step, axis=1)
        return (x - median_filter(x, size=(1, int(1.6 / step) | 1))).min(0)

    def peak(y):
        k, about = find_peaks(y, prominence=0)
        m = (q[k] >= LOW) & (q[k] <= HIGH)
        if not m.any():
            return np.nan, 0.0
        return q[k[m][about["prominences"][m].argmax()]], about["prominences"][m].max()

    whole = common(c.mean(0))
    s, height = peak(whole)
    far = whole[(q > 10) & (q < 12)]
    height /= 1.48 * np.median(abs(far - np.median(far))) + 1e-9
    return s, height, bool(height > CLEAR and max(abs(peak(common(x))[0] - s) for x in c) < AGREE)


def in_file(path):
    with np.load(path) as z:
        d, noise, index, waves, fs = z["d"], z["noise"], z["index"], z["waves"], float(z["low"])
    good = (d[:, 4] < 0.35) & (d[:, 3] > 0.6) & (d[:, 2] > 9)
    t, y, loud, pitch = (d[good, k].astype(float) for k in (0, 1, 2, 7))
    found = []
    for k in follow(t, y):
        k = k[np.r_[True, np.diff(t[k]) > 0.12]]
        i = steady(t[k])
        if len(i) >= LEAST:
            found.append((k, i))
    found.sort(key=lambda r: -len(r[0]))
    kept = []
    for k, i in found:
        if not any(echo(t[k], t[m]) for m, _ in kept):
            kept.append((k, i))
    out = []
    for k, i in kept:
        m = np.isin(d[index, 0], t[k].astype("f4")) & (abs(d[index, 1] - np.interp(d[index, 0], t[k], y[k])) < 0.05)
        s, height, clear = spacing(waves[m], fs) if m.sum() >= 20 else (np.nan, 0.0, False)
        out.append((f"{t[k[0]]:.1f}", f"{t[k[-1]]:.1f}", len(k), f"{np.median(y[k]):.3f}", f"{np.median(i):.4f}", len(i), f"{np.median(loud[k]):.1f}",
                    f"{np.median(noise):.1f}", f"{np.median(pitch[k]):.2f}", f"{s:.3f}", f"{height:.1f}", int(clear)))
    return out


def whales(files, part, clicks_in, out, jobs):
    rows = [r for r in csv.DictReader(open(files)) if r["part"] == part and (clicks_in / (key(r["object"]) + ".npz")).exists()]
    with open(out, "w") as f, Pool(jobs) as pool:
        f.write("encounter,drift,hour,file,whale,start,end,clicks,delay,pace,steady,loud,noise,pitch,spacing,height,clear\n")
        for r, found in zip(rows, pool.imap(in_file, [clicks_in / (key(r["object"]) + ".npz") for r in rows], chunksize=4)):
            for n, w in enumerate(found):
                f.write(",".join(map(str, (r["encounter"], r["drift"], r["hour"], key(r["object"]), n, *w))) + "\n")
    print(part, len(rows), "files read")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("stage", choices=("choose", "detect", "whales"))
    a.add_argument("paths", nargs="+")
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    if a.stage == "choose":
        choose(*a.paths)
    elif a.stage == "detect":
        detect(a.paths[0], a.paths[1], Path(a.paths[2]), a.jobs)
    else:
        whales(a.paths[0], a.paths[1], Path(a.paths[2]), a.paths[3], a.jobs)
