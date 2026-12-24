"""T-1785. Compare an early warning on the other tag with one on B."""
import csv
import hashlib
import math
import random
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

SECOND = 10**9
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Second-tag offsets in centiseconds, as in T-1581.
PAIRS = {
    "sw14_119": ("ab", 187017), "sw15_061": ("bc", 383384),
    "sw15_090": ("ab", 144972), "sw18_140": ("ab", 209346),
    "sw19_241": ("ab", 423011), "sw21_215": ("ab", 1357005),
}


class History(NamedTuple):
    depth: float
    deeper: bool
    age_bin: int
    pace_bin: int
    late: bool | None


class Case(NamedTuple):
    cell: tuple
    a_row: int
    b_row: int
    a_late: bool
    b_late: bool
    pause: bool


class Comparison(NamedTuple):
    rates: list[float]
    weight: float
    matched: set[int]
    shifts: list[list[float]]


def read(path):
    selected = {f'"{day}{letter}"'.encode(): day + letter
                for day, (letters, _) in PAIRS.items() for letter in letters}
    records = defaultdict(list)
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != SHA:
            raise ValueError("Wrong S429C version")
        source.seek(0)
        next(source)
        for line in source:
            row, sec, tag, depth = line.split()
            if tag in selected:
                time = round(Decimal(sec.decode()) * SECOND)
                z = math.nan if depth == b"NA" else float(depth)
                records[selected[tag]].append((time, z, int(row.strip(b'"'))))
    for tag in sorted(records):
        marks = records[tag]
        marks.sort()
        if len(set(t for t, _, _ in marks)) != len(marks):
            raise ValueError(f"Duplicate time on {tag}")
        print(tag, len(marks), marks[0][0]/SECOND, marks[-1][0]/SECOND)
    return records


def histories(marks):
    gaps = []
    yield None
    for i in range(1, len(marks)):
        gap = marks[i][0] - marks[i-1][0]
        if SECOND // 5 <= gap <= 5 * SECOND // 2:
            gaps.append(gap)
        else:
            gaps.clear()
        if len(gaps) < 10:
            yield None
            continue
        depths = [z for _, z, _ in marks[i-10:i+1]]
        depth = depths[-1] if all(map(math.isfinite, depths)) else math.nan
        pace = median(gaps[-6:-1])
        late = None
        if 95 * pace <= 100 * gap <= 140 * pace:
            late = 100 * gap >= 105 * pace
        yield History(depth, depth > depths[0], bisect_right((30, 100), len(gaps)),
                      pace // (SECOND // 10), late)


def copy_risk(a, b, veto):
    lags = sorted(x - y for x in a for y in b if abs(x - y) <= 3 * SECOND)
    return any(end - start <= SECOND // 250
               for start, end in zip(lags, lags[veto-1:]))


def decision(a_times, b_times, a, b, veto):
    if b is None:
        return "B history"
    if a is None or b_times[-1] - a_times[-1] > 35 * SECOND // 10:
        return "A history or age"
    if not (a.depth >= 100 and b.depth >= 100 and abs(a.depth - b.depth) >= 10):
        return "depth"
    if copy_risk(a_times, b_times, veto):
        return "possible copy"
    if a.late is None or b.late is None:
        return "ratio"
    return b_times[-1] // (120 * SECOND), a.deeper, b.deeper, b.age_bin, b.pace_bin


def select(day, records, histories_by_tag, shift, veto, audit):
    letters, centiseconds = PAIRS[day]
    first, second = [day + letter for letter in letters]
    times = {first: [t for t, _, _ in records[first]],
             second: [t + (centiseconds + 100 * shift) * (SECOND // 100)
                      for t, _, _ in records[second]]}
    counts = Counter()
    cases = []
    for sender, receiver in [(first, second), (second, first)]:
        a, b = times[sender], times[receiver]
        for j, t in enumerate(b):
            i = bisect_right(a, t - 2 * SECOND) - 1
            ah = histories_by_tag[sender][i] if i >= 0 else None
            bh = histories_by_tag[receiver][j]
            key = decision(a[max(0, i-10):i+1], b[max(0, j-10):j+1], ah, bh, veto)
            if isinstance(key, str):
                counts[key] += 1
                continue
            if j + 1 == len(b):
                counts[f"missing A late={ah.late} B late={bh.late}"] += 1
                continue
            cases.append(Case((day, receiver, *key), records[sender][i][2],
                              records[receiver][j][2], ah.late, bh.late,
                              b[j+1] - t >= 3 * SECOND))
    if audit:
        print(day, "candidates", len(times[first]) + len(times[second]),
              dict(counts), "scored", len(cases))
    return cases


def contrast(cases, mode, rotations=False, *, quiet=False):
    groups = defaultdict(list)
    own = mode == "own"
    for case in cases:
        if mode == "on-time B" and case.b_late:
            continue
        fixed = case.a_late if own else case.b_late
        groups[case.cell + (fixed,)].append(case)

    matched = set()
    totals = Counter()
    weighted = [0.0, 0.0]
    weight = 0.0
    shifts = []
    for key in sorted(groups):
        rows = groups[key]
        late = [r.b_late if own else r.a_late for r in rows]
        size = len(rows)
        n = sum(late)
        m = size - n
        if not n or not m:
            continue
        matched.update(r.b_row for r in rows)
        breaks = [i for i, row in enumerate(rows) if row.pause]
        hits = sum(late[i] for i in breaks)
        totals.update({"late": n, "other": m, "hits": hits, "other_hits": len(breaks)-hits})
        weight += n * m / size
        weighted[0] += hits * m / size
        weighted[1] += (len(breaks) - hits) * n / size
        if rotations:
            # Weighted difference equals hits minus the random allocation mean.
            expected = n * len(breaks) / size
            shifts.append([sum(late[i-k] for i in breaks) - expected
                           for k in range(size)])

    rates = [1000 * value / weight for value in weighted]
    if not quiet:
        print(mode, "late", totals["hits"], "/", totals["late"],
              "on time", totals["other_hits"], "/", totals["other"],
              "unmatched", sum(map(len, groups.values())) - len(matched),
              "rates", *(round(r, 5) for r in rates), "delta", round(rates[0]-rates[1], 5))
    scaled = [[1000 * value / weight for value in cell] for cell in shifts]
    return Comparison(rates, weight, matched, scaled)


def summarize(rates, mode):
    gains = [late - other for late, other in rates]
    average = mean(gains)
    samples = sorted(mean(draw) for draw in product(gains, repeat=len(gains)))
    limits = [samples[math.ceil(p * len(samples))-1] for p in (0.025, 0.975)]
    print(mode, "mean", *(round(mean(col), 6) for col in zip(*rates)),
          "gain", round(average, 6), "interval", *(round(x, 6) for x in limits),
          "omit", [round((sum(gains)-g)/(len(gains)-1), 5) for g in gains])
    return average


def split_clock(day, cases, shift, by_delay):
    """Post hoc check in clock.md. Reuse the two shifted samples."""
    for position, letter in enumerate(PAIRS[day][0]):
        tag = day + letter
        delay = 2 - shift if position == 1 else 2 + shift
        rows = [r for r in cases if r.cell[1] == tag]
        result = contrast(rows, "cross", quiet=True)
        rates = result.rates
        print(tag, "B, cutoff", delay, "gain", round(rates[0]-rates[1], 6))
        by_delay[delay][day].append((rates, result.weight))


def pool_directions(directions):
    total = sum(weight for _, weight in directions)
    return [sum(rates[k] * weight for rates, weight in directions) / total
            for k in (0, 1)]


def main(source, output):
    if source.resolve() == output.resolve():
        raise ValueError("Choose a separate output file")
    records = read(source)
    history = {tag: list(histories(marks)) for tag, marks in records.items()}
    reference = {}
    by_delay = {delay: defaultdict(list) for delay in (0, 4)}
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("day receiver a_row b_row a_late b_late pause cross own".split())
        for shift, veto in [(0, 4), (-2, 4), (2, 4), (0, 3)]:
            primary = shift == 0 and veto == 4
            print("clock", shift, "veto", veto)
            scores = defaultdict(list)
            rotations = []
            for day in PAIRS:
                cases = select(day, records, history, shift, veto, primary)
                decisions = {r.b_row: (r.a_row, r.a_late) for r in cases}
                if primary:
                    reference[day] = decisions
                else:
                    old = reference[day]
                    print(day, "lost, new, changed A, changed flag",
                          len(old.keys()-decisions.keys()), len(decisions.keys()-old.keys()),
                          *(sum(old[k][i] != decisions[k][i] for k in old.keys() & decisions.keys())
                            for i in (0, 1)))
                cross = contrast(cases, "cross", primary)
                scores["cross"].append(cross.rates)
                rotations.extend(cross.shifts)
                if shift:
                    split_clock(day, cases, shift, by_delay)
                if primary:
                    own = contrast(cases, "own")
                    scores["own"].append(own.rates)
                    scores["on-time B"].append(contrast(cases, "on-time B").rates)
                    for r in cases:
                        writer.writerow([day, r.cell[1], r.a_row, r.b_row, int(r.a_late),
                                         int(r.b_late), int(r.pause), int(r.b_row in cross.matched),
                                         int(r.b_row in own.matched)])
            observed = summarize(scores["cross"], "cross")
            if primary:
                for mode in ("own", "on-time B"):
                    summarize(scores[mode], mode)
                rng = random.Random(1767)
                tail = 1
                for _ in range(999):
                    draw = sum(cell[rng.randrange(len(cell))] for cell in rotations) / len(PAIRS)
                    tail += round(draw, 8) >= round(observed, 8)
                print("rotation tail", tail / 1000)
    for delay, groups in by_delay.items():
        summarize([pool_directions(groups[day]) for day in PAIRS], f"cutoff {delay}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
