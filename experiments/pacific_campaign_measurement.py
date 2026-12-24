#!/usr/bin/env python3
"""Descriptive S02 location-year duration and interval-grid audit."""
from __future__ import annotations

import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import median

EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
META = ("clan_name", "coda_type", "date", "loc", "year", "nclicks")
GRIDS = (Decimal("0.001"), Decimal("0.0001"), Decimal("0.00001"))


def dec(token: str) -> Decimal | None:
    try:
        value = Decimal(token)
    except (InvalidOperation, ValueError):
        return None
    return value if value.is_finite() else None


def mean(values: list[Fraction]) -> Fraction:
    return sum(values, Fraction(0)) / len(values)


def cell_differences(blocks: dict[tuple[str, str], list[Fraction]], omitted: str | None = None):
    dates = [ds for block, ds in blocks.items() if block[0] != omitted and ds]
    if len(dates) < 2:
        return None
    between = [abs(a - b) for a, b in combinations(map(mean, dates), 2)]
    within = [abs(a - b) for ds in dates for a, b in combinations(ds, 2)]
    return mean(between), mean(within) if within else Fraction(0)


def ratio(numerator: Fraction, denominator: Fraction) -> Fraction | None:
    return numerator / denominator if denominator else None


def upper_median(values: tuple[Fraction, ...]) -> Fraction:
    return sorted(values)[len(values) // 2]


def summarize(pairs: list[tuple[Fraction, Fraction]]) -> dict[str, Fraction | int | None]:
    between, within = zip(*pairs)
    cell_ratios = [b / w for b, w in pairs if w]
    return {
        "cells": len(pairs),
        "median_difference": median(b - w for b, w in pairs),
        "median_between": median(between),
        "median_within": median(within),
        "median_cell_ratio": median(cell_ratios) if cell_ratios else None,
        "ratio_cells": len(cell_ratios),
        "ratio_of_medians": ratio(median(between), median(within)),
        "historical_ratio_of_upper_medians": ratio(upper_median(between), upper_median(within)),
    }


def format_value(value: Fraction | int | None) -> str:
    if value is None:
        return "NA"
    if isinstance(value, Fraction):
        return f"{Decimal(value.numerator) / value.denominator:.6f}"
    return str(value)


def read_rows(path: Path) -> tuple[list[dict[str, str]], str]:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise SystemExit(f"input SHA-256 mismatch: {digest}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream)), digest


def audit(path: Path) -> None:
    rows, digest = read_rows(path)
    meta_missing = sum(any(not row[k].strip() or row[k].strip().upper() == "#N/A" for k in META) for row in rows)
    candidates: list[dict[str, object]] = []
    invalid_reconstruction = 0
    for row in rows:
        if any(not row[k].strip() or row[k].strip().upper() == "#N/A" for k in META):
            continue
        n = int(row["nclicks"])
        if not 3 <= n <= 10:
            continue
        gaps = [dec(row[f"ICI{i}"]) for i in range(1, n)]
        duration = dec(row["duration"])
        resid = None
        if duration is None or duration <= 0 or any(x is None for x in gaps):
            invalid_reconstruction += 1
        else:
            resid = Fraction(duration) - sum(Fraction(x) for x in gaps if x is not None)
        valid_gaps = [x for x in gaps if x is not None and x > 0]
        grid_shares = [
            Fraction(sum(x % grid == 0 for x in valid_gaps), len(valid_gaps))
            if valid_gaps else None
            for grid in GRIDS
        ]
        cell = (row["clan_name"], row["coda_type"], row["nclicks"])
        block = (row["loc"], row["year"])
        metrics: list[Fraction | None] = [
            resid,
            abs(resid) if resid is not None else None,
            Fraction(resid == 0) if resid is not None else None,
            *grid_shares,
        ]
        candidates.append({"cell": cell, "block": block, "date": row["date"], "metrics": metrics})

    # Match structure using metadata alone, then retain cells with >=2 dates
    # in each of at least two location-year blocks.
    dates_by_cell_block: dict[tuple[tuple[str, ...], tuple[str, str]], set[str]] = defaultdict(set)
    for item in candidates:
        dates_by_cell_block[(item["cell"], item["block"])].add(item["date"])
    block_dates_by_cell: dict[tuple[str, ...], dict[tuple[str, str], set[str]]] = defaultdict(dict)
    for (cell, block), dates in dates_by_cell_block.items():
        if len(dates) >= 2:
            block_dates_by_cell[cell][block] = dates
    matched = {cell for cell, blocks in block_dates_by_cell.items() if len(blocks) >= 2}

    daily: dict[tuple[tuple[str, ...], tuple[str, str], str], list[list[Fraction]]] = defaultdict(lambda: [[] for _ in range(6)])
    for item in candidates:
        if item["cell"] not in matched or item["date"] not in block_dates_by_cell[item["cell"]].get(item["block"], set()):
            continue
        for j, value in enumerate(item["metrics"]):
            if value is not None:
                daily[(item["cell"], item["block"], item["date"])][j].append(value)

    by_cell_metric: dict[tuple[str, ...], list[dict[tuple[str, str], list[Fraction]]]] = defaultdict(list)
    for (cell, block, date), values in daily.items():
        for j, vals in enumerate(values):
            if vals:
                while len(by_cell_metric[cell]) <= j:
                    by_cell_metric[cell].append(defaultdict(list))
                by_cell_metric[cell][j][block].append(mean(vals))

    labels = ("signed_resid_s", "abs_resid_s", "exact_sum_rate", "grid_1ms", "grid_0.1ms", "grid_0.01ms")
    print(f"SHA256 {digest}")
    print(f"rows {len(rows)} metadata_excluded {meta_missing} eligible {len(candidates)}")
    print(f"matched_cells {len(matched)} matched_blocks {len({b for c in matched for b in block_dates_by_cell[c]})} cell_blocks {sum(len(block_dates_by_cell[c]) for c in matched)}")
    print(f"invalid_reconstruction_rows {invalid_reconstruction}")
    block_metrics: dict[tuple[str, str], list[list[Fraction]]] = defaultdict(lambda: [[] for _ in range(4)])
    block_dates: dict[tuple[str, str], list[str]] = defaultdict(list)
    for item in candidates:
        if item["cell"] not in matched or item["date"] not in block_dates_by_cell[item["cell"]].get(item["block"], set()):
            continue
        block_dates[item["block"]].append(item["date"])
        for j, value in enumerate(item["metrics"][2:]):
            if value is not None:
                block_metrics[item["block"]][j].append(value)
    print("block loc year rows dates exact_sum grid_1ms grid_0.1ms grid_0.01ms")
    for block in sorted(block_metrics):
        dates = block_dates[block]
        shares = [mean(values) if values else None for values in block_metrics[block]]
        print("BLOCK", *block, len(dates), len(set(dates)), *(format_value(share) for share in shares))
    for j, label in enumerate(labels):
        cells = [metrics[j] for metrics in by_cell_metric.values() if len(metrics) > j]
        pairs = [pair for blocks in cells if (pair := cell_differences(blocks)) is not None]
        if not pairs:
            print(f"{label} cells=0")
            continue
        larger = sum(b > w for b, w in pairs)
        equal = sum(b == w for b, w in pairs)
        stats = summarize(pairs)
        print(label, *(f"{k}={format_value(v)}" for k, v in stats.items()),
              f"larger/equal/smaller={larger}/{equal}/{len(pairs) - larger - equal}")
        locs = sorted({b[0] for blocks in cells for b in blocks})
        for loc in locs:
            retained = [pair for blocks in cells if (pair := cell_differences(blocks, loc)) is not None]
            stats = summarize(retained) if retained else {"cells": 0, "ratio_cells": 0}
            print("LOO_LOCATION", label, loc, *(f"{k}={format_value(stats.get(k))}" for k in (
                "cells", "median_cell_ratio", "ratio_cells", "ratio_of_medians", "historical_ratio_of_upper_medians")))
    print("DATE JACKKNIFE: date-weighted pooled metric min/max after deleting one date, by metric")
    for j, label in enumerate(labels):
        date_values: dict[str, list[Fraction]] = defaultdict(list)
        for (cell, block, date), vals in daily.items():
            if len(vals) > j and vals[j]:
                date_values[date].append(mean(vals[j]))
        pooled = {d: mean(v) for d, v in date_values.items()}
        leave = [mean([x for d, x in pooled.items() if d != omitted]) for omitted in pooled if len(pooled) > 1]
        print("JACKKNIFE", label, format_value(min(leave)), format_value(max(leave)))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    args = parser.parse_args()
    audit(args.input)


if __name__ == "__main__":
    main()
