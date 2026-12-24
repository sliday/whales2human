"""Exploratory travel-time check on the archive's recorded speaker signal."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.signal import correlate, find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
from array_inputs import CONTROL, RATE, names, verify
from score import band


def response(source, receiver, start, shift):
    n = RATE // 4
    tx = source[start:start + n]
    lo = start + shift + 4000
    rx = receiver[lo:lo + n + 2500]
    products = correlate(rx, tx, mode="valid", method="fft")
    power = np.r_[0, np.cumsum(rx * rx)]
    coefficient = products / np.sqrt((tx @ tx) * (power[n:] - power[:-n]))
    peaks = find_peaks(abs(coefficient), height=.15, distance=60)[0]
    # Check the selected peaks by direct multiplication.
    for p in peaks:
        cut = rx[p:p + n]
        check = (cut @ tx) / (np.linalg.norm(cut) * np.linalg.norm(tx))
        if abs(check - coefficient[p]) > 1e-8:
            raise ValueError("Peak arithmetic disagrees")
    return peaks + 4000


def check(directory, output):
    paths = [verify(directory / name) for name in names(CONTROL)]
    *sensors, source = [band(np.fromfile(path, "<f4").astype(float), RATE, 22_000)
                        for path in paths[:-1]]
    distance, buoy, speaker = np.fromfile(paths[-1], "<f8").reshape(3, 21)
    direct = RATE * np.hypot(distance, buoy - speaker) / 1450
    image = RATE * np.hypot(distance, buoy + speaker) / 1450
    rows = []
    for t in range(6 * RATE, 10 * RATE, RATE // 4):
        expected = direct[t // RATE]
        gap = image[t // RATE] - expected
        pulses = [response(source, rx, t, 0) for rx in sensors]
        shifted = sum(len(response(source, rx, t, 13700)) for rx in sensors)
        first = [int(p[0]) if len(p) else None for p in pulses]
        later = [int(p[1] - p[0]) if len(p) >= 2 else None for p in pulses]
        ok = (all(p is not None and abs(p - expected) <= 400 for p in first)
              and max(first) - min(first) <= 36
              and all(g is not None and abs(g - gap) <= 30 for g in later))
        rows.append([t, round(expected, 2), round(gap, 2), *first, *later, shifted, int(ok)])
    with output.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["sample", "expected", "expected_gap", "top", "a", "b", "c",
                         "gap_top", "gap_a", "gap_b", "gap_c", "shift_peaks", "pass"])
        writer.writerows(rows)
    print(f"Four-channel control {sum(r[-1] for r in rows)}/{len(rows)}, "
          f"shifted peaks {sum(r[-2] for r in rows)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    check(args.directory, args.output)
