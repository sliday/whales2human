"""Post-score diagnosis. No changes to the pressure decisions."""

import sys
from pathlib import Path
from statistics import median

import numpy as np
from scipy.signal import correlate

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs
from detect import band, starts


def locate(x, y, start, radius):
    if start < radius or start + radius + len(x) > len(y):
        raise ValueError("coverage")
    z = y[start - radius : start + radius + len(x)]
    power = np.r_[0.0, np.cumsum(z**2)]
    den = np.sqrt((x @ x) * (power[len(x) :] - power[: -len(x)]))
    if not np.isfinite(den).all() or min(den) <= 0:
        raise ValueError("bad power")
    cc = abs(correlate(z, x, mode="valid", method="fft")) / den
    j = int(np.argmax(cc))
    v = z[j : j + len(x)]
    assert abs(cc[j] - abs(v @ x) / np.linalg.norm(v) / np.linalg.norm(x)) < 1e-9
    return cc[j], j - radius


def estimate(votes):
    offsets = [k for z, k in votes if z >= 0.15]
    return round(median(offsets)) if len(offsets) >= 12 else None


def group(voltage, signals, times, shift=0, radius=50000, first=0):
    if shift is None:
        return "abstain", []
    hits = 0
    votes = []
    for j in range(first, 16):
        x = voltage[100000 + j * 25000 : 125000 + j * 25000]
        row = [locate(x, y, times[j] + shift, radius) for y in signals]
        hits += int(sum(z >= 0.15 for z, k in row) >= 3)
        votes.extend(row)
    return hits, votes


def run(root, day):
    paths = [inputs.files(root, day, i) for i in range(len(inputs.schedule(day)[1]))]
    drive = [band(np.fromfile(v, "<f4")) for *_, v, r in paths]
    print(
        day,
        "rows pressure; columns voltage; n=16 each. Offset ticks from predicted start.",
    )
    for i, ps in enumerate(paths):
        signals = [band(np.fromfile(p, "<f4")) for p in ps[:4]]
        times = starts(np.fromfile(ps[-1], "<f8"))
        trials = [group(w, signals, times) for w in drive]
        print(
            i,
            "support",
            *(n for n, row in trials),
            "maxima",
            *(f"{max(row)[0]:.5f}" for n, row in trials),
        )
        votes = trials[i][1]
        good = [k for z, k in votes if z >= 0.15]
        shift = estimate(votes[:32])
        if i == 0:
            ref = shift
        print(
            "listed votes",
            len(good),
            "min/median/max",
            (min(good), median(good), max(good)) if good else "NA",
        )
        print(
            "early shift",
            shift,
            "last 8 own/first",
            group(drive[i], signals, times, shift, 400, 8)[0],
            group(drive[i], signals, times, ref, 400, 8)[0],
        )


if __name__ == "__main__":
    for day in inputs.DATES[1:]:
        run(Path(sys.argv[1]), day)
