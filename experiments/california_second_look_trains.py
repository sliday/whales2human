"""Usage: python3 -s -E experiments/california_second_look_trains.py DATA_DIR

Do the nine leads go on as regular trains that the finder's correlation cut hid? Written after the review of 23 December 2026.
Run california_second_look.py DATA_DIR S19A.csv first: this reads its item sounds and recordings. Prints for each lead
- clicks that carry its row on at its delay and level (goes_on), their times, and the 95th percentile at other delays;
- how often two looks notice a train put there on purpose: the lead's own clicks, taken from both hydrophones, go on for
  PLANTED more steps of its median gap (each varied by 5%), 40 times. "Before" is part E of the rule with the finder's clicks,
  "now" is goes_on. This tells how much a silence is worth.
Needs numpy, scipy and the flac command.
"""

import sys
from pathlib import Path

import numpy as np

import array_codas as ac
import california_codas as ca
import california_second_look as sl

PLANTED, TRIALS, FS = 8, 40, ca.FS
WINDOW = 25  # s kept around the lead for the planting


def going_on(c, row, delay):
    """Part E's count with the finder's clicks, as in california_second_look.measure."""
    t, n = c[np.abs(c[:, 2] - delay) <= 0.15, 0], 0
    for a, b in ((row[0] - 10, row[0] - 0.005), (row[-1] + 0.005, row[-1] + 10)):
        k = t[(t > a) & (t < b)]
        n += int((np.abs(np.diff(k) / np.median(np.diff(row)) - 1) < 0.2).sum())
    return n


def carried_on(x, row, delay, rng):
    """The recording with the row carried on by its own clicks, both hydrophones cut together."""
    x, at = x.copy(), row[-1]
    fade = np.r_[np.linspace(0, 1, 25), np.ones(150), np.linspace(1, 0, 75)]
    for _ in range(PLANTED):
        at += np.median(np.diff(row)) * rng.normal(1, 0.05)
        p, q = int(rng.choice(row) * FS) - 50, int(at * FS) - 50
        for ch in (0, 1):
            late = int(round(ch * delay * FS / 1000))
            if q + late + 250 < x.shape[1]:
                x[ch, q + late : q + late + 250] += x[ch, p + late : p + late + 250] * fade
    return x


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    out = Path(sys.argv[1]) / "second-look"
    leads = sorted((r for r in sl.rd(sl.ITEMS) if r["kind"] == "lead"), key=lambda r: int(r["lead"]))
    print(f"clip | clicks that carry it on | 95% of other delays | shown as a train | trains of {PLANTED} more clicks noticed before, now, of {TRIALS}\n")
    times = []
    for it in leads:
        with np.load(out / f"item{int(it['number']):02d}.npz") as z:
            row, delay = z["row"], float(z["delay"])
        level = float(it["level_found_db"])
        x = ca.decode(next(p for p in out.glob("*.flac") if it["file"].endswith(p.stem)).read_bytes())[0]
        before, after, chance, train = sl.goes_on(sl.peaks(ac.bandpass(x)), row, delay, level)
        first = max(0, int((row[0] - WINDOW) * FS))
        cut, own, rng, seen = x[:, first : int((row[-1] + WINDOW) * FS)], row - first / FS, np.random.default_rng(int(it["lead"])), [0, 0]
        for _ in range(TRIALS):
            y = carried_on(cut, own, delay, rng)
            seen[0] += going_on(ca.clicks(y)[0], own, delay) >= 3
            seen[1] += sl.goes_on(sl.peaks(ac.bandpass(y)), own, delay, level)[3]
        print(it["lead"], len(before) + len(after), f"{chance:.1f}", "yes" if train else "no", f"{seen[0]}, {seen[1]}", sep=" | ")
        times.append(f"clip {it['lead']}, {row[0]:.2f} to {row[-1]:.2f} s; before: {' '.join(f'{v:.2f}' for v in before) or 'none'}; after: {' '.join(f'{v:.2f}' for v in after) or 'none'}")
    print("\ntimes of the clicks that carry each row on, s", *times, sep="\n")


if __name__ == "__main__":
    main()
