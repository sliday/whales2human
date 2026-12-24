"""Audit the elapsed-lag coverage of T-339's previous finished minute."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import io
import json
from math import isfinite
from pathlib import Path
import zipfile

import pandas as pd
import rdata


BUZZ_HASH = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
MINUTE_HASH = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
MINUTE = 60_000
SENSITIVITIES = (0, 5_000, 15_000)
DATES = {
    "2017-07-01": ("sw17_182a", "sw17_182b"),
    "2017-07-05": ("sw17_186a", "sw17_186b"),
    "2005-07-18": ("sw05_199a", "sw05_199b", "sw05_199c"),
}


@dataclass(frozen=True)
class Row:
    time: int
    count: int | None
    depth: float
    baseline: bool
    starts: tuple[int, ...]

    @property
    def clean(self):
        return self.count == len(self.starts)


def milliseconds(value):
    return round(1000 * float(value))


def load(buzz, minute):
    for path, expected in ((buzz, BUZZ_HASH), (minute, MINUTE_HASH)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected input digest for {path.name}")
    tags = {tag for group in DATES.values() for tag in group}
    starts_by_tag = defaultdict(list)
    with zipfile.ZipFile(buzz) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as raw:
        for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", newline="")):
            if row["ind"] in tags:
                starts_by_tag[row["ind"]].append(milliseconds(row["sfromtot"]))
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda values, attrs: values}
    mtab = rdata.read_rda(minute, constructor_dict=classes)["mtab"]
    rows_by_tag = {}
    for tag in sorted(tags):
        table = mtab.loc[mtab.Tag_ID.eq(tag)].sort_values("Start_UTC")
        origins = {milliseconds(r.Start_UTC) - milliseconds(r.sfromtot)
                   for r in table.itertuples()}
        if len(origins) != 1:
            raise ValueError(f"Missing or inconsistent recording origin: {tag}")
        origin = origins.pop()
        starts = sorted(origin + t for t in starts_by_tag[tag])
        rows, previous = {}, None
        for item in table.itertuples():
            time = milliseconds(item.Start_UTC)
            if previous is not None and time - previous < MINUTE:
                raise ValueError(f"Overlapping or duplicate minute rows: {tag}")
            previous = time
            count = None
            if not pd.isna(item.nBUZZ):
                value = float(item.nBUZZ)
                if not value.is_integer() or value < 0:
                    raise ValueError(f"Invalid nBUZZ count: {tag}")
                count = int(value)
            depth = float("nan") if pd.isna(item.depth_first) else float(item.depth_first)
            baseline = not pd.isna(item.Session) and item.Session == "Baseline"
            lo, hi = bisect_left(starts, time), bisect_left(starts, time + MINUTE)
            rows[time] = Row(time, count, depth, baseline, tuple(starts[lo:hi]))
        rows_by_tag[tag] = rows
    return rows_by_tag


def matching(rows, times, lo, hi):
    left, right = bisect_left(times, lo), bisect_right(times, hi)
    return rows[times[left]] if right - left == 1 else None


def covered_starts(rows, times, lo, hi):
    index = bisect_right(times, lo) - 1
    if index < 0:
        return None
    cursor = lo
    starts = []
    while cursor < hi and index < len(times):
        row = rows[times[index]]
        end = row.time + MINUTE
        if row.time > cursor or end <= cursor or not row.baseline or not row.clean:
            return None
        starts.extend(t for t in row.starts if lo <= t < hi)
        cursor = end
        index += 1
    return starts if cursor >= hi else None


def shift_support(donor, target, radius):
    intervals = sorted((max(-radius, b - a - MINUTE), min(radius, b - a - 1))
                       for a in donor for b in target
                       if b - a - MINUTE <= radius and b - a - 1 >= -radius)
    merged = []
    for first, last in intervals:
        if merged and first <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], last))
        else:
            merged.append((first, last))
    return merged


def length(intervals):
    return sum(last - first + 1 for first, last in intervals)


def direction(donor, recipient, details):
    counts = Counter()
    bands = {radius: Counter() for radius in SENSITIVITIES}
    a_times, b_times = tuple(donor), tuple(recipient)
    for u, target in recipient.items():
        previous = matching(recipient, b_times, u - MINUTE - 500, u - MINUTE + 500)
        earlier = matching(recipient, b_times, u - 2 * MINUTE - 500, u - 2 * MINUTE + 500)
        cue = matching(donor, a_times, u - 2 * MINUTE + 1, u - MINUTE)
        if any(row is None or row.count is None or not row.baseline
               for row in (target, previous, earlier, cue)):
            continue
        if not isfinite(target.depth) or not isfinite(previous.depth):
            continue
        counts["eligible"] += 1
        counts["donor_positive"] += cue.count > 0
        counts["target_positive"] += target.count > 0
        co = cue.count > 0 and target.count > 0
        counts["parent_copositive"] += co
        counts["unclean_a"] += not cue.clean
        counts["unclean_b"] += not target.clean
        if not cue.clean or not target.clean:
            counts["unclean_either"] += 1
            counts["unclean_copositive"] += co
            continue
        counts["clean_rows"] += 1
        if co:
            counts["copositive"] += 1
            lags = [b - a for a in cue.starts for b in target.starts]
            counts["multi_a"] += len(cue.starts) > 1
            counts["multi_b"] += len(target.starts) > 1
            counts["zero_pair"] += 0 in lags
            counts["mixed_lag_pairs"] += any(0 < lag <= MINUTE for lag in lags) and any(
                not 0 < lag <= MINUTE for lag in lags)
            for radius, band in bands.items():
                support = length(shift_support(cue.starts, target.starts, radius))
                band["co_all"] += support == 2 * radius + 1
                band["co_none"] += support == 0
                band["co_some"] += 0 < support < 2 * radius + 1
                if details is not None and support < 2 * radius + 1:
                    details.append({"type": "copositive_incompatibility", "a_minute": cue.time,
                                    "b_minute": u, "radius_ms": radius,
                                    "qualifying_shifts": support})
        for b in target.starts:
            all_a = covered_starts(donor, a_times, b - 75_000, b + 15_000)
            if all_a is None:
                counts["incomplete_onsets"] += 1
                continue
            counts["covered_onsets"] += 1
            for radius, band in bands.items():
                full = length(shift_support(all_a, (b,), radius))
                # Under the coverage gate, any qualifying cue start is in all_a.
                cue_length = length(shift_support(cue.starts, (b,), radius))
                assert cue_length <= full
                missed = full - cue_length
                band["full_any"] += full > 0
                band["full_all"] += full == 2 * radius + 1
                band["miss_any"] += missed > 0
                band["miss_all"] += missed == 2 * radius + 1
                if details is not None and missed:
                    details.append({"type": "missed_lag", "a_minute": cue.time,
                                    "b_minute": u, "b_onset": b, "radius_ms": radius,
                                    "miss_shifts": missed, "qualifying_shifts": full})
                if radius == 0 and missed:
                    counts["miss_positive_cue" if cue.count else "miss_negative_cue"] += 1
    return {"counts": dict(counts), "shifts": {str(k): dict(v) for k, v in bands.items()}}


def audit(buzz, minute, details=None):
    by_tag = load(buzz, minute)
    report = {}
    for date, group in DATES.items():
        report[date] = {}
        for a in group:
            for b in group:
                if a == b:
                    continue
                label = f"{a}>{b}"
                local = None if details is None else details.setdefault(date, {}).setdefault(label, [])
                report[date][label] = direction(by_tag[a], by_tag[b], local)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buzz", type=Path)
    parser.add_argument("minute", type=Path)
    parser.add_argument("--details", type=Path, help="optional private path for event-level audit")
    args = parser.parse_args()
    details = {} if args.details is not None else None
    print(json.dumps(audit(args.buzz, args.minute, details), sort_keys=True, indent=2))
    if args.details is not None:
        args.details.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8", newline="\n")
