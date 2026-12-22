"""Audit three-second gaps on two views of one deployment. See plan.md."""
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from typing import NamedTuple

SOURCE = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
GROUPS = ("late", "on-time")


class Track(NamedTuple):
    time: list
    depth: list
    offset: int


class Trigger(NamedTuple):
    time: float
    history: tuple
    group: str
    hour: int
    cell: tuple | None
    gap: bool | None


class Case(NamedTuple):
    trigger: Trigger
    matches: int
    other: bool | None


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SOURCE:
            raise ValueError("Check S429C clall.txt")
        f.seek(0)
        next(f)
        data = {b'"sw19_248a"': {}, b'"sw19_248b"': {}}
        for line in f:
            _, time, tag, depth = line.split()
            if tag in data:
                data[tag].setdefault(float(time), float(depth))
    tracks = []
    for marks, offset in zip(data.values(), (0, 6586)):
        times = sorted(marks)
        tracks.append(Track(times, [marks[t] for t in times], offset))
    return tracks


def gap(times, i):
    return times[i + 1] - times[i] >= 3 if i + 1 < len(times) else None


def triggers(a, b):
    lo = max(t.time[0] + t.offset for t in (a, b))
    hi = min(t.time[-1] + t.offset for t in (a, b))
    counts = Counter()
    result = []
    run = 0
    intervals = [y - x for x, y in zip(a.time, a.time[1:])]
    for i, raw in enumerate(a.time):
        if i:
            run = run + 1 if .2 <= intervals[i - 1] <= 2.5 else 0
        t = raw + a.offset
        if t < lo or t > hi:
            counts["outside"] += 1
        elif t + 6 > hi:
            counts["edge"] += 1
        elif run < 21 or a.time[i - 21] + a.offset < lo:
            counts["history"] += 1
        else:
            pace = median(intervals[i - 6:i - 1])
            ratio = intervals[i - 1] / pace
            if 1.05 <= ratio < 1.4:
                group = "late"
            elif .98 <= ratio < 1.02:
                group = "on-time"
            else:
                counts["abstain"] += 1
                continue
            counts[group] += 1
            hour = math.floor(t / 3600)
            cell = None
            if math.isfinite(a.depth[i]):
                cell = (hour, math.floor(a.depth[i] / 200), math.floor(pace / .2),
                        0 if run <= 40 else 1 if run <= 80 else 2)
            result.append(Trigger(t, tuple(intervals[i - 4:i]), group, hour, cell, gap(a.time, i)))
    return result, counts


def clock_target(t):
    return t - 6586.8326 - .0398 * (t / 3600 - 1.96)


def pair(events, b, tol=.002, shift=0, clock=False):
    """Match without access to the next interval at the candidate."""
    times = b.time
    rows = []
    for e in events:
        if clock:
            target = clock_target(e.time)
            radius = tol
        else:
            target, radius = e.time - b.offset, 3
        target -= shift
        left = bisect_left(times, target - radius)
        right = bisect_right(times, target + radius)
        if clock:
            n, j = right - left, left
        else:
            hits = [j for j in range(max(left, 4), right)
                    if all(abs(times[k] - times[k - 1] - d) <= tol
                           for k, d in enumerate(e.history, j - 3))]
            n = len(hits)
            j = hits[0] if n else None
        rows.append(Case(e, n, gap(times, j) if n == 1 else None))
    return rows


def status(row):
    x, y = row.trigger.gap, row.other
    if x is None or y is None:
        return "unknown"
    if x:
        return "both" if y else "trigger"
    return "other" if y else "neither"


def rates(rows):
    definite = sum(status(r) == "both" for r in rows)
    possible = sum(r.trigger.gap is not False and r.other is not False for r in rows)
    return definite / len(rows), possible / len(rows)


def groups(rows):
    return [[r for r in rows if r.trigger.group == g] for g in GROUPS]


def bounds(rows):
    late, normal = groups(rows)
    if not late or not normal:
        return None
    a, b = rates(late)
    c, d = rates(normal)
    return a - d, b - c


def adjusted(rows):
    cells = defaultdict(list)
    for r in rows:
        if r.trigger.cell is not None:
            cells[r.trigger.cell].append(r)
    totals = [0, 0]
    low = high = 0
    for cell in cells.values():
        limits = bounds(cell)
        if limits is None:
            continue
        n, m = map(len, groups(cell))
        totals[0] += n
        totals[1] += m
        low += n * limits[0]
        high += n * limits[1]
    return totals, (low / totals[0], high / totals[0]) if totals[0] else None


def limits(pair):
    return "NA" if pair is None else f"[{100 * pair[0]:+.4f}, {100 * pair[1]:+.4f}] pp"


def summarize(rows, shifts, primary):
    print("group n missing multiple no-follow both trigger other neither unknown trigger-gaps joint-%")
    for g, sample in zip(GROUPS, groups(rows)):
        counts = Counter(map(status, sample))
        print(g, len(sample), sum(r.matches == 0 for r in sample), sum(r.matches > 1 for r in sample),
              sum(r.trigger.gap is None or (r.matches == 1 and r.other is None) for r in sample),
              *(counts[k] for k in ("both", "trigger", "other", "neither", "unknown")),
              sum(r.trigger.gap is True for r in sample),
              tuple(round(100 * x, 4) for x in rates(sample)) if sample else "NA")
        for i, r in enumerate(sample, 1):
            if status(r) in ("trigger", "other"):
                print("first disagreement", g, i, status(r))
                break
    late, normal = groups(rows)
    ratio = rates(late)[0] / rates(normal)[0] if late and normal and rates(normal)[0] else None
    diff = bounds(rows)
    support, control = adjusted(rows)
    print("ratio", ratio, "difference", limits(diff), "like states", support, limits(control))
    unique = sum(r.matches == 1 for r in rows)
    print("unique", unique, "shifted (-600, +600)", shifts)
    spread = deletions(rows, primary)
    hours = len({r.trigger.hour for r in rows})
    print(hours, "hours, deletion envelope", limits(spread))
    if primary:
        supported = (diff and diff[0] > 0 and control and control[0] > 0 and spread and spread[0] > 0
                     and sum(status(r) == "both" for r in rows) >= 20
                     and hours >= 4 and max(shifts) < .01 * unique)
        print("decision", "supported" if supported else "failed" if diff and diff[1] <= 0 else "open")


def deletions(rows, primary=False):
    hours = sorted({r.trigger.hour for r in rows})
    drops = []
    for h in hours:
        here = [r for r in rows if r.trigger.hour == h]
        drop = bounds([r for r in rows if r.trigger.hour != h])
        drops.append(drop)
        if primary:
            print("hour", h, "late, on-time both/n",
                  *(f"{sum(status(r) == 'both' for r in s)}/{len(s)}" for s in groups(here)),
                  "omit", limits(drop))
    spread = (min(d[0] for d in drops), max(d[1] for d in drops)) if drops and all(drops) else None
    return spread


def position(rows, a, lag):
    keep = []
    for r in rows:
        t = r.trigger
        end = bisect_left(a.time, t.time) - lag
        intervals = [a.time[i] - a.time[i - 1] for i in range(end - 5, end + 1)]
        ratio = intervals[-1] / median(intervals[:-1])
        if (t.group == "late" and .98 <= ratio < 1.02) or (
                t.group == "on-time" and 1.05 <= ratio < 1.40):
            keep.append(r)
    return keep


def followup(a, b, prefix, clock):
    print("Exploratory: shorter deployment")
    contrast([r for r in prefix if r.trigger.time + 6 <= 36900])
    for name, rows in (("prefix", prefix), ("clock10", clock)):
        for lag in (1, 10):
            print(name, "opposite order at lag", lag)
            contrast(position(rows, a, lag))
    marks = []
    short = boundary = 0
    for r in clock:
        if status(r) != "trigger":
            continue
        j = bisect_left(b.time, clock_target(r.trigger.time) - .010)
        marks.append(bisect_left(b.time, b.time[j] + 3) - j - 1)
        gap_b = b.time[j + 1] - b.time[j]
        short += gap_b < .2
        boundary += abs(gap_b - 3) <= .010
    print("A-only: B counts", sorted(marks), "rapid", short, "near boundary", boundary)


def contrast(rows):
    for g, sample in zip(GROUPS, groups(rows)):
        print(g, len(sample), "both", sum(status(r) == "both" for r in sample),
              "possible", sum(r.trigger.gap is not False and r.other is not False for r in sample))
    print("difference", limits(bounds(rows)), "deletion envelope", limits(deletions(rows)))


def main(path):
    a, b = read(path)
    print("unique marks", len(a.time), len(b.time))
    forward, counts = triggers(a, b)
    reverse, rev_counts = triggers(b, a)
    print("A", counts, "B", rev_counts)
    paired = {}
    for name, events, other, tol, clock in (
        ("A", forward, b, .002, False), ("B", reverse, a, .002, False),
        ("wide", forward, b, .010, False), ("clock10", forward, b, .010, True),
        ("clock5", forward, b, .005, True),
    ):
        print(name)
        rows = pair(events, other, tol, clock=clock)
        shifts = [sum(r.matches == 1 for r in pair(events, other, tol, s, clock))
                  for s in (-600, 600)]
        summarize(rows, shifts, name == "A")
        if name in ("A", "clock10"):
            paired[name] = rows
    followup(a, b, paired["A"], paired["clock10"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
