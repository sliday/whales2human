"""T01. Compare consecutive minutes of a dive at similar rates of descent."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from itertools import pairwise, product
from pathlib import Path
from runpy import run_path
from statistics import mean

HERE = Path(__file__).resolve().parent
base = run_path(str(HERE / "departure.py"))
# Second clock minus first, in seconds, from the 2 ms other_tag.py check.
OFFSETS = {("sw119a", "sw119b"): -1870.1604, ("sw078a", "sw078c"): -2466.8383,
           ("sw090a", "sw090b"): -1449.7543}


def classify(rates, elapsed, horizon):
    if elapsed <= horizon:
        return "short"
    if min(rates) < .9:
        return "rate"
    if abs(rates[0] - rates[1]) > .30:
        return "difference"
    return "matched"


def marks(calls, start):
    minutes = [defaultdict(list) for _ in range(3)]
    for c in calls:
        lag = c.start - start
        if 0 <= lag < 180:
            minutes[int(lag // 60)]["start"].append(c.row)
        if c.span is not None and 0 <= lag + c.span < 180:
            minute = minutes[int((lag + c.span) // 60)]
            minute["fast" if c.span < .5 else "slow"].append(c.row)
            minute["fifth"].append(c.row)
    return list(map(dict, minutes))


def report(name, pairs, details=False):
    days = defaultdict(list)
    for (date, tag, sample), (a, b) in sorted(pairs.items()):
        days[date].append((a, b))
        if details:
            print(name, date, tag, sample, a, b)
    print(f"{name}: {len(pairs)} dives, {len(days)} dates")
    if not days:
        return
    for kind in ("fast", "slow", "fifth", "start"):
        totals, effects = Counter(), []
        for day, rows in days.items():
            first = sum(kind in a for a, _ in rows)
            second = sum(kind in b for _, b in rows)
            both = sum(kind in a and kind in b for a, b in rows)
            totals.update(first=first, second=second, both=both)
            effects.append(Fraction(first - second, len(rows)))
            if kind == "fast":
                print(f"  {day} n={len(rows)} first={first} second={second} both={both}")
        observed = sum(effects)
        tail = sum(sum(s*x for s, x in zip(signs, effects)) >= observed
                   for signs in product((-1, 1), repeat=len(days)))
        omit = [(observed - x) / (len(days)-1) for x in effects] if len(days) > 1 else []
        print(f"  {kind} {totals['first']} vs {totals['second']} both={totals['both']} "
              f"gain={float(mean(effects)):+.6f} flips={tail}/{2**len(days)}",
              f"omit={float(min(omit)):+.6f} to {float(max(omit)):+.6f}" if omit else "")


def duplicates(pairs, limit):
    kept = pairs.copy()
    for (a, b), delta in OFFSETS.items():
        left = [key for key in pairs if key[1] == a]
        right = [key for key in pairs if key[1] == b]
        for x, y in product(left, right):
            lag = (y[2] - x[2]) / 10 - delta
            if abs(lag) <= limit:
                print("Linked", limit, x, y, f"lag={lag:.4f}")
                del kept[y]
    return kept


def main(root, extra, details):
    calls, files = defaultdict(list), {}
    for path in base["inputs"](root, extra):
        if path.suffix == ".csv":
            base["read_calls"](path, calls)
        else:
            files["sw" + path.name[5:9]] = path
    with (HERE / "departure-events.csv").open(newline="") as stream:
        primary = {(r["date"], r["tag"], int(r["sample"])) for r in csv.DictReader(stream)}
    groups, counts, first = defaultdict(dict), defaultdict(Counter), {}
    records = []
    for tag, path in sorted(files.items()):
        day = datetime.strptime(path.name[2:4] + tag[2:5], "%y%j").date().isoformat()
        group = tag if tag in ("sw114a", "sw103a", "sw133a") else (
            "primary" if day < "2015-04-01" else "spent")
        if group == "primary":
            first.setdefault(day, tag)
        depth, fs = base["pressure"](path, tag)
        minute = int(60 * fs)
        visits = base["visits"](depth, fs, 10)
        returns = {b: c for (_, b), (c, _) in pairwise(visits)}
        tables = {src: [c for c in calls[tag] if c.source == src] for src in ("S01", "S22")}
        for i, decision in base["departures"](depth, fs):
            if decision != "deep":
                continue
            key = (day, tag, int(i))
            if group == "primary":
                primary.remove(key)
            elapsed = (returns.get(i, len(depth)) - i) / fs
            points = depth[i:i + 3*minute + 1:minute]
            rates = [float(b-a)/60 for a, b in pairwise(points)]
            status = classify(rates[:2], elapsed, 120)
            later = classify(rates[1:], elapsed, 180)
            counts[group][status] += 1
            if details:
                print("Rates", group, *key, *(f"{v:.5f}" for v in rates), status, later)
            for src, table in tables.items():
                if not table:
                    continue
                a, b, c = marks(table, i / fs)
                if src == ("S22" if tag == "sw103a" else "S01"):
                    flags = [int(k in side) for k in ("fast", "slow", "start") for side in (a, b)]
                    row = (group.removeprefix("sw"), *key, status, src,
                           *(flags if status != "short" else [""]*6))
                    records.append(tuple(map(str, row)))
                label = f"{group}-{src}"
                if status == "matched":
                    groups[label][key] = a, b
                    if "fifth" in a and "fifth" in b:
                        groups[label+"-both"][key] = a, b
                    if group == "primary":
                        for shift in (-2, 2):
                            groups[f"{src}-shift{shift:+}"][key] = marks(table, i/fs-shift)[:2]
                        if src == "S01" and first[day] == tag:
                            groups["first-tag"][key] = a, b
                if group == "primary" and src == "S01":
                    if status != "short":
                        groups["all"][key] = a, b
                    if status in ("matched", "difference"):
                        groups["rapid"][key] = a, b
                    if later == "matched":
                        groups["minutes-2-3"][key] = b, c
    if primary:
        raise ValueError(f"Missing #94 exits: {sorted(primary)}")
    with (HERE / "phase-events.csv").open(newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        expected = [tuple(row) for row in rows if extra or row[0] == "primary"]
    if sorted(expected) != sorted(records):
        raise ValueError("Check phase exclusions and flags against the independent calculation")
    print(f"Verified {len(records)} exit records.")
    for group, reasons in counts.items():
        print("Selection", group, dict(reasons))
    for label in ("primary-S01", "primary-S22", "spent-S01", "spent-S22"):
        if extra or label.startswith("primary"):
            groups.setdefault(label + "-both", {})
    for limit in (60, 120):
        groups[f"one-view-{limit}"] = duplicates(groups["primary-S01"], limit)
    for name in sorted(groups):
        report(name, groups[name], details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--extra", action="store_true")
    args = parser.parse_args()
    main(args.root, args.extra, args.details)
