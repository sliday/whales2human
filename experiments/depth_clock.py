"""Exploratory timing check. Run from the checkout with Python -I."""
import csv
import sys
from collections import Counter, defaultdict
from itertools import product
from math import floor
from pathlib import Path
from runpy import run_path
from statistics import mean, median

import numpy as np

HERE = Path(__file__).resolve().parent
replay = run_path(str(HERE / "departure.py"))


def cases(root, source):
    calls = defaultdict(list)
    paths = {}
    for path in replay["inputs"](root, False):
        if path.parent.name == source:
            replay["read_calls"](path, calls)
        elif path.suffix == ".mat":
            paths["sw" + path.name[5:9]] = path
    depth = {tag: replay["pressure"](p, tag)[0] for tag, p in paths.items()}
    excluded = Counter()
    groups = defaultdict(list)
    with (HERE / "departure-events.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            tag, sample = row["tag"], int(row["sample"])
            window = sorted((c.start, c) for c in calls[tag] if 0 <= c.start - sample/10 < 60)
            if not window:
                excluded["no start"] += 1
                continue
            start, c = window[0]
            lag = start - sample / 10
            if len(window) > 1 and window[1][0] == start:
                excluded["tie"] += 1
            elif c.span is None:
                excluded["short or invalid"] += 1
            elif c.span >= .5:
                excluded["slow"] += 1
            elif lag + c.span >= 60:
                excluded["late"] += 1
            else:
                trace = depth[tag][sample:sample + 601]
                if len(trace) != 601 or not np.isfinite(trace).all():
                    raise ValueError(f"Incomplete pressure at {tag} {sample}")
                groups[row["date"]].append((tag, sample, c.row, lag, trace))
    print(source, "excluded", dict(excluded))
    return {day: sorted(rows) for day, rows in groups.items()}


def score(groups, shifts, details=False):
    data = {}
    for day, shift in zip(groups, shifts, strict=True):
        rows = groups[day]
        data[day] = []
        for i, (tag, sample, row, _, trace) in enumerate(rows):
            lag = rows[(i + shift) % len(rows)][3]
            data[day].append((lag, trace[floor(10*lag)], trace, tag, sample, row))
    errors = []
    for day, test in data.items():
        train = [x for d, group in data.items() if d != day for x in group]
        clock = median(x[0] for x in train)
        threshold = median(x[1] for x in train)
        pairs = []
        for lag, depth, trace, tag, sample, row in test:
            crossings = np.flatnonzero(trace >= threshold)
            alarm = crossings[0] / 10 if len(crossings) else None
            clock_error = abs(clock - lag)
            depth_error = abs(alarm - lag) if alarm is not None else 60
            pairs.append((clock_error, depth_error))
            if details:
                print(f"{day} {tag} {sample} row={row} onset={lag:.4f} depth={depth:.2f} "
                      f"clock={clock:.4f} target={threshold:.2f} alarm={alarm} "
                      f"errors={clock_error:.4f},{depth_error:.4f}")
        errors.append(tuple(map(mean, zip(*pairs))))
        if details:
            print(f"Date {day} n={len(test)} time={errors[-1][0]:.4f} depth={errors[-1][1]:.4f}")
    a, b = map(mean, zip(*errors))
    return a, b, sum(y < x for x, y in errors)


def report(groups):
    n = len(groups)
    if n < 4:
        print("Too few dates")
        return
    clock, depth, wins = score(groups, [0]*n, True)
    print(f"Clock={clock:.5f} depth={depth:.5f} gain={clock-depth:.5f} depth wins={wins}/{n}")
    for omit in groups:
        subset = {d: g for d, g in groups.items() if d != omit}
        a, b, _ = score(subset, [0]*(n-1))
        print(f"Without {omit} gain={a-b:.5f}")
    gains = []
    for shifts in product(*(range(len(g)) for g in groups.values())):
        a, b, _ = score(groups, shifts)
        gains.append(a-b)
    print("Rotations at least as favorable for depth:", sum(x >= clock-depth-1e-10 for x in gains), "/", len(gains))


if __name__ == "__main__":
    for table in ("S01", "S22"):
        report(cases(Path(sys.argv[1]), table))
