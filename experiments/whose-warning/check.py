"""Recount T-1785 from a time-ordered stream, without importing the scorer."""
import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import defaultdict, deque
from decimal import Decimal
from fractions import Fraction
from heapq import merge
from itertools import pairwise
from statistics import mean

# Offsets in milliseconds.
CLOCKS = {"sw14_119b": 1870170, "sw15_061c": 3833840,
          "sw15_090b": 1449720, "sw18_140b": 2093460,
          "sw19_241b": 4230110, "sw21_215b": 13570050}
NS = 1_000_000_000


def inputs(path):
    tracks = {name: [] for name in CLOCKS}
    for name in ("sw14_119a", "sw15_061b", "sw15_090a", "sw18_140a", "sw19_241a", "sw21_215a"):
        tracks[name] = []
    with open(path, "rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
        if digest != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
            raise ValueError("Check input digest")
        source.seek(0)
        next(source)
        for line in source:
            index, elapsed, label, z = line.split()
            tag = label[1:-1].decode()
            if tag in tracks:
                time = round(Decimal(elapsed.decode()).scaleb(9))
                time += CLOCKS.get(tag, 0) * 1_000_000
                tracks[tag].append((time, int(index[1:-1]), float(z) if z != b"NA" else math.nan))
    return tracks


def classify(window):
    if len(window) < 11:
        return None
    if not all(math.isfinite(z) for _, _, z in window) or window[-1][2] < 100:
        return None
    gaps = [right[0]-left[0] for left, right in pairwise(window)]
    ref = sorted(gaps[4:9])[2]
    fraction = Fraction(gaps[-1], ref)
    if not Fraction(19, 20) <= fraction <= Fraction(7, 5):
        return None
    return (int(fraction >= Fraction(21, 20)), window[0][2] < window[-1][2],
            ref // 100_000_000)


def unique(a, b):
    # Slide the left end of a queue of nearby lags.
    active = deque()
    for lag in sorted(x[0]-y[0] for x in a for y in b):
        if abs(lag) > 3 * NS:
            continue
        while active and lag - active[0] > 4_000_000:
            active.popleft()
        active.append(lag)
        if len(active) >= 4:
            return False
    return True


def stream(sender, receiver, tracks):
    # Delay each A event by two seconds. A wins ties. No future event
    # is passed to the decision. Settle a pending bet at the next B mark.
    events = (sorted((row[0] + delay, role, row) for row in tracks[tag])
              for role, tag, delay in [(0, sender, 2 * NS), (1, receiver, 0)])
    a, b = deque(maxlen=11), deque(maxlen=11)
    age = -1
    pending = None
    for now, role, row in merge(*events):
        history = a if role == 0 else b
        if role and pending is not None:
            yield (*pending, int(now - b[-1][0] >= 3 * NS))
            pending = None
        if not history or not 200_000_000 <= row[0]-history[-1][0] <= 2_500_000_000:
            history.clear()
            if role:
                age = -1
        history.append(row)
        if not role:
            continue
        age += 1
        if len(a) < 11 or len(b) < 11 or now-a[-1][0] > 3_500_000_000:
            continue
        if abs(a[-1][2]-b[-1][2]) < 10:
            continue
        left, right = classify(a), classify(b)
        if left is None or right is None or not unique(a, b):
            continue
        cell = (receiver, now // (120*NS), left[1], right[1],
                age < 30, age < 100, right[2])
        pending = (cell, a[-1][1], row[1], left[0], right[0])


def recount(rows, own):
    # Count all discordant pairs, giving each pair 1 / cell size.
    cells = defaultdict(lambda: [[], []])
    for key, _, b, a_late, b_late, pause in rows:
        change, fixed = (b_late, a_late) if own else (a_late, b_late)
        cells[key, fixed][change].append((b, pause))
    gain = weight = Fraction(0)
    matched = set()
    for early, late in cells.values():
        size = len(early) + len(late)
        weight += Fraction(len(early) * len(late), size)
        for i, first in early:
            for j, second in late:
                matched.update((i, j))
                gain += Fraction(second - first, size)
    return matched, float(1000 * gain / weight)


def common(rows, tracks, tags):
    """Post hoc check in common.md. Order columns as neither, A, B, both."""
    times = {tag: sorted(t for t, _, _ in tracks[tag]) for tag in tags}
    clock = {index: t for tag in tags for t, index, _ in tracks[tag]}
    cells = defaultdict(lambda: [[], [], [], []])
    for key, a, b, late_a, late_b, pause in rows:
        cells[key][late_a + 2 * late_b].append((a, b, pause))

    weights = []
    after, before = [0.0]*4, [0.0]*4
    example = None
    missing = 0
    count = 0
    for key, groups in cells.items():
        weight = min(map(len, groups))
        if not weight:
            continue
        weights.append(weight)
        times_b = times[key[0]]
        for k, group in enumerate(groups):
            count += len(group)
            earlier = []
            for a, b, _ in group:
                end = bisect_right(times_b, clock[a])
                if end < 11:
                    missing += 1
                    continue
                history = times_b[end-11:end]
                earlier.append(any(y-x >= 3*NS for x, y in pairwise(history)))
            after[k] += weight * mean(row[2] for row in group)
            before[k] += weight * mean(earlier)
        if example is None:
            missed = next((r for r in groups[0] if r[2]), None)
            false_alarm = next((r for r in groups[1] if not r[2]), None)
            if missed and false_alarm:
                example = missed, false_alarm
    print("common rows, cells, missing histories", count, len(weights), missing,
          "miss and false alarm (A, B, break)", example)
    results = []
    for label, totals in [("next", after), ("earlier", before)]:
        rates = [value * 1000 / sum(weights) for value in totals]
        print(label, "rates", [round(x, 5) for x in rates], "gains",
              [round(x-rates[0], 5) for x in rates[1:]])
        results.append(rates)
    return results


def main(source, table):
    tracks = inputs(source)
    with open(table, newline="") as file:
        reader = csv.reader(file)
        next(reader)
        saved = {int(r[3]): (r[0], r[1], *map(int, r[2:])) for r in reader}
        if len(saved) != reader.line_num - 1:
            raise ValueError("Repeated target in CSV")
    cross_dates, own_dates, common_dates = [], [], []
    for second in CLOCKS:
        day = second[:-1]
        first, = [name for name in tracks if name.startswith(day) and name != second]
        rows = list(stream(first, second, tracks)) + list(stream(second, first, tracks))
        cross, other_gain = recount(rows, False)
        own, own_gain = recount(rows, True)
        cross_dates.append(other_gain)
        own_dates.append(own_gain)
        for key, a, b, late_a, late_b, pause in rows:
            expected = (day, key[0], a, b, late_a, late_b, pause, b in cross, b in own)
            if saved.pop(b) != expected:
                raise ValueError(f"Disagreement at B row {b}")
        print(day, len(rows), len(cross), len(own), round(other_gain, 6), round(own_gain, 6))
        common_dates.append(common(rows, tracks, (first, second)))
    for label, dates in zip(("next", "earlier"), zip(*common_dates)):
        print(label, "equal dates", [round(mean(group), 6) for group in zip(*dates)])
    if saved:
        raise ValueError("Extra rows in CSV")
    print("All cases agree. Other and own gains", mean(cross_dates), mean(own_dates))


if __name__ == "__main__":
    main(*sys.argv[1:])
