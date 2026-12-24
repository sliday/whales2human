"""T-243 follow-up: replay detected gap timing inside published buzzes."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import BytesIO, TextIOWrapper
import json
import math
import os
from pathlib import Path
import re
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.io import loadmat


PINS = (
    "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
)
MAT_NAME = re.compile(r"C_table_(sw\d{2}_\d{3}[a-z])\.mat")


def checked_archives(paths):
    for path, digest in zip(paths, PINS, strict=True):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input digest differs for {path.name}")


def number(value):
    return float(value) if value not in ("", "NA") else math.nan


def marks(path):
    by_tag = defaultdict(list)
    with ZipFile(path) as source, source.open("IsojunnoMiller_2018_btab.csv") as raw:
        for row in csv.DictReader(TextIOWrapper(raw, encoding="utf-8")):
            start, duration = map(number, (row["sfromtot"], row["duration"]))
            by_tag[row["ind"]].append((start, duration, row[""]))
    return by_tag


def window_stats(clicks, clipped):
    gaps = np.diff(clicks)
    five = sliding_window_view(gaps, 5)
    neighbors = five[:, [0, 1, 3, 4]]
    lo, hi = np.min(neighbors, axis=1), np.max(neighbors, axis=1)
    steady = (lo >= .008) & (hi <= .080) & (hi <= 1.20 * lo)
    ratio = five[steady, 2] / np.median(neighbors[steady], axis=1)
    compatible = int(np.count_nonzero((ratio >= 1.85) & (ratio <= 2.15)))
    side = int(np.count_nonzero(((ratio >= 1.55) & (ratio <= 1.70)) |
                                ((ratio >= 2.30) & (ratio <= 2.45))))
    span = float(clicks[-1] - clicks[0])

    six = sliding_window_view(gaps, 6)
    lo, hi = np.min(six, axis=1), np.max(six, axis=1)
    clean = ~sliding_window_view(clipped, 7).any(axis=1)
    seeds = np.flatnonzero(clean & (lo >= .008) & (hi <= .080) & (hi <= 1.12 * lo))
    plants = None
    if seeds.size:
        seed = six[seeds[0]]
        thinned = np.r_[seed[:2], seed[2] + seed[3], seed[4:]]
        smooth = seed.sum() * np.array([1, 1.2, 1.6, 1.2, 1]) / 6
        plants = (is_compatible(thinned), not is_compatible(smooth))

    return {
        "before": math.log(span / gaps.size),
        "after": math.log(span / (gaps.size + compatible)),
        "centers": ratio.size,
        "hits": compatible,
        "side": side,
        "plant": plants,
        "clipped": bool(clipped.any()),
    }


def is_compatible(gaps):
    flanks = gaps[[0, 1, 3, 4]]
    return bool(np.min(flanks) >= .008 and np.max(flanks) <= .080
                and np.max(flanks) <= 1.20 * np.min(flanks)
                and 1.85 <= gaps[2] / np.median(flanks) <= 2.15)


def collect(paths):
    checked_archives(paths)
    by_tag = marks(paths[0])
    rows, exclusions, seen_tags = [], Counter(), set()
    for archive in paths[1:]:
        with ZipFile(archive) as source:
            for name in source.namelist():
                tag = MAT_NAME.fullmatch(name)[1]
                if tag in seen_tags:
                    raise ValueError("A tag has more than one archive member")
                seen_tags.add(tag)
                data = loadmat(BytesIO(source.read(name)),
                               variable_names=["sfromtot", "clipped"])
                times = data["sfromtot"].ravel()
                flags = data.get("clipped", np.array([])).ravel()
                tag_rows = by_tag[tag]
                exclusions["marks"] += len(tag_rows)
                if (not np.isfinite(times).all() or not (np.diff(times) > 0).all()
                        or len(flags) != len(times) or not np.isin(flags, [0, 1]).all()):
                    exclusions["tag_invalid"] += 1
                    exclusions["mark_tag_invalid"] += len(tag_rows)
                    continue
                flags = flags.astype(bool)
                positive = sorted((s, s+d, d, key) for s, d, key in tag_rows
                                  if math.isfinite(s) and math.isfinite(d) and d > 0)
                exclusions["invalid_span"] += len(tag_rows) - len(positive)
                past_end = -math.inf
                for i, (start, end, duration, key) in enumerate(positive):
                    overlap = past_end > start or (i + 1 < len(positive)
                                                    and positive[i + 1][0] < end)
                    past_end = max(past_end, end)
                    if duration < 3:
                        exclusions["short_span"] += 1
                        continue
                    if overlap:
                        exclusions["competing_mark"] += 1
                        continue
                    middle = (start + end) / 2
                    index = np.searchsorted(times, [middle-.5, middle+.5, end-1.1, end-.1])
                    a, b, c, d = index
                    if min(b-a, d-c) < 11:
                        exclusions["few_clicks"] += 1
                        continue
                    mid, late = window_stats(times[a:b], flags[a:b]), window_stats(times[c:d], flags[c:d])
                    rows.append({
                        "id": key, "tag": tag, "day": tag[2:-1],
                        "raw": late["before"] - mid["before"],
                        "repair": late["after"] - mid["after"],
                        "harmonic": ((late["hits"] - late["side"]) / late["centers"]
                                     - (mid["hits"] - mid["side"]) / mid["centers"]
                                     if min(mid["centers"], late["centers"]) >= 3 else None),
                        "mid_plant": mid["plant"], "late_plant": late["plant"],
                        "clipped": mid["clipped"] or late["clipped"],
                        "shared": middle + .5 > end - 1.1,
                        "mid_centers": mid["centers"], "late_centers": late["centers"],
                        "mid_hits": mid["hits"], "late_hits": late["hits"],
                        "mid_side": mid["side"], "late_side": late["side"],
                    })
    if len(seen_tags) != 28:
        raise ValueError("Expected 28 tag views")
    return rows, dict(exclusions)


def weighted(rows, fields):
    tags = defaultdict(list)
    for row in rows:
        tags[row["tag"]].append(fields(row))
    return np.mean([np.mean(values, axis=0) for values in tags.values()], axis=0)


def grouped(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["day"]].append(row)
    return {day: part for day, part in sorted(groups.items()) if len(part) >= 10}


def report(rows, full=False):
    days = grouped(rows)
    primary = [r for day in days.values() for r in day]
    if not days:
        return {"events": len(rows), "included": 0, "days": 0, "years": 0}
    triples = []
    by_day = {}
    for day, part in days.items():
        raw, repair = weighted(part, lambda row: [row["raw"], row["repair"]])
        harmonic = [row for row in part if row["harmonic"] is not None]
        excess = float(weighted(harmonic, lambda row: row["harmonic"])) if harmonic else None
        triples.append([day[:2], raw, repair])
        by_day[day] = {"n": len(part), "raw": float(raw), "repair": float(repair),
                       "harmonic": excess, "harmonic_n": len(harmonic)}
    years = sorted({year for year, *_ in triples})
    raw, repair = np.mean([[r, p] for _, r, p in triples], axis=0)
    side_values = [values["harmonic"] for values in by_day.values()
                   if values["harmonic"] is not None]
    harmonic = float(np.mean(side_values)) if side_values else None
    result = {"events": len(rows), "included": len(primary), "days": len(days),
              "years": len(years), "raw": float(raw), "repair": float(repair),
              "harmonic": harmonic,
              "harmonic_n": sum(values["harmonic_n"] for values in by_day.values())}
    if not full:
        return result
    scores_by_year = [np.array([[r, p] for key, r, p in triples if key == year])
                      for year in years]
    counts = np.array([len(values) for values in scores_by_year])
    sums = np.array([values.sum(axis=0) for values in scores_by_year])
    sample = np.random.default_rng(243080).integers(0, len(years), (10000, len(years)))
    bootstrap = sums[sample].sum(axis=1) / counts[sample].sum(axis=1, keepdims=True)
    result["raw_ci"] = np.quantile(bootstrap[:, 0], [.025, .975]).tolist()
    result["repair_ci"] = np.quantile(bootstrap[:, 1], [.025, .975]).tolist()
    result["remaining_half_ci"] = np.quantile(bootstrap[:, 1] - .5*bootstrap[:, 0],
                                               [.025, .975]).tolist()
    influence = ((sums.sum(axis=0) - sums) / (counts.sum() - counts[:, None])
                 if len(years) > 1 else np.empty((0, 2)))
    result["influence"] = dict(zip(years, influence.tolist()))
    result["by_day"] = by_day
    controls = {}
    for column in ("mid_plant", "late_plant"):
        parts = [[row for row in part if row[column] is not None] for part in days.values()]
        parts = [part for part in parts if part]
        averages = [weighted(part, lambda row: row[column]) for part in parts]
        rates = np.mean(averages, axis=0).tolist() if averages else [None, None]
        controls[column] = {"pairs": sum(map(len, parts)), "days": len(parts), "rates": rates}
    result["controls"] = controls
    valid = len(days) >= 8 and len(years) >= 4 and all(
        s["pairs"] >= 100 and s["days"] >= 8 and min(s["rates"]) >= .8
        for s in controls.values())
    slowing = raw >= math.log1p(.05) and result["raw_ci"][0] > 0 and np.all(influence[:, 0] > 0)
    result["decision"] = "abstain"
    if valid and slowing:
        if result["remaining_half_ci"][0] > 0 and np.all(influence[:, 1] > .5*influence[:, 0]):
            result["decision"] = "isolated compatible gaps explain less than half"
        elif repair <= .5*raw and harmonic is not None and harmonic > 0:
            result["decision"] = "compatible with isolated omission"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheets", nargs=3, type=Path)
    parser.add_argument("--rows", type=Path, help="Optional local JSONL export of paired scores")
    args = parser.parse_args()
    rows, exclusions = collect(args.sheets)
    result = report(rows, full=True)
    result["exclusions"] = exclusions
    result["clipped_free"] = report([row for row in rows if not row["clipped"]])
    result["disjoint"] = report([row for row in rows if not row["shared"]])
    if args.rows is not None:
        with args.rows.open("w", encoding="utf-8", newline="\n") as output:
            for row in rows:
                output.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
