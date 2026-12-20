"""T01. Compare marked calls during equal depth exposure on the same dive."""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import pairwise, product
from math import floor
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
base = run_path(str(HERE / "departure.py"))
MINUTE = 600


def match(depth, down, up, width):
    """Retain the middle of each depth bin, with equal time on both sides."""
    def strata(start):
        bins = defaultdict(list)
        for i in range(start, start + MINUTE):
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


def mirror(trip):
    back = trip[::-1]
    crossings = np.flatnonzero(back[:601] >= 30)
    if not len(crossings):
        return False
    hold = back[crossings[0]:crossings[0] + 100]
    return len(hold) == 100 and min(hold) > 20 and max(back[:3001]) >= 100


def index(calls, source):
    marks = defaultdict(lambda: defaultdict(list))
    for call in calls:
        if call.source != source:
            continue
        marks[floor(10 * call.start)]["start"].append(call.row)
        if call.span is not None:
            key = "fast" if call.span < .5 else "slow"
            marks[floor(10 * (call.start + call.span))][key].append(call.row)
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
    print(f"\n{label}: {len(pairs)} dives, {len(days)} dates, {sum(p[1] for p in pairs)/10:.1f} s per side")
    if not pairs:
        return
    for kind in ("fast", "slow", "start"):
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


def main(root, details):
    calls, files = defaultdict(list), {}
    for path in base["inputs"](root, False):
        if path.suffix == ".csv":
            base["read_calls"](path, calls)
        else:
            files["sw" + path.name[5:9]] = path
    exits = defaultdict(list)
    with (HERE / "departure-events.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            exits[row["tag"]].append((row["date"], int(row["sample"])))
    if exits.keys() != files.keys():
        raise ValueError("Check the 12 primary tag files")
    groups, exclusions = defaultdict(list), Counter()
    seen = set()
    for tag in sorted(files):
        depth, fs = base["pressure"](files[tag], tag)
        if fs != 10:
            raise ValueError("Expected 10 Hz pressure")
        runs = base["visits"](depth, fs, 10)
        returns = {end: start for (_, end), (start, _) in pairwise(runs)}
        tables = {src: index(calls[tag], src) for src in ("S01", "S22")}
        first = exits[tag][0][0] not in seen
        seen.add(exits[tag][0][0])
        for day, start in exits[tag]:
            end = returns.get(start)
            reason = None
            if end is None:
                reason = "no return"
            elif end + MINUTE > len(depth):
                reason = "incomplete"
            elif end - start < 2 * MINUTE:
                reason = "overlap"
            if reason:
                exclusions[reason] += 1
                if details:
                    print("exclude", tag, start, reason)
                continue
            down, up = match(depth, start, end - MINUTE, 5)
            if len(down) < 200:
                exclusions["short match"] += 1
                if details:
                    print("exclude", tag, start, end, "short match", len(down))
                continue

            windows = {
                "matched": (down, up),
                "retagged": (down, up),
                "untrimmed": (set(range(start, start + MINUTE)), set(range(end - MINUTE, end))),
                "outside": (set(range(start - MINUTE, start)), set(range(end, end + MINUTE))),
            }
            small = match(depth, start, end - MINUTE, 2)
            if len(small[0]) >= 200:
                windows["2m"] = small
            if first:
                windows["first"] = down, up
            if mirror(depth[start:end]):
                windows["symmetric"] = down, up
            for name, (a, b) in windows.items():
                marks = tables["S22" if name == "retagged" else "S01"]
                left, right = select(marks, a), select(marks, b)
                groups[name].append((day, len(a), left, right))
                if details:
                    print(name, tag, start, end, len(a), left, right)
    print("Exclusions:", dict(exclusions))
    for name in ("matched", "retagged", "untrimmed", "outside", "2m", "first", "symmetric"):
        report(name, groups[name])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
