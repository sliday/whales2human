"""Independently reconstruct the ADRIFT effort-edge opportunities and contrast."""

import argparse
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import warnings

import rdata

HOUR = 3_600_000
PINNED = (
    ("pmBin_adrift.rdata", "e677f5a57f8f0118bec95f1a7040551a43fa60bd7545165080174e85049fd656"),
    ("ADRIFT_pmLogs.rds", "52fc23b56a3e1d2f689bbc782bfddd91ea454b7aa16f984bc16aa6c3ef3fd2b3"),
    ("PmMasking.rds", "8fb0be0aaa8b0d4283359ccccca38eed82a43ee14987b2d373a28b62ad26fb4a"),
)


def read(folder):
    for name, expected in PINNED:
        if sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"mismatched input: {name}")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "Missing constructor for R class")
        raw = rdata.read_rda(folder / PINNED[0][0])
        intervals = rdata.read_rds(folder / PINNED[1][0]).to_dict(orient="records")
        masks = rdata.read_rds(folder / PINNED[2][0]).to_dict(orient="records")
    return raw, intervals, masks


def table(frame):
    effort = defaultdict(dict)
    for r in frame.to_dict(orient="records"):
        key, remainder = divmod(round(1000 * r["UTC"]), HOUR)
        drift = r["DriftName"]
        if remainder or key in effort[drift] or not 0 <= r["pctEff"] <= 1:
            raise ValueError("bad effort row")
        effort[drift][key] = r["pctEff"]
    return effort


def endpoints(rows):
    result = defaultdict(set)
    for row in rows:
        start = round(1000 * row["UTC"])
        end = round(1000 * row["end"])
        if end <= start:
            raise ValueError("nonpositive interval")
        result[row["DriftName"]].add((start, end))
    return result


def case_rows(effort, annotations, masks):
    for drifter, all_hours in effort.items():
        full = sorted(h for h in all_hours if all_hours[h] == 1)
        starts_ends = annotations.get(drifter, ())
        for _, run_items in groupby(enumerate(full), key=lambda item: item[1] - item[0]):
            run = [hour for _, hour in run_items]
            if len(run) < 3:
                continue
            for side, first in ((1, run[0]), (-1, run[-1])):
                hours = [first, first + side, first + 2 * side]
                day = first // 24
                if any(hour // 24 != day for hour in hours):
                    continue
                begin, finish = min(hours) * HOUR, (max(hours) + 1) * HOUR
                if any(a < finish and b > begin for a, b in masks.get(drifter, ())):
                    continue
                starts, ends = [], []
                for h in hours:
                    lo, hi = h * HOUR, (h + 1) * HOUR
                    starts.append(sum(lo <= a < hi for a, _ in starts_ends))
                    ends.append(sum(lo < b <= hi for _, b in starts_ends))
                guard = "incomplete" if first - side in all_hours else "unknown"
                yield (drifter, day, side, first * HOUR, guard, *starts, *ends)


def midpoint(values):
    return sum(values) / len(values)


def compare(rows):
    values = defaultdict(list)
    for drift, day, side, _, _, s0, s1, s2, e0, e1, e2 in rows:
        signed = side * Fraction(2 * (s0 - e0) - s1 - s2 + e1 + e2, 2)
        values[side, day, drift].append(signed)
    dates = defaultdict(list)
    for (side, day, _), measures in values.items():
        dates[side, day].append(midpoint(measures))
    sides = defaultdict(list)
    for (side, _), measures in dates.items():
        sides[side].append(midpoint(measures))
    return {side: midpoint(measures) for side, measures in sides.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    args = parser.parse_args()
    raw, intervals, masking = read(args.data_dir)
    effort = table(raw["pmBinClick_adrift"])
    if effort != table(raw["pmBinSlow_adrift"]):
        raise ValueError("inconsistent effort")
    regular = endpoints(r for r in intervals if (r["species"], r["call"]) == ("Pm", "Clicks"))
    if any(r["call"] != "Masking" for r in masking):
        raise ValueError("invalid mask")
    rows = list(case_rows(effort, regular, endpoints(masking)))
    sides = compare(rows)
    for direction, label in ((1, "entrance"), (-1, "exit")):
        if direction in sides:
            print(label, sum(row[2] == direction for row in rows), f"{float(sides[direction]):+.9f}")
    if len(sides) == 2:
        primary = midpoint(list(sides.values()))
        print("primary", f"{float(primary):+.9f}", f"({primary})")
    header = "drifter\tday\tdirection\tedge_hour_ms\tneighbor\tstart_e\tstart_i1\tstart_i2\tend_e\tend_i1\tend_i2\n"
    lines = sorted("\t".join(map(str, row)) + "\n" for row in rows)
    print("case SHA-256", sha256((header + "".join(lines)).encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
