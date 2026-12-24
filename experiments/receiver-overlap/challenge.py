"""Prespecified follow-ups on all 19 screened pairs, including competitors and shams."""

from collections import Counter
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from pathlib import Path
from runpy import run_path
import sys
import numpy as np
from scipy import signal
from scipy.io.wavfile import read

algo = run_path(str(Path(__file__).with_name("array.py")))
MS = 72
ORDER = np.array(list(permutations(range(5), 3)))
DIFF = abs(ORDER[:, :, None] - ORDER[:, None, :])


def spectrum(x, m, positive=False):
    n = 2 ** ((2 * len(x) - 1).bit_length())
    r = np.fft.irfft(abs(np.fft.rfft(x, n)) ** 2, n)[m : 10 * m + 1]
    return int(np.argmax(r if positive else abs(r)) + m)


def reread(file, idx, ch):
    """Use raw PCM through scipy's memmap, locally filtered, then FFT at native rate."""
    fs, data = read(file, mmap=True)
    mid = 4 * idx
    w = data[mid - 14400 : mid + 14401, ch - 1].astype(float)
    band = signal.butter(4, [2000, 20000], btype="bandpass", output="sos", fs=fs)
    return signal.sosfiltfilt(band, w)[14400 - 3456 : 14400 + 3457]


def possible(times, speed):
    t = abs(times[:, :, None] - times[:, None, :]).max(axis=0)
    return set(np.nonzero((t <= MS + DIFF * 20000 * MS / speed).all(axis=(1, 2)))[0])


def screen(t):
    x = list(algo["candidates"](t))
    return x, [
        r
        for r in x
        if r["span"] <= 55 * MS and min(r["support1"], r["support2"]) >= 2 and not r["others"]
    ]


def check(args):
    n, file, reference = args
    fs, data = read(file, mmap=True)
    band = signal.butter(4, [2000, 20000], btype="bandpass", output="sos", fs=fs)
    ev = [algo["peaks"](signal.sosfiltfilt(band, data[:, k].astype(float))[::4]) for k in (2, 3, 4)]
    counts = Counter()
    for sign in (-1, 1):
        dummy = algo["triples"](ev, sign * MS * 500)
        allpairs, kept = screen(dummy)
        counts[f"{sign} triples"] += len(dummy)
        counts[f"{sign} pairs"] += len(allpairs)
        counts[f"{sign} kept"] += len(kept)
    rows = []
    if not reference:
        return counts, rows
    t = algo["triples"](ev, 0)
    assert len(screen(t)[1]) == len(reference)
    d = t - t[:, :1]
    for r in reference:
        i, j = r["first"], r["second"]
        c, f = r["close"], r["far"]
        a, b = t[i], t[j]
        assert b[c - 3] - a[c - 3] == r["gap"] and abs(b[f - 3] - a[f - 3]) == r["far_gap"]
        out = dict(file=n, first=i, second=j, close=c, far=f, gap=r["gap"], far_gap=r["far_gap"])
        for speed in [1500, 1400]:
            out["orders" + str(speed)] = len(possible(t[[i, j]], speed))
        # Is the pairing at the same lag repeated on the same apparent paths?
        u, v = [
            np.flatnonzero((abs(d - d[k]).max(axis=1) <= MS) & (abs(t[:, 0] - t[k, 0]) > 30 * MS))
            for k in [i, j]
        ]
        out["repeated"] = int((abs((t[v, 0] - t[u, 0, None]) - (b[0] - a[0])) <= MS).sum())
        delta = abs(ev[f - 3][0] - a[f - 3])
        out["unlinked"] = int(((delta > 2 * MS) & (delta <= 10 * MS)).sum())
        for label, ch in [("close", c), ("far", f)]:
            x = reread(file, a[ch - 3], ch)
            w = x[::4]
            out[label + "_native"] = spectrum(x, 288)
            out[label + "_lag"] = spectrum(w, MS)
            assert out[label + "_lag"] == r["first_" + label + "_12"]
            out[label + "_positive"] = spectrum(w, MS, True)
            if label == "close":
                for sign, op in [(1, "suppress"), (-1, "mirror")]:
                    dist = abs(np.arange(-12 * MS, 12 * MS + 1) - sign * r["gap"]) / MS
                    weight = 0.5 - 0.5 * np.cos(np.pi * np.clip((dist - 0.6) / 0.4, 0, 1))
                    out[op] = spectrum(w * weight, MS)
        rows.append(out)
    return counts, rows


def summary(root, out):
    reference = []
    with (out / "array-events.csv").open() as f:
        for r in csv.DictReader(f):
            if r["screen"] == "1":
                reference.append({k: int(v) for k, v in r.items()})
    files = algo["M"].read_text().splitlines()
    tasks = [
        (i, root / "receiver" / line.split()[1], [r for r in reference if r["file"] == i])
        for i, line in enumerate(files, 1)
    ]
    counts = Counter()
    rows = []
    with ProcessPoolExecutor(3) as pool:
        for tally, part in pool.map(check, tasks):
            counts.update(tally)
            rows.extend(part)
    algo["save"](out / "stress.csv", rows)
    print("decoys", dict(counts))
    print("native and 72 kHz arrays checked at all", len(rows), "first arrivals")
    print(
        "files",
        Counter(r["file"] for r in rows),
        "directions",
        Counter((r["close"], r["far"]) for r in rows),
    )
    for k in ["lag", "positive", "native"]:
        cut = 7 * (288 if k == "native" else 72)
        print(k, Counter((r["close_" + k] > cut, r["far_" + k] > cut) for r in rows))
    for k in ["close_lag", "suppress", "mirror"]:
        print(
            k,
            "long / near gap among long / near gap overall",
            sum(r[k] > 504 for r in rows),
            sum(r[k] > 504 and abs(r[k] - r["gap"]) <= 7.2 for r in rows),
            sum(abs(r[k] - r["gap"]) <= 7.2 for r in rows),
        )
    for k in ["unlinked", "repeated", "orders1500", "orders1400"]:
        print(k, Counter(r[k] for r in rows))
        for test in (False, True):
            print(
                test,
                Counter(
                    (r["close_lag"] > 504, r["far_lag"] > 504) for r in rows if bool(r[k]) == test
                ),
            )
    for speed in (1500, 1400):
        chosen = []
        for r in reference:
            times = np.array([[r[k + str(c)] for c in (3, 4, 5)] for k in ("first", "second")])
            chosen.append(possible(times, speed))
        common = set.intersection(*chosen)
        print(
            "orders common to every pair",
            speed,
            len(common),
            "most pairs for one order",
            max(sum(i in a for a in chosen) for i in range(len(ORDER))),
        )
    groups = {r["file"] for r in rows}
    effects = [int(r["close_lag"] > 504) - int(r["far_lag"] > 504) for r in rows]
    omit = [np.mean([v for r, v in zip(rows, effects) if r["file"] != n]) for n in groups]
    print("first-pick excess / omit file range", np.mean(effects), min(omit), max(omit))


if __name__ == "__main__":
    summary(*map(Path, sys.argv[1:]))
