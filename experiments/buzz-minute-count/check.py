"""Independently recount the T-1417 comparison using exact stratum totals."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
from random import Random
import runpy
from statistics import mean
import subprocess
import sys


def cell(prior_depth, earlier_depth):
    if not all(depth is not None and math.isfinite(depth) for depth in (prior_depth, earlier_depth)):
        return None
    delta = prior_depth - earlier_depth
    direction = "down" if delta > 30 else "up" if delta < -30 else "level"
    return int(max(0, prior_depth) // 100), direction


def divide(numerator, denominator):
    return numerator / denominator if denominator else None


def summarize(rates):
    count, ref_count, binary, ref_binary = rates
    return (divide(count, ref_count), divide(binary, ref_binary),
            divide(count * ref_binary, ref_count * binary) if ref_binary else None)


def almost(observed, expected):
    if expected is None:
        assert observed is None
    else:
        assert observed is not None and math.isclose(observed, float(expected), abs_tol=1e-12, rel_tol=0)


def same_rates(observed, expected):
    for o, e in zip(observed, expected, strict=True):
        almost(o, e)


def column_means(rows):
    return tuple(mean(col) for col in zip(*rows, strict=True))


def source(archive):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert digest == "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
    parser = runpy.run_path(str(Path(__file__).resolve().parents[1] / "continuous_pos_control.py"))
    table = parser["_unpack_df"](parser["_read_rdata"](archive)["mtab"])
    columns = ["Tag_ID", "Start_UTC", "Session", "depth_first", "nBUZZ"]
    records = defaultdict(list)
    for tag, clock, session, depth, count in zip(*(table[col] for col in columns), strict=True):
        if tag.startswith(("sw16_", "sw17_")):
            assert clock is not None and math.isfinite(clock)
            records[tag].append((clock, session, depth, count))
    return {tag: sorted(rows, key=lambda row: row[0]) for tag, rows in records.items()}


def by_date(records):
    calendar = defaultdict(set)
    for tag, rows in records.items():
        for time, *_ in rows:
            calendar[datetime.fromtimestamp(time, timezone.utc).date()].add(tag)
    neighbors = defaultdict(set)
    for tags in calendar.values():
        for tag in tags:
            neighbors[tag].update(tags - {tag})
    remaining = set(records)
    while remaining:
        start = min(remaining)
        connected = set()
        agenda = [start]
        while agenda:
            tag = agenda.pop()
            if tag not in connected:
                connected.add(tag)
                agenda.extend(neighbors[tag] - connected)
        remaining.difference_update(connected)
        yield sorted(connected)


def recount(rows, target_labels):
    audit = dict.fromkeys(("target", "invalid_count", "clock_depth", "reference", "supported"), 0)
    baseline = True
    pools = {"reference": defaultdict(Counter), "target": defaultdict(Counter)}
    assert len({t for t, *_ in rows}) == len(rows)
    for i, (time, label, _, value) in enumerate(rows):
        baseline = baseline and label == "Baseline"
        target = label in target_labels
        if not target and not baseline:
            continue
        audit["target"] += target
        if value is None or not math.isfinite(value) or value < 0 or not float(value).is_integer():
            audit["invalid_count"] += target
            continue
        key = None
        if i >= 2 and rows[i-2][0] == time - 120 and rows[i-1][0] == time - 60:
            key = cell(rows[i-1][2], rows[i-2][2])
        if key is None:
            audit["clock_depth"] += target
            continue
        pools["target" if target else "reference"][key][int(value)] += 1

    starts = occupied = 0
    expected_starts = expected_occupied = Fraction(0)
    for key, target in pools["target"].items():
        ref = pools["reference"][key]
        nt, nr = sum(target.values()), sum(ref.values())
        if nr < 5:
            audit["reference"] += nt
            continue
        audit["supported"] += nt
        starts += sum(value * n for value, n in target.items())
        occupied += nt - target[0]
        expected_starts += Fraction(nt, nr) * sum(value * n for value, n in ref.items())
        expected_occupied += Fraction(nt, nr) * (nr - ref[0])
    if not audit["supported"]:
        return audit, starts, occupied, None
    rates = tuple(Fraction(total, audit["supported"])
                  for total in (starts, expected_starts, occupied, expected_occupied))
    return audit, starts, occupied, rates


def check_arm(records, groups, observed, labels):
    recounted = {tag: recount(rows, labels) for tag, rows in records.items()}
    assert {tag: result[0] for tag, result in recounted.items()} == observed["coverage"]
    rates = {}
    total = Counter()
    group_ids = set()
    for group in groups:
        group_id = group[0]
        tags = [recounted[tag] for tag in group if recounted[tag][0]["supported"]]
        if not tags:
            continue
        group_ids.add(group_id)
        audit = observed["components"][group_id]
        supported = sum(row[0]["supported"] for row in tags)
        assert (audit["tags"], audit["supported"], audit["included"]) == (group, supported, supported >= 30)
        starts, occupied = (sum(column) for column in zip(*(row[1:3] for row in tags), strict=True))
        assert (audit["starts"], audit["occupied"]) == (starts, occupied)
        component = column_means([row[3] for row in tags])
        same_rates(audit["rates"].values(), component)
        same_rates(audit["ratios"], summarize(component))
        if supported >= 30:
            rates[group_id] = component
            total.update(minutes=supported, starts=starts, occupied=occupied)
    assert group_ids == set(observed["components"])
    result = observed["summary"]
    if len(rates) < 5:
        assert result is None
        return total
    absolute = column_means(list(rates.values()))
    same_rates(result["rates"].values(), absolute)
    same_rates(result["ratios"], summarize(absolute))
    for key in rates:
        without = column_means([rate for other, rate in rates.items() if key != other])
        same_rates(result["omit"][key], summarize(without))

    rng = Random(59)
    draws = [[], [], []]
    values = [tuple(map(float, rate)) for rate in rates.values()]
    for _ in range(10000):
        sample = [values[int(rng.random() * len(values))] for _ in values]
        for series, ratio in zip(draws, summarize(column_means(sample)), strict=True):
            series.append(ratio)
    for observed_ci, draw in zip(result["intervals"], draws, strict=True):
        if None in draw:
            assert observed_ci is None
        else:
            draw.sort()
            same_rates(observed_ci, [draw[249], draw[9749]])
    total["components"] = len(rates)
    return total


def main():
    arg_parser = argparse.ArgumentParser(description=__doc__)
    arg_parser.add_argument("archive", type=Path)
    args = arg_parser.parse_args()
    records = source(args.archive)
    groups = list(by_date(records))
    scorer = Path(__file__).with_name("score.py")
    expected = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-X", "utf8", str(scorer), str(args.archive)], encoding="utf-8"))
    for arm, labels in (("active", {"CAS", "CAS2", "MPAS", "HPAS"}), ("NS", {"NS"})):
        tally = check_arm(records, groups, expected[arm], labels)
        print(f"{arm}: {dict(tally)}; coverage, rates, intervals and omissions agree")


if __name__ == "__main__":
    main()
