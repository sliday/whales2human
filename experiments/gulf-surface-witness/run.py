"""Audit GPS witnesses of pressure-defined pauses in the March Gulf quartet."""
from argparse import ArgumentParser
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from hashlib import file_digest
from io import TextIOWrapper
from itertools import combinations, groupby, product
import json
from math import isfinite
from pathlib import Path
from random import Random
from statistics import fmean
from zipfile import ZipFile

ANCHOR = datetime(2007, 3, 27)
TAGS = ("4400837", "4405841", "4405843", "4405963")
DEVICE = {tag: f"2007MX-MK10-{tag[-5:]}" for tag in TAGS}
START = (21 * 3600 + 50 * 60) * 1000
STOP = 3 * 86400 * 1000
BLOCK = 6 * 3600 * 1000
FLAGGED = ("4405841", "4405963")
PINS = {
    "accessory.csv.zip": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c",
    "gps.csv": "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599",
}


def stamp(value):
    delta = datetime.fromisoformat(value) - ANCHOR
    return (delta.days * 86400 + delta.seconds) * 1000 + delta.microseconds // 1000


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("nan")


def load(folder):
    for name, expected in PINS.items():
        with (folder / name).open("rb") as src:
            if file_digest(src, "sha256").hexdigest() != expected:
                raise ValueError(f"Wrong release of {name}")

    pressure = defaultdict(dict)
    gps = defaultdict(set)
    duplicates = defaultdict(set)
    counts = Counter()
    with ZipFile(folder / "accessory.csv.zip") as archive:
        member, = [name for name in archive.namelist() if name.endswith("-accessory.csv")
                   and not name.startswith("__MACOSX/")]
        with archive.open(member) as src:
            for row in csv.DictReader(TextIOWrapper(src, encoding="utf-8-sig")):
                tag = row["individual-local-identifier"]
                if tag not in TAGS:
                    continue
                if row["tag-local-identifier"] != DEVICE[tag]:
                    counts["pressure identity disagreement"] += 1
                    continue
                time = stamp(row["timestamp"])
                if START <= time < STOP:
                    if time in pressure[tag]:
                        duplicates[tag].add(time)
                    pressure[tag][time] = -number(row["bar:barometric-depth"])
    for tag in TAGS:
        counts["pressure duplicate timestamps"] += len(duplicates[tag])
        counts["pressure nonfinite unique values"] += sum(
            not isfinite(depth) for time, depth in pressure[tag].items()
            if time not in duplicates[tag]
        )
        pressure[tag] = sorted(
            (time, depth) for time, depth in pressure[tag].items()
            if time not in duplicates[tag] and isfinite(depth)
        )

    with (folder / "gps.csv").open(encoding="utf-8-sig", newline="") as src:
        for row in csv.DictReader(src):
            tag = row["individual-local-identifier"]
            if tag not in TAGS:
                continue
            if row["tag-local-identifier"] != DEVICE[tag]:
                counts["GPS identity disagreement"] += 1
                continue
            time = stamp(row["timestamp"])
            if not START <= time < STOP:
                continue
            counts["GPS in window"] += 1
            if row["visible"].lower() != "true":
                counts["GPS invisible"] += 1
            elif row["manually-marked-outlier"].lower() == "true":
                counts["GPS manually rejected"] += 1
            elif not number(row["gps:satellite-count"]) >= 5:
                counts["GPS fewer than five satellites or invalid count"] += 1
            elif not all(isfinite(number(row[key])) for key in ("location-lat", "location-long")):
                counts["GPS missing or nonfinite position"] += 1
            elif time in gps[tag]:
                counts["GPS duplicate timestamps"] += 1
            else:
                gps[tag].add(time)
    return pressure, {tag: sorted(gps[tag]) for tag in TAGS}, counts


def pauses(samples, limit):
    """Find complete shallow runs bracketed by complete deep dives."""
    runs = []
    for _, span in groupby(enumerate(samples), key=lambda row: row[1][0] - 1000 * row[0]):
        span = (sample for _, sample in span)
        segment = []
        for shallow, members in groupby(span, key=lambda sample: sample[1] < limit):
            start, peak = next(members)
            end = start
            for end, depth in members:
                peak = max(peak, depth)
            segment.append((start, end + 1000, peak, shallow))
        for left, middle, right in zip(segment, segment[1:], segment[2:]):
            start, end, _, shallow = middle
            if (shallow and left[2] >= 200 and right[2] >= 200
                    and left != segment[0] and right != segment[-1]
                    and 30_000 <= end - start <= 1_200_000):
                runs.append((start, end))
    return runs


def intersect(a, b, delta):
    return min(a[1], b[1] + delta) - max(a[0], b[0] + delta)


def fraction_band(duration):
    return bisect_left((180_000, 360_000, 720_000), duration + 1)


def prepare(pressure, gps, threshold):
    spans = {}
    fixes = {}
    reference = defaultdict(list)
    strata = {}
    for tag in TAGS:
        spans[tag] = pauses(pressure[tag], threshold)
        for start, end in spans[tag]:
            ids = (tag, start)
            points = gps[tag][bisect_left(gps[tag], start):bisect_left(gps[tag], end)]
            fixes[ids] = points
            duration = end - start
            key = tag, start // BLOCK, fraction_band(duration)
            strata[ids] = key
            reference[key].append((duration, [point - start for point in points]))
    return spans, fixes, strata, reference


def witnesses(points, lower, upper):
    i = bisect_left(points, lower) if lower < upper else len(points)
    return i < len(points) and points[i] < upper


def chance_probability(patterns, pause, window):
    start, end = pause
    lo, hi = window
    mapped = [tuple(start + elapsed * (end - start) // duration for elapsed in pattern)
              for duration, pattern in patterns]
    probability = sum(witnesses(points, lo, hi) for points in mapped) / len(mapped)
    return probability, len(set(mapped)) > 1


def opportunity_rows(spans, fixes, strata, reference, tolerance):
    for pair in combinations(TAGS, 2):
        for a, b in product(*(spans[tag] for tag in pair)):
            if min(intersect(a, b, d) for d in (-tolerance, tolerance)) < 30_000:
                continue
            window_a = max(a[0], b[0] + tolerance), min(a[1], b[1] - tolerance)
            window_b = max(b[0], a[0] + tolerance), min(b[1], a[1] - tolerance)
            ids_a, ids_b = (pair[0], a[0]), (pair[1], b[0])
            fa, fb = fixes[ids_a], fixes[ids_b]
            observed = witnesses(fa, *window_a) and witnesses(fb, *window_b)
            patterns_a, patterns_b = reference[strata[ids_a]], reference[strata[ids_b]]
            probability_a, movable_a = chance_probability(patterns_a, a, window_a)
            probability_b, movable_b = chance_probability(patterns_b, b, window_b)
            lag = b[0] - a[0]
            order = "pressure ambiguous"
            if abs(lag) > tolerance + 1000:
                if not fa or not fb:
                    order = "missing"
                elif abs(fb[0] - fa[0]) <= tolerance:
                    order = "GPS ambiguous"
                elif (lag > 0) == (fb[0] > fa[0]):
                    order = "correct"
                else:
                    order = "reversed A-first" if lag > 0 else "reversed B-first"
            block = (max(a[0], b[0]) + min(a[1], b[1])) // (2 * BLOCK)
            yield {
                "pair": pair, "block": block, "a": a, "b": b, "fix_counts": [len(fa), len(fb)],
                "witness": observed, "control": probability_a * probability_b, "order": order,
                "movable": movable_a and movable_b,
            }


def grouped(rows):
    buckets = defaultdict(list)
    for row in rows:
        buckets[row["block"], row["pair"]].append(row)
    blocks = defaultdict(list)
    for (block, _), bucket in buckets.items():
        blocks[block].append((
            fmean(not row["witness"] for row in bucket),
            fmean(row["witness"] - row["control"] for row in bucket),
        ))
    return {
        block: tuple(fmean(column) for column in zip(*values))
        for block, values in sorted(blocks.items())
    }


def interval(blocks):
    if not blocks:
        return None
    values = list(blocks.values())
    size = len(values)
    rng = Random(1669)
    draws = [[], []]
    for _ in range(10_000):
        for out, column in zip(draws, zip(*rng.choices(values, k=size))):
            out.append(fmean(column))
    result = []
    for draw in draws:
        draw.sort()
        bounds = []
        for q in (0.025, 0.975):
            i = (len(draw) - 1) * q
            low = int(i)
            bounds.append(draw[low] + (i - low) * (draw[low + 1] - draw[low]))
        result.append(bounds)
    return result


def summarize(rows):
    blocks = grouped(rows)
    order = Counter(row["order"] for row in rows)
    return {
        "n": len(rows), "blocks": len(blocks), "dyads": len({row["pair"] for row in rows}),
        "witnesses": sum(row["witness"] for row in rows), "order": dict(order),
        "pressure_ordered": len(rows) - order["pressure ambiguous"],
        "gps_ordered": order["correct"] + order["reversed A-first"] + order["reversed B-first"],
        "movable": sum(row["movable"] for row in rows),
        "means": [fmean(column) for column in zip(*blocks.values())],
        "ci95": interval(blocks),
    }


def diagnose(results):
    if any(branch["n"] < 30 or branch["blocks"] < 4 or branch["dyads"] < 3
           for branch in results):
        return {"loss": "insufficient coverage", "control": "insufficient coverage"}
    if all(branch["ci95"][0][0] > .25 for branch in results):
        loss = "material"
    elif all(branch["ci95"][0][1] < .25 for branch in results):
        loss = "below target"
    else:
        loss = "inconclusive"
    contrast = "not resolved"
    for sign in (1, -1):
        if all(branch["movable"] * 2 >= branch["n"] and sign * branch["means"][1] >= .10
               and min(sign * x for x in branch["ci95"][1]) > 0 for branch in results):
            contrast = "excess witnesses" if sign > 0 else "fewer witnesses"
    return {"loss": loss, "control": contrast}


def run(folder, details=None):
    pressure, gps, input_counts = load(folder)
    audit = {"input_counts": dict(input_counts), "analyses": {}}
    for threshold, tolerance_s in ((10, 120), (10, 0), (10, 240), (8, 120), (12, 120)):
        spans, fixes, strata, reference = prepare(pressure, gps, threshold)
        rows = list(opportunity_rows(spans, fixes, strata, reference, tolerance_s * 1000))
        stable = [row for row in rows if row["pair"] != FLAGGED]
        audit["analyses"][f"{threshold}m {tolerance_s}s"] = {
            "pauses": {tag: len(spans[tag]) for tag in TAGS},
            "fixes_outside_pauses": sum(map(len, gps.values())) - sum(map(len, fixes.values())),
            "all": summarize(rows),
            "without_flagged": summarize(stable),
        }
        if (threshold, tolerance_s) != (10, 120):
            continue
        primary = audit["analyses"]["10m 120s"]
        audit["decision"] = diagnose((primary["all"], primary["without_flagged"]))
        for key, get in (("dyad", lambda row: row["pair"]), ("block", lambda row: row["block"])):
            primary[f"by_{key}"] = {
                str(value): summarize([row for row in rows if get(row) == value])
                for value in sorted({get(row) for row in rows})
            }
        primary["omit_dyad"] = {
            "-".join(pair): summarize([row for row in rows if row["pair"] != pair])
            for pair in combinations(TAGS, 2)
        }
        primary["omit_tag"] = {
            tag: summarize([row for row in rows if tag not in row["pair"]]) for tag in TAGS
        }
        if details is not None:
            details.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    return audit


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--details", type=Path, help="private case records, never commit")
    options = parser.parse_args()
    print(json.dumps(run(options.input_dir, options.details), indent=2))
