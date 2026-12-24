"""Rebuild #1258's broad S01 pairs for the W03 pause comparison. Python 3.11+."""
import csv
import hashlib
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

SOURCE = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
MAP_FILE = Path(__file__).with_name("w03-part5-date-split-output.txt")
MAP_HASH = "91a5461db80a703348562e8def62a6c2b4e5e36833c183c8f5da9fdf9504fae8"
CUTOFF = "2015-04-01"


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    tag: str
    date: str
    role: str
    start: float
    end: float
    gaps: tuple[float, ...]

    def split(self):
        if len(self.gaps) != 4:
            return False
        a, b, c, d = self.gaps
        return (.2 <= a <= .32 and .2 <= b <= .32 and .1 <= c <= .2
                and .1 <= d <= .2 and a + b >= 1.4 * (c + d))


def read_calls(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Check the S01 revision and preserve the original line endings")
    mapping = MAP_FILE.read_text(encoding="utf-8").rstrip("\n") + "\n"
    if hashlib.sha256(mapping.encode()).hexdigest() != MAP_HASH:
        raise ValueError("Unexpected #1258 date map")
    dates = dict(re.findall(r"^(sw\d+[a-z])\t([0-9-]+)\t", mapping, re.M))
    recordings = defaultdict(list)
    with path.open(newline="", encoding="utf-8") as data:
        for i, r in enumerate(csv.DictReader(data), 2):
            rec, start = r["REC"], float(r["TsTo"])
            tag = re.match(r"sw\d+[a-z]", rec)[0]
            gaps = tuple(float(r[f"ICI{k}"] or 0) for k in range(1, int(float(r["nClicks"]))))
            recordings[rec].append(Call(i, rec, tag, dates[tag], r["Whale"], start,
                                        start + float(r["Duration"]), gaps))
    return recordings


def select(recordings):
    pairs = []
    for calls in recordings.values():
        ordered = sorted(calls, key=lambda x: x.start)
        for a, b in zip(ordered, ordered[1:]):
            if a.role == b.role or b.start - a.start > 1.5 or not a.gaps or not b.gaps:
                continue
            if all(any(p.role == x.role and p.end <= a.start and x.start - p.start <= 16
                       for p in ordered) for x in (a, b)):
                pairs.append((a, b))
    return sorted(pairs, key=lambda p: (p[0].tag, p[0].rec, p[0].start))


def same(x, y):
    return len(x.gaps) == len(y.gaps) and all(
        abs(i - j) < .003 for i, j in zip(x.gaps, y.gaps))


def deduplicate(pairs):
    kept = []
    for a, b in pairs:
        if not any(a.date == x.date and a.tag != x.tag and same(a, x) and same(b, y)
                   for x, y in kept):
            kept.append((a, b))
    return kept


def check_selection(pairs):
    # Independent guard against the four published #1258 cell counts.
    cells = []
    for late in (False, True):
        for close in (True, False):
            group = [(a, b) for a, b in pairs if (a.date >= CUTOFF) == late
                     and (b.start - a.start <= .25) == close]
            cells.append((sum(a.split() and b.split() for a, b in group), len(group)))
    print("Joint / pairs by period, near then far:", cells)
    if cells != [(24, 232), (17, 463), (5, 80), (4, 92)]:
        raise ValueError("Selection differs from #1258")


def summarize(pairs):
    # Cell values are [joint outcomes, opportunities].
    started, pending = [0, 0], [0, 0]
    errors = [0] * 4
    for a, b in pairs:
        wait, early = a.gaps[0] > .25, b.start - a.start <= .25
        joint = a.split() and b.split()
        for i, pred in enumerate((False, wait, early, wait and early)):
            errors[i] += pred != joint
        if wait:
            cell = started if early else pending
            cell[0] += joint
            cell[1] += 1
    diff = None
    if started[1] and pending[1]:
        diff = 100 * (started[0] / started[1] - pending[0] / pending[1])
    return started, pending, errors, diff


def report(label, pairs):
    by_date = defaultdict(list)
    for a, b in pairs:
        by_date[a.date].append((a, b))
    print(label, "n, B started and pending while A waits, errors [no, A, B, both], diff (pp)")
    diffs = []
    for day, rows in sorted(by_date.items()):
        s, p, errors, diff = summarize(rows)
        print(day, len(rows), s, p, errors, "NA" if diff is None else f"{diff:+.2f}")
        if diff is not None:
            diffs.append(diff)
    s, p, errors, _ = summarize(pairs)
    print("All", len(pairs), s, p, errors, "false alarms removed", p[1] - p[0],
          "joint outcomes lost", p[0])
    misses = [(a.row, b.row) for a, b in pairs if a.gaps[0] > .25
              and b.start - a.start > .25 and a.split() and b.split()]
    print("First lost joint pair (header is row 1):", next(iter(misses), None))
    n = len(diffs)
    if n < 2:
        print(n, "comparable dates, insufficient")
        return
    mean = sum(diffs) / n
    loo = [(sum(diffs) - d) / (n - 1) for d in diffs]
    print(f"{n} comparable dates, mean {mean:+.2f} pp, omit one {min(loo):+.2f} to "
          f"{max(loo):+.2f} pp, positive throughout: {mean > 0 and min(loo) > 0}")


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Pass the path to the pinned S01 sperm-whale-dialogues.csv")
    recordings = read_calls(Path(sys.argv[1]))
    pairs = select(recordings)
    kept = deduplicate(pairs)
    print(sum(map(len, recordings.values())), "calls in", len(recordings), "recordings")
    print(len(pairs), "eligible,", len(pairs) - len(kept), "copies removed,", len(kept), "kept")
    if len(pairs) != 907 or len(kept) != 867:
        raise ValueError("Unexpected opportunity count")
    check_selection(kept)
    dev = [(a, b) for a, b in kept if a.date < CUTOFF]
    late = [(a, b) for a, b in kept if a.date >= CUTOFF]
    print(len({a.rec for a, _ in kept}), "recordings represented,",
          len({c.row for pair in kept for c in pair}), "distinct call rows")
    report("Already scored", late)
    report("Development", dev)
    report("Development without 2 March", [(a, b) for a, b in dev if a.date != "2015-03-02"])

    # Post hoc: equal timestamps do not establish which voice led.
    # Remove tied rows only after deduplication. Never re-pair their neighbours.
    print("Equal-start pairs across both periods:",
          sum(a.start == b.start for a, b in kept))
    for a, b in late:
        if a.gaps[0] > .25 and a.split() and b.split():
            print("Later joint while A waits:", a.row, b.row, a.date,
                  "first gaps (ms)", round(1000 * a.gaps[0], 4), round(1000 * b.gaps[0], 4),
                  "lag (ms)", round(1000 * (b.start - a.start), 4))
    report("Later, strict order (post hoc)", [(a, b) for a, b in late if a.start < b.start])


if __name__ == "__main__":
    main()
