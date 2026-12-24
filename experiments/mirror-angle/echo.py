"""Pressure-only votes. Run before attaching voltage references."""

import csv
import sys
from pathlib import Path
from statistics import median

import numpy as np
from scipy.signal import butter, correlate, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import get

N = 25000
TIMES = range(600000, 1000000, N)
SCALE = (1.0,) + (1 + 0.38 * (2 / 3) ** 0.5 / 19.4,) * 3


def band(path):
    a = np.fromfile(path, "<f4").astype(float)
    if a.shape != (21 * get.RATE,) or not np.isfinite(a).all():
        raise ValueError("bad signal")
    return sosfiltfilt(
        butter(4, [3000, 22000], btype="bandpass", fs=get.RATE, output="sos"), a
    )


def cosines(x, y, lo, hi):
    n = len(x)
    if not 0 <= lo <= hi <= len(y) - n:
        raise ValueError("incomplete window")
    part = y[lo : hi + n]
    power = np.r_[0.0, np.cumsum(part**2)]
    norm2 = (x @ x) * (power[n:] - power[:-n])
    if not np.isfinite(norm2).all() or min(norm2) <= 0:
        raise ValueError("bad power")
    return correlate(part, x, "valid", method="fft") / np.sqrt(norm2)


def votes(signal, start, n=N):
    v = cosines(signal[start : start + n], signal, start + 60, start + 250)
    return int(v.argmin() + 60), int(v.argmax() + 60)


def predict(low, high, hidden):
    keep = [j for j in range(4) if j != hidden]

    def adjust(v):
        return round(SCALE[hidden] * median(v[j] / SCALE[j] for j in keep))

    return adjust(low), median(low[j] for j in keep), adjust(high)


def issue(root):
    yield [
        "id",
        "start",
        "phone",
        "negative",
        "positive",
        "spatial",
        "plain",
        "same_sign",
        "model",
    ]
    for i in get.IDS:
        *pressure, _, track = get.files(root, i)
        sensors = list(map(band, pressure))
        d, g = get.geometry(*np.fromfile(track, "<f8").reshape(3, 21))
        for t in TIMES:
            s = t // get.RATE
            low, high = zip(*(votes(a, t + round(d[s])) for a in sensors), strict=True)
            for j, k in enumerate(get.PHONES):
                yield [i, t, k, low[j], high[j], *predict(low, high, j), round(g[s])]


if __name__ == "__main__":
    csv.writer(sys.stdout, lineterminator="\n").writerows(issue(Path(sys.argv[1])))
