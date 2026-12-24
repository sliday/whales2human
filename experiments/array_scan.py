"""Usage: python3 -I experiments/array_scan.py WAV_DIR

Are two whales exchanging codas in the released half hour of the 2018 vertical array (S06, deployment 1)? A quick scan.

Clicks on channel 3 are matched on channels 4 and 5. Clicks with the same two delays form a run. Every run that could be a
coda is printed. Whales within 0.4 ms of each other count as one, and faint or crowded codas are missed.
"""

import multiprocessing
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt

FS, HALF, REACH = 48000, 38, 806  # Hz; samples of half a matched click; samples of the largest delay, 16.8 ms
SAME, PAUSE, ECHO = 0.4, 0.5, 0.03  # ms between clicks of one run; s that end it; s within which a click repeats
LOUD = 14  # dB over the noise


def match(ref, y):
    total = np.cumsum(np.concatenate([[0.0], y.astype(float) ** 2]))
    r = np.abs(np.correlate(y, ref, "valid")) / np.sqrt((total[len(ref) :] - total[: -len(ref)]) * float(ref @ ref) + 1e-9)
    return (r.argmax() - REACH) / FS * 1000, r.max()


def clicks(path):
    """Rows of time (s), level (dB) and the delays (ms) of channels 4 and 5 after channel 3."""
    rate, x = wavfile.read(path)
    y = np.stack([resample_poly(x[:, c].astype(np.float32), 1, rate // FS) for c in (2, 3, 4)])
    y = sosfiltfilt(butter(4, (2500, 15000), "bandpass", fs=FS, output="sos"), y, axis=1).astype(np.float32)
    e, half = uniform_filter1d(y[0] ** 2, 24), FS // 2
    noise = np.maximum(np.median(e[: len(e) // half * half].reshape(-1, half), axis=1), 1e-9)
    e = e / np.interp(np.arange(len(e)), (np.arange(len(noise)) + 0.5) * half, noise)
    out = []
    for p in find_peaks(e, height=8, distance=192)[0]:
        if HALF + REACH <= p < len(e) - HALF - REACH:
            found = [match(y[0, p - HALF : p + HALF], y[c, p - HALF - REACH : p + HALF + REACH]) for c in (1, 2)]
            if min(r for _, r in found) > 0.6:
                out.append((p / FS, 10 * np.log10(e[p]), *(d for d, _ in found)))
    return np.array(out).reshape(-1, 4)


def runs(c):
    live, done = [], []
    for q in c:
        done += [r for r in live if q[0] - r[-1][0] > PAUSE]
        live = [r for r in live if q[0] - r[-1][0] <= PAUSE]
        off = [np.abs(np.median([p[2:] for p in r[-3:]], axis=0) - q[2:]).max() for r in live]
        if off and min(off) < SAME:
            r = live[int(np.argmin(off))]
            if q[0] - r[-1][0] > ECHO:
                r.append(q)
        else:
            live.append([q])
    return sorted((np.array(r) for r in done + live if len(r) > 3), key=lambda r: r[0, 0])


def main():
    files = sorted(Path(sys.argv[1]).glob("*deployment1*.wav"))
    with multiprocessing.get_context("fork").Pool() as pool:
        c = np.concatenate([q + [60 * i, 0, 0, 0] for i, q in enumerate(pool.map(clicks, files, chunksize=1))])
    print(len(files), "files,", len(c), "clicks with two delays")
    for r in runs(c):
        gaps, (level, d4, d5) = np.diff(r[:, 0]), np.median(r[:, 1:], axis=0)
        near = c[np.abs(c[:, 2:] - (d4, d5)).max(1) < 0.6, 0]
        before, after = near[near < r[0, 0]], near[near > r[-1, 0]]
        alone = min(r[0, 0] - before.max(initial=-99), after.min(initial=1e4) - r[-1, 0])
        if level >= LOUD and 0.05 < gaps.min() and gaps.max() < 0.45 and alone > 1.5 * gaps.max():
            print(f"{r[0, 0]:7.1f} s  delays {d4:+6.1f} {d5:+6.1f} ms  {level:.0f} dB  gaps", *(f"{1000 * g:.0f}" for g in gaps), "ms")


if __name__ == "__main__":
    main()
