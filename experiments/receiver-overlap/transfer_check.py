"""Recompute the four Norwegian comparisons from local waveform slices by FFT."""

from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import csv
import sys
import numpy as np
from scipy import signal


def interval(samples, index):
    # Local zero-phase filter, with 18 ms extra padding on both sides.
    data = samples[index - 3200 : index + 3201]
    b, a = signal.butter(4, [0.04, 0.4], btype="bandpass")
    v = signal.filtfilt(b, a, data.astype(float))
    k = int(np.abs(v[3150:3251]).argmax()) + 3150
    picks = []
    for h in (1200, 600):
        wave = v[k - h : k + h + 1]
        power = np.abs(np.fft.rfft(wave, 8192)) ** 2
        ac = np.fft.irfft(power, 8192)
        picks.append(100 + int(abs(ac[100:1001]).argmax()))
    return picks


def main(root, out):
    with (out / "buoy-cases.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["rule"] == "primary"]
    bydate = defaultdict(list)
    bymic = defaultdict(Counter)
    for r in rows:
        day = r["day"]
        names = sorted((root / "buoys").glob(f"{day}--*_*_{r['start']}_60.npy"))
        assert len(names) == 2
        if int(r["side"]):
            names.reverse()
        records = []
        for file, view in zip(names, ["near", "far"]):
            data = np.load(file, allow_pickle=False, mmap_mode="r")
            times = [int(r[view]), int(r[view + "2"])]
            picks = [interval(x, times[0]) for x in data]
            assert picks[0] == [int(r[view + t]) for t in ("12", "6")]
            records.append([q[0] for q in picks])
            print(
                day,
                r["start"],
                view,
                file.stem.split("_")[1],
                "gap",
                abs(times[1] - times[0]) / 100,
                "picks ms",
                [q[0] / 100 for q in picks],
            )
        for mic, (x, y) in enumerate(zip(*records)):
            bymic[mic][(int(x > 700), int(y > 700))] += 1
            if mic == 0:
                bydate[day].append([int(x > 700) - int(y > 700), (x - y) / 100])
    for m in bymic:
        print(m, bymic[m])
    for omit in [None] + sorted(bydate):
        vals = [np.mean(v, axis=0) for d, v in bydate.items() if d != omit]
        print("omit", omit, "fraction and ms", *[round(mean(z), 6) for z in zip(*vals)])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
