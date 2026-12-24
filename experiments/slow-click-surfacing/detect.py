"""detect.py DATES OUT WORKERS: two pulse tables per hour of the public Monterey 16 kHz day files.

DATES is a text file of YYYYMMDD. Each hour is fetched once with 5 s to spare on each side and is not kept.
OUT/YYYYMMDD_HH.w.npy, wide band 1.5-7.8 kHz: second of the UTC day, level, width, tilt.
OUT/YYYYMMDD_HH.l.npy, low band 1.2-3.4 kHz: second of the UTC day, level, width, peak band, high band.
"""
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d, median_filter, uniform_filter1d
from scipy.signal import butter, sosfiltfilt

FS, HEADER, BYTES = 16000, 332, 48000  # 24-bit mono
FAULT = 60000  # pulses in an hour: only a dropout, a stretch of equal samples, makes that many
URL = "https://pacific-sound-16khz.s3.amazonaws.com/{}/{}/MARS-{}T000000Z-16kHz.wav"
WIDE = butter(4, [1500, 7800], fs=FS, btype="bandpass", output="sos")
LOW = butter(4, [1200, 3400], fs=FS, btype="bandpass", output="sos")
FREQ = np.fft.rfftfreq(512, 1 / FS)
HANN = np.hanning(512)
WIDE_BANDS = [(500, 1500), (1500, 2500), (2500, 3500), (3500, 5000), (5000, 6500), (6500, 7800)]
PEAK_BANDS = [(1500, 2000), (2000, 2500), (2500, 3000), (3000, 3500)]
HIGH_BANDS = [(5000, 6500), (6500, 7800)]


def db(x):
    return 10 * np.log10(x)


def power(x):
    return abs(np.fft.rfft(x * HANN)) ** 2


def band(spectrum, limits):
    return spectrum[(FREQ >= limits[0]) & (FREQ < limits[1])]


def peaks(x, sos, factor, first):
    """Energy in 6 ms; floor = 5 s running median of every 10 ms; largest within 40 ms and over factor x floor."""
    y = sosfiltfilt(sos, x)
    energy = uniform_filter1d((y * y).astype("f4"), 96)
    floor = np.repeat(median_filter(energy[::160], 501), 160)[: len(energy)] + 1e-9
    i = np.flatnonzero((energy == maximum_filter1d(energy, 1281)) & (energy > factor * floor))
    return energy, floor, i[(i > first) & (i < len(x) - 1600)][: FAULT + 1]


def width(energy, j):
    """Milliseconds over a quarter of the peak, from 10 ms before to 50 ms after it."""
    return (energy[j - 160 : j + 800] > 0.25 * energy[j]).sum() / 16


def wide(x):
    energy, floor, index = peaks(x, WIDE, 6.0, 1000)
    rows = []
    for j in index:
        s = power(x[j - 256 : j + 256])
        level = [max(band(s, b).mean(), 1e-9) for b in WIDE_BANDS]
        rows.append((j / FS, db(energy[j] / floor[j]), width(energy, j), db(sum(level[:3]) / sum(level[3:]))))
    return np.array(rows).reshape(-1, 4)


def low(x):
    energy, floor, index = peaks(x, LOW, 4.0, 2300)
    rows = []
    for j in index:
        s = power(x[j - 256 : j + 256])
        noise = (power(x[j - 1984 : j - 1472]) + power(x[j - 1472 : j - 960])) / 2
        over = [db((band(s, b).sum() + 1e-3) / (band(noise, b).sum() + 1e-3)) for b in PEAK_BANDS + HIGH_BANDS]
        rows.append((j / FS, db(energy[j] / floor[j]), width(energy, j), max(over[:4]), max(over[4:])))
    return np.array(rows).reshape(-1, 5)


def fetch(date, start, stop):
    """Seconds start to stop of a day file as numbers; None if there is no such file."""
    span = f"{HEADER + start * BYTES}-{HEADER + stop * BYTES - 1}"
    for attempt in range(5):
        r = subprocess.run(["curl", "-sf", "--max-time", "900", "-r", span, URL.format(date[:4], date[4:6], date)], stdout=subprocess.PIPE)
        if r.returncode == 22:
            return None
        if r.returncode == 0 and len(r.stdout) == (stop - start) * BYTES:
            b = np.frombuffer(r.stdout, "u1").reshape(-1, 3).astype("i4")
            return ((b[:, 2] << 24 | b[:, 1] << 16 | b[:, 0] << 8) >> 8).astype("f4")
        time.sleep(4 * (attempt + 1))
    raise OSError(f"{date} {span}")


def hour(task):
    date, h, out = task
    names = [Path(out) / f"{date}_{h:02d}.{k}.npy" for k in "wl"]
    if all(p.exists() for p in names):
        return date, h, "have"
    start, stop = max(h * 3600 - 5, 0), min(h * 3600 + 3605, 86400)
    try:
        x = fetch(date, start, stop)
    except OSError:
        return date, h, "FAILED"
    if x is None:
        return date, h, "no file"
    blocks = x[: len(x) // 1600 * 1600].reshape(-1, 1600)
    count = [f"{(np.ptp(blocks, 1) == 0).sum() / 10:.1f}"]  # seconds of equal samples, for the log
    for find, name in zip((wide, low), names):
        parts = []
        for s in range(0, stop - start, 600):  # ten minutes at a time with 1 s to spare
            a = max(s - 1, 0)
            t = find(x[a * FS : (s + 601) * FS])
            t[:, 0] += a
            parts.append(t[(t[:, 0] >= s) & (t[:, 0] < s + 600)])
        t = np.concatenate(parts)
        t[:, 0] += start
        t = t[(t[:, 0] >= h * 3600) & (t[:, 0] < h * 3600 + 3600)]
        with open(f"{name}.tmp", "wb") as f:
            np.save(f, t)
        os.replace(f"{name}.tmp", name)
        count.append(len(t))
    return date, h, *count


if __name__ == "__main__":
    dates = open(sys.argv[1]).read().split()
    Path(sys.argv[2]).mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        for r in pool.map(hour, [(d, h, sys.argv[2]) for d in dates for h in range(24)]):
            print(*r, flush=True)
