"""Apply the registered sonar exclusion to the published named-donor replay."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor-timing"))
from score import MINUTE, cases, forecasts, read

S23 = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
S148M = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
ORIGINS = {
    "sw05_199a": "11:05:47",
    "sw05_199b": "12:43:15",
    "sw05_199c": "14:57:12",
}


def exposure_intervals(path, minutes):
    observations = {}
    active = []
    origin = {
        tag: datetime.fromisoformat(f"2005-07-18T{time}")
        .replace(tzinfo=timezone.utc).timestamp()
        for tag, time in ORIGINS.items()
    }
    with path.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            tag = row["tagid"]
            if tag not in origin:
                continue
            elapsed = float(row["sfromtot"])
            key = (tag, round(elapsed))
            if key in observations:
                raise ValueError(f"Duplicate S23 key {key}")
            observations[key] = (elapsed, row["experiment"])
            if row["experiment"] == "SON 05":
                start = round(10 * (origin[tag] + elapsed))
                active.append(start)

    joined = set()
    labels = Counter()
    for row in minutes.itertuples():
        tag = str(row.Tag_ID)
        if tag not in origin:
            continue
        key = (tag, round(row.sfromtot))
        if key in joined or abs(row.Start_UTC - row.sfromtot - origin[tag]) > .2:
            raise ValueError(f"Invalid S148M clock or duplicate {key}")
        joined.add(key)
        observed = observations.get(key)
        if observed is not None and abs(observed[0] - row.sfromtot) > .201:
            raise ValueError(f"Elapsed mismatch {key}")
        labels[observed[1] if observed else "S148M only", row.Session] += 1

    merged = []
    for start in sorted(active):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], start + MINUTE))
        else:
            merged.append((start, start + MINUTE))
    print("Crosswalk", sorted(labels.items()), "S23 only", len(observations.keys() - joined))
    print("Active S23 rows", len(active), "merged intervals", len(merged))
    return merged


def used_times(origin_cases, tracks):
    clocks = {
        tag: {int(row): tick for row, tick in zip(track.row, track.t)}
        for tag, track in tracks.items()
    }
    starts, points = [], []
    for case in origin_cases:
        starts.append([case.t - k * MINUTE for k in range(4)])
        points.append([])
        donor_tags = sorted(tracks.keys() - {case.tag})
        for donor, pointers in zip(donor_tags, case.donor_rows):
            starts[-1].extend(clocks[donor][int(row)] for row in pointers)
            grid = tracks[donor].t
            latest = np.searchsorted(grid, case.t, side="right") - 1
            points[-1].extend((grid[latest], grid[latest - 3]))
    return np.asarray(starts), np.asarray(points)


def intersect(starts, points, events, shift=0):
    discard = np.zeros(len(starts), dtype=bool)
    for lo, hi in events:
        lo += shift
        hi += shift
        discard |= ((starts < hi) & (starts + MINUTE > lo)).any(axis=1)
        discard |= ((points >= lo) & (points < hi)).any(axis=1)
    return discard


def key(case):
    return case.tag, case.row


def losses(records):
    data = np.array([(c.y, p, q) for c, p, q, _ in records])
    return np.mean((data[:, 1:] - data[:, :1]) ** 2, axis=0)


def gain(error):
    return float(error[0] - error[1])


def informative_support(records):
    yes = [c for c, *_ in records if c.y and any(c.timing)]
    return len(yes), len({c.hour for c in yes})


def refit(origin, rows, mask, original):
    retained = [case for case, remove in zip(rows, mask) if not remove]
    fitted, omitted = forecasts(origin, retained)
    common = sorted(original.keys() & fitted.keys())
    return [original[k] for k in common], [fitted[k] for k in common], omitted


def save_details(writer, view, records):
    if writer is None:
        return
    for c, p, q, _ in records:
        writer.writerow([view, c.tag, c.row, c.t, c.hour, *c.donor_rows[0],
                         *c.donor_rows[1], c.y, p, q])


def describe(label, records):
    error = losses(records)
    print(label, len(records), sum(c.y for c, *_ in records),
          f"{error[0]:.9f} {error[1]:.9f} {gain(error):+.9f}")
    return error


def run(args, writer):
    for path, pin in ((args.s23, S23), (args.s148m, S148M)):
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(f"Input digest differs: {path.name}")
    minutes = rdata.read_rda(args.s148m)["mtab"]
    events = exposure_intervals(args.s23, minutes)
    tracks = read(args.s148m, False)
    origin, rows, drops = cases(tracks)
    original, omitted = forecasts(origin, rows)
    original_records = list(original.values())
    print("Original exclusions", sorted(drops.items()), "fold omissions", sorted(omitted.items()))
    full_error = describe("original all", original_records)
    if len(original) != 1989 or np.max(abs(full_error - [.079533893, .080293733])) > 5e-9:
        # Use the published nine-place losses in the parent result table.
        raise ValueError("Original forecasts did not reproduce")
    save_details(writer, "original", original_records)

    starts, points = used_times(rows, tracks)
    active = intersect(starts, points, events)
    count = Counter(c.tag for c, hit in zip(rows, active) if hit)
    hours = {c.hour for c, hit in zip(rows, active) if hit}
    print("Exposure-overlapping cases", int(active.sum()), sorted(count.items()), "hours", len(hours))
    old, new, removed_folds = refit(origin, rows, active, original)
    print("Refit fold omissions", sorted(removed_folds.items()))
    if not new:
        print("Verdict inconclusive: no common predictions")
        return
    old_error = describe("original on common", old)
    new_error = describe("refit on common", new)
    true_shift = gain(new_error) - gain(old_error)
    support = informative_support(new)
    print(f"Refit shift {true_shift:+.9f}; informative positive support {support}")
    save_details(writer, "refit", new)
    ranges = {}
    for attr in ("tag", "hour"):
        effects = []
        for value in sorted({getattr(c, attr) for c, *_ in new}):
            include = [getattr(c, attr) != value for c, *_ in new]
            remaining_old = [item for item, use in zip(old, include) if use]
            remaining_new = [item for item, use in zip(new, include) if use]
            sub_old = [item for item, use in zip(old, include) if not use]
            sub_new = [item for item, use in zip(new, include) if not use]
            describe(f"{attr} {value} original", sub_old)
            describe(f"{attr} {value} refit", sub_new)
            effects.append(gain(losses(remaining_new)) - gain(losses(remaining_old)))
        ranges[attr] = min(effects), max(effects)
        print(attr, "leave-one refit shifts", *(f"{x:+.9f}" for x in ranges[attr]))

    # Enumerate integer-minute translations that keep the full exposure mask inside the record.
    last_end = max(int(track.t[-1]) for track in tracks.values()) + MINUTE
    first_shift = -((events[0][0] - origin) // MINUTE)
    last_shift = (last_end - events[-1][1]) // MINUTE
    tags = np.asarray([c.tag for c in rows])
    windows = [(tags == tag, count[tag], max(5, (count[tag] + 4) // 5)) for tag in tracks]
    matches = []
    for shift in range(first_shift, last_shift + 1):
        if abs(shift) < 10:
            continue
        mask = intersect(starts, points, events, shift * MINUTE)
        if all(abs(int(mask[subset].sum()) - n) <= limit for subset, n, limit in windows):
            matches.append((shift, mask))
    selected = matches
    if len(matches) > 99:
        selected = [matches[i * (len(matches) - 1) // 98] for i in range(99)]
    shifts = []
    for shift, mask in selected:
        before, after, _ = refit(origin, rows, mask, original)
        positives, active_hours = informative_support(after)
        if positives >= 20 and active_hours >= 3:
            comparison = gain(losses(after)) - gain(losses(before))
            shifts.append(comparison)
            print(f"Control {shift:+d}, removed {int(mask.sum())}, scored {len(after)}, shift {comparison:+.9f}")
            save_details(writer, f"control {shift}", after)
    outlying = sum(abs(comparison) >= abs(true_shift) for comparison in shifts)
    print("Controls matched / selected / supported / at least as large",
          len(matches), len(selected), len(shifts), outlying)
    reverse = any(true_shift * edge < 0 for pair in ranges.values() for edge in pair)
    verdict = "inconclusive"
    if active.sum() >= 30 and len(hours) >= 3 and support[0] >= 20 and support[1] >= 3 and len(shifts) >= 20:
        if abs(true_shift) >= .002 and 20 * outlying < len(shifts) and not reverse:
            verdict = "exposure-specific sensitivity"
        elif gain(new_error) <= 0 and abs(true_shift) < .002:
            verdict = "robust to active-pass removal"
    print("Verdict", verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s23", type=Path)
    parser.add_argument("s148m", type=Path)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    if args.details is None:
        run(args, None)
    else:
        with args.details.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["view", "tag", "row", "tick", "hour", "a0", "a1", "a2",
                             "c0", "c1", "c2", "y", "anonymous", "named"])
            run(args, writer)


if __name__ == "__main__":
    main()
