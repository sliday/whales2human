"""Reproduce T-1543 from a local Cabrera table and clips."""
import itertools
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy import signal

loader = runpy.run_path(str(Path(__file__).with_name("id_cabrera_data.py")))


def score(x, fs):
    start = (len(x) - 5 * fs) // 2
    sos = signal.butter(4, [2000, 24000], fs=fs, btype="bandpass", output="sos")
    y = signal.sosfiltfilt(sos, x[start:start + 5 * fs])
    peaks = signal.find_peaks(abs(y), distance=fs // 20)[0]
    h = fs // 100
    peaks = peaks[(peaks >= h) & (peaks <= len(y) - h)]
    if len(peaks) < 8:
        raise ValueError("Insufficient peaks")
    best = sorted(peaks, key=lambda p: -abs(y[p]))[:8]
    curves = []
    for p in sorted(best):
        w = y[p-h:p+h]
        w = w - w.mean()
        ac = signal.correlate(w, w, method="fft")[len(w)-1:]
        if not ac[0] > 0:
            raise ValueError("No window energy")
        curves.append(ac[480:1201] / ac[0])

    def lag(rows):
        return 480 + int(np.argmax(np.median(rows, axis=0)))

    return (lag(curves[::2]), lag(curves[1::2]), lag(curves[:4]), lag(curves[4:]))


def report(rows, field, primary):
    sample = [r for r in rows if r["primary"] or not primary]
    days = sorted({r["day"] for r in sample})
    print(field, "primary" if primary else "all")
    by_class = {}
    for kind in ("PM", "D"):
        group = [r for r in sample if r["species"] == kind]
        print(kind, "agree", sum(r[field] <= 24 for r in group), "/", len(group))
        by_class[kind] = np.array([np.mean([r[field] for r in group if r["day"] == day])
                                   for day in days])
    diff = by_class["D"] - by_class["PM"]
    print("day PM_ms D_ms delta_ms omit_ms")
    for i, day in enumerate(days):
        print(day, *(round(v/240, 6) for v in (by_class["PM"][i], by_class["D"][i],
                                               diff[i], np.delete(diff, i).mean())))
    print("mean_ms", diff.mean()/240, "omit early/late", diff[3:].mean()/240, diff[:3].mean()/240)
    if primary:
        tail = sum(np.dot(diff, signs) >= diff.sum() for signs in itertools.product([-1, 1], repeat=6))
        print("one-sided", tail, "/64")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    rows = loader["select"](root)
    print("id day label primary odd even first last (samples)")
    for r in rows:
        a, b, c, d = score(*loader["read"](root, r))
        print(r["id"], r["day"], r["species"], r["primary"], a, b, c, d)
        r.update(alternating=abs(a-b), contiguous=abs(c-d))
    for field in ("alternating", "contiguous"):
        for primary in (True, False):
            report(rows, field, primary)
