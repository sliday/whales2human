"""T01. Compare marked calls during equal depth exposure on the same dive."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from itertools import pairwise, product
from math import floor
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
base = run_path(str(HERE / "departure.py"))


def match(depth, down, up, width, minute):
    """Retain the middle of each depth bin, with equal time on both sides."""
    def strata(start):
        bins = defaultdict(list)
        for i in range(start, start + minute):
            if depth[i] > 10:
                bins[floor((depth[i] - 10) / width)].append(i)
        return bins

    left, right = strata(down), strata(up)
    a, b = set(), set()
    for key in left.keys() & right.keys():
        size = min(len(left[key]), len(right[key]))
        for target, samples in ((a, left[key]), (b, right[key])):
            start = (len(samples) - size) // 2
            target.update(samples[start:start + size])
    return a, b


def mirror(trip, fs):
    back = trip[::-1]
    crossings = np.flatnonzero(back[:int(60 * fs) + 1] >= 30)
    if not len(crossings):
        return False
    n = int(10 * fs)
    hold = back[crossings[0]:crossings[0] + n]
    return len(hold) == n and min(hold) > 20 and max(back[:int(300 * fs) + 1]) >= 100


def index(calls, source, fs):
    marks = defaultdict(lambda: defaultdict(list))
    for call in calls:
        if call.source != source:
            continue
        marks[floor(fs * call.start)]["start"].append(call.row)
        if call.span is not None:
            key = "fast" if call.span < .5 else "slow"
            sample = floor(fs * (call.start + call.span))
            marks[sample][key].append(call.row)
            if call.other and key == "fast":
                marks[sample]["other"].append(call.row)
    return marks


def select(marks, samples):
    hits = defaultdict(list)
    for i in sorted(marks.keys() & samples):
        for kind, rows in marks[i].items():
            hits[kind].extend(rows)
    return dict(hits)


def report(label, pairs):
    days = defaultdict(list)
    for day, size, a, b in pairs:
        days[day].append((a, b))
    print(f"\n{label}: {len(pairs)} dives, dates={len(days)}, {sum(p[1] for p in pairs):.2f} s per side")
    if not pairs:
        return
    both_sides = [(a, b) for _, _, a, b in pairs if ("fast" in a or "slow" in a)
                  and ("fast" in b or "slow" in b)]
    print(f"Fifths on both sides: {len(both_sides)}, fast "
          f"{sum('fast' in a for a, _ in both_sides)} vs {sum('fast' in b for _, b in both_sides)}")
    for kind in ("fast", "slow", "start", "other"):
        effects = []
        total = Counter()
        for day, group in sorted(days.items()):
            counts = Counter((kind in a, kind in b) for a, b in group)
            total.update(counts)
            left, right = counts[True, False], counts[False, True]
            effects.append((left - right) / len(group))
            if kind == "fast":
                print(f"{day} n={len(group)} down_only={left} up_only={right} both={counts[True, True]}")
        gain = mean(effects)
        flips = [mean(s * d for s, d in zip(signs, effects))
                 for signs in product((-1, 1), repeat=len(days))]
        tail = sum(x >= gain - 1e-12 for x in flips)
        both = total[True, True]
        print(f"{kind}: {total[True, False]+both} vs {total[False, True]+both}, "
              f"both={both}, equal-date difference={gain:+.5f}, flips={tail}/{len(flips)}")
        if len(days) > 1:
            omit = [(sum(effects) - x) / (len(days) - 1) for x in effects]
            print(f"  omit one: {min(omit):+.5f} to {max(omit):+.5f}")


def verify(records, extra):
    with (HERE / "visibility-events.csv").open(newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        expected = [tuple(row) for row in rows if extra or row[0] == "primary"]
    if sorted(expected) != sorted(records):
        diff = set(expected).symmetric_difference(records)
        raise ValueError(f"Check the number of dives, samples and flags: {sorted(diff)[:4]}")
    print(f"Verified {len(expected)} dive pairs against the independent count.")


def main(root, details, extra):
    calls, files = defaultdict(list), {}
    for path in base["inputs"](root, extra):
        if path.suffix == ".csv":
            base["read_calls"](path, calls)
        else:
            files["sw" + path.name[5:9]] = path
    exits = defaultdict(list)
    with (HERE / "departure-events.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            exits[row["tag"]].append((row["date"], int(row["sample"])))
    if len(exits) != 12 or not exits.keys() <= files.keys():
        raise ValueError("Check the 12 primary tag files")
    groups, exclusions = defaultdict(list), defaultdict(Counter)
    records = []
    seen = set()
    for tag in sorted(files):
        depth, fs = base["pressure"](files[tag], tag)
        minute = int(60 * fs)
        primary = tag in exits
        group = tag if tag in ("sw114a", "sw103a", "sw133a") else "spent"
        if primary:
            group = "primary"
        day = datetime.strptime(files[tag].name[2:4] + tag[2:5], "%y%j").date().isoformat()
        targets = [(day, i) for i, decision in base["departures"](depth, fs) if decision == "deep"]
        if primary and targets != exits[tag]:
            raise ValueError(f"{tag}: departures differ from #94")
        if details:
            print("targets", tag, len(targets))
        runs = base["visits"](depth, fs, 10)
        returns = {end: start for (_, end), (start, _) in pairwise(runs)}
        tables = {src: index(calls[tag], src, fs) for src in ("S01", "S22")}
        first = primary and day not in seen
        if primary:
            seen.add(day)
        for day, start in targets:
            end = returns.get(start)
            reason = None
            if end is None:
                reason = "no return"
            elif end + minute > len(depth):
                reason = "incomplete"
            elif end - start < 2 * minute:
                reason = "overlap"
            if reason:
                exclusions[group][reason] += 1
                if details:
                    print("exclude", tag, start, reason)
                continue
            down, up = match(depth, start, end - minute, 5, minute)
            if len(down) < 20 * fs:
                exclusions[group]["short match"] += 1
                if details:
                    print("exclude", tag, start, end, "short match", len(down))
                continue

            if primary:
                windows = {
                    "matched": (down, up),
                    "retagged": (down, up),
                    "untrimmed": (set(range(start, start + minute)), set(range(end - minute, end))),
                    "outside": (set(range(start - minute, start)), set(range(end, end + minute))),
                }
                small = match(depth, start, end - minute, 2, minute)
                if len(small[0]) >= 20 * fs:
                    windows["2m"] = small
                if first:
                    windows["first"] = down, up
                if mirror(depth[start:end], fs):
                    windows["symmetric"] = down, up
            else:
                windows = {f"{group}-{src}": (down, up) for src in tables if tables[src]}
            for name, (a, b) in windows.items():
                source = "S22" if name == "retagged" or name.endswith("-S22") else "S01"
                marks = tables[source]
                left, right = select(marks, a), select(marks, b)
                groups[name].append((day, len(a) / fs, left, right))
                if name == "matched" or (not primary and source == ("S22" if tag == "sw103a" else "S01")):
                    flags = [int(k in side) for k in ("fast", "slow", "start") for side in (left, right)]
                    row = (group.removeprefix("sw"), day, tag, start, end, len(a), f"{fs:g}", source, *flags)
                    records.append(tuple(map(str, row)))
                if details:
                    print(name, tag, start, end, len(a), left, right)
    verify(records, extra)
    for label, counts in exclusions.items():
        print("Exclusions:", label, dict(counts))
    for name, pairs in groups.items():
        report(name, pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--extra", action="store_true", help="show the later and supplementary tags separately")
    args = parser.parse_args()
    main(args.root, args.details, args.extra)
