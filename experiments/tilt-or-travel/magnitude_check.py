"""Rebuild the four magnitude comparisons with backward runs and augmented least squares."""
import csv
import sys
from math import expm1
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rise_check import EARLY, LATE, T, episodes, read_calls, refit

ROOT = Path(__file__).resolve().parents[1]
FIVE = "14_114b 15_061b 15_078a 15_085a 15_090a".split()
PANELS = {
    "P": (list(EARLY), sorted(LATE + ["16_103a"])),
    "A": (FIVE, ["14_106b", "14_119b", "16_133a"]),
    "B": (["14_114b", "15_061b", "15_085a"], ["15_078c", "15_090b", "15_091b", "15_100a"]),
    "C": (FIVE, ["16_133b"]),
}
STOPS = {"14_106b": 32145, "14_119b": 31590, "15_090b": 32455}


def intervals(path, left, right):
    with (ROOT / path).open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            yield row["tag"][2:], (round(float(row[left])*T), round(float(row[right])*T))


def reconstruct(s01, folder, s19):
    roster = sorted({tag for pair in PANELS.values() for group in pair for tag in group})
    extra = {"103a", "133a", "133b"}
    calls = list(read_calls(s01, False, {d[3:] for d in roster} - extra))
    calls.extend(read_calls(s19, True, extra))
    wear = dict(intervals("behaviour-labels/deployments.csv", "on_whale_s", "off_whale_s"))
    faults = list(intervals("pressure-faults/faults.csv", "start_s", "end_s"))
    for day in roster:
        marks = {i: m for i, rec, _, m in calls if rec[2:6] == day[3:]}
        on, off = wear[day]
        selected = list(episodes(day, calls, folder, np.inf, details=False,
                                 stop_seconds=STOPS.get(day, np.inf)))
        kept = 0
        for i, x, y in selected:
            first, _, t = marks[i][:3]
            # Undo log(1 + elapsed) to recover the active run's first integer.
            k = t - round(expm1(x[5])*T)
            end = t + round(y*T)
            assert k % T == end % T == 0
            start = min(k-3*T, t-6*T, first-3*T)
            if not (on <= start and end <= off):
                print("wear exclusion", day, i)
                continue
            if any(d == day and a <= end and b >= start for d, (a, b) in faults):
                print("pressure exclusion", day, i)
                continue
            kept += 1
            yield day, i, x[:-1], y  # Drop signed contrast. Magnitude is now last.
        print("date", day, "selected", len(selected), "kept", kept)


def report(label, training, test, rows):
    assert {d[:-1] for d in training}.isdisjoint(d[:-1] for d in test)
    days, ids, x, y = zip(*(r for r in rows if r[0] in training + test))
    days, x, y = map(np.asarray, (days, x, y))
    train = np.isin(days, training)
    base, _ = refit(x[:, :-1], y, train)
    magnitude, slope = refit(x, y, train)
    pred = np.maximum(0, np.column_stack((base, magnitude)))
    print("panel", label, "train", train.sum(), "test", (~train).sum(), "slope", slope)
    errors = []
    for day in test:
        sel = days == day
        if not sel.any():
            print("empty", label, day)
            continue
        for j in np.flatnonzero(sel):
            print("case", label, day, ids[j], *(f"{v:.8f}" for v in (y[j], *pred[j])))
        errors.append(np.abs(y[sel, None] - pred[sel]).mean(axis=0))
        print("MAE", label, day, *errors[-1])
    if errors:
        print("equal-date MAE", label, *np.mean(errors, axis=0))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("magnitude_check.py S01.csv S06_FOLDER S19A.csv")
    rows = list(reconstruct(*map(Path, sys.argv[1:])))
    for label, (training, test) in PANELS.items():
        report(label, training, test, rows)
