#!/usr/bin/env python3
"""Sensitivity of T-1709 Pacific era transfer to the year-only 1992 block."""
import csv
import hashlib
import itertools
import json
import math
import pathlib
import sys
from collections import defaultdict

EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
LENGTHS = tuple(range(4, 11))
CLAN_MISSING = {"", "NA", "#N/A"}


def load(path, measure, include_1992=False):
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("unexpected S02 v2 SHA-256")
    calls = []
    with pathlib.Path(path).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            date = row["date"]
            year_only = date == "1992"
            if len(date) != 10 and not (include_1992 and year_only):
                continue
            clan = row["clan_name"]
            if clan in CLAN_MISSING:
                continue
            try:
                n = int(float(row["nclicks"]))
            except (ValueError, TypeError):
                continue
            if n not in LENGTHS:
                continue
            try:
                gaps = [float(row[f"ICI{i}"]) for i in range(1, n)]
            except (ValueError, TypeError):
                continue
            if not all(math.isfinite(g) and g > 0 for g in gaps):
                continue
            if measure == "last":
                value = math.log(gaps[-1] / (sum(gaps[:-1]) / (len(gaps) - 1)))
            elif measure == "first":
                value = math.log(gaps[0] / (sum(gaps[1:]) / (len(gaps) - 1)))
            else:
                value = math.log(sum(gaps) / len(gaps))
            year = 1992 if year_only else int(date[:4])
            day = row["loc"] + date
            calls.append((clan, day, year, n, value))
    return calls


def cells(calls):
    sums = defaultdict(lambda: [0.0, 0])
    for clan, day, year, n, value in calls:
        a = sums[(clan, day, year, n)]
        a[0] += value
        a[1] += 1
    return [(clan, day, year, n, total / count, count)
            for (clan, day, year, n), (total, count) in sums.items() if count >= 3]


def era_table(cell_rows, era, clans):
    out = {g: {} for g in clans}
    for g in clans:
        for n in LENGTHS:
            vals = [v for c, _d, y, nn, v, _k in cell_rows
                    if c == g and nn == n and ((y <= 1995) if era == "early" else (y >= 1999))]
            if vals:
                out[g][n] = sum(vals) / len(vals)
    for n in LENGTHS:
        vals = [out[g][n] for g in clans if n in out[g]]
        mean = sum(vals) / len(vals) if vals else 0.0
        for g in clans:
            if n in out[g]:
                out[g][n] -= mean
    return out


def scores(early, late, clans, order):
    """Return the additive clan contributions to each estimand."""
    pooled = [0.0] * len(clans)
    pearson = [0.0] * len(clans)
    ssx, ssy, pairs = 0.0, 0.0, 0
    for n, m in itertools.permutations(LENGTHS, 2):
        points = [(i, early[g][n], late[clans[order[i]]][m])
                  for i, g in enumerate(clans) if n in early[g] and m in late[clans[order[i]]]]
        for i, x, y in points:
            pooled[i] += x * y
            ssx += x * x
            ssy += y * y
        if len(points) < 4:
            continue
        xbar = sum(x for _, x, _ in points) / len(points)
        ybar = sum(y for _, _, y in points) / len(points)
        centered = [(i, x - xbar, y - ybar) for i, x, y in points]
        den = math.sqrt(sum(x * x for _, x, _ in centered) * sum(y * y for _, _, y in centered))
        if den:
            pairs += 1
            for i, x, y in centered:
                pearson[i] += x * y / den
    pooled_den = math.sqrt(ssx * ssy)
    return {
        "pooled": [value / pooled_den for value in pooled],
        "pearson": [value / pairs for value in pearson],
    }


def evaluate(cell_rows, *, permute=False):
    early_groups = {g for g, _d, y, _n, _v, _k in cell_rows if y <= 1995}
    late_groups = {g for g, _d, y, _n, _v, _k in cell_rows if y >= 1999}
    clans = sorted(early_groups & late_groups)
    early, late = era_table(cell_rows, "early", clans), era_table(cell_rows, "late", clans)
    identity = tuple(range(len(clans)))
    contributions = scores(early, late, clans, identity)
    observed = {method: sum(values) for method, values in contributions.items()}
    if not permute:
        return observed

    null = {method: [] for method in observed}
    for order in itertools.permutations(identity):
        for method, values in scores(early, late, clans, order).items():
            null[method].append(sum(values))
    stats = {}
    for method, values in null.items():
        ordered = sorted(values)
        at = (len(ordered) - 1) * 0.95
        lo = math.floor(at)
        q95 = ordered[lo] + (at - lo) * (ordered[lo + 1] - ordered[lo])
        stats[method] = {
            "r": observed[method],
            "null_mean": sum(values) / len(values),
            "null95": q95,
            "p": sum(value >= observed[method] - 1e-12 for value in values) / len(values),
            "contributions": dict(zip(clans, contributions[method])),
        }
    return {
        "n_cells": len(cell_rows),
        "early": {g: [early[g].get(n) for n in LENGTHS] for g in clans},
        "late": {g: [late[g].get(n) for n in LENGTHS] for g in clans},
        "stats": stats,
    }


def controls(calls, day_cells):
    counts = defaultdict(int)
    for clan, day, year, _n, _value in calls:
        if clan == "SH" and year <= 1995:
            counts[day] += 1
    cells_per_day = defaultdict(int)
    for clan, day, year, _n, _value, _count in day_cells:
        if clan == "SH" and year <= 1995:
            cells_per_day[day] += 1
    return [(day, counts[day], count) for day, count in sorted(cells_per_day.items())
            if 8 <= counts[day] <= 18]


def audit(path):
    output = {"measures": {}}
    for measure in ("speed", "last", "first"):
        included_calls = load(path, measure, include_1992=True)
        exact_calls = [row for row in included_calls if not row[1].endswith("1992")]
        base_cells, added_cells = cells(exact_calls), cells(included_calls)
        if measure == "speed":
            matches = controls(exact_calls, base_cells)
            output["qualified_1992"] = sorted([n, count] for _g, day, _y, n, _v, count
                                             in added_cells if day.endswith("1992"))
        base = evaluate(base_cells, permute=True)
        added = evaluate(added_cells, permute=True)
        omissions = []
        for day, calls, n_cells in matches:
            kept = [row for row in base_cells if (row[0], row[1]) != ("SH", day)]
            shifted = evaluate(kept)
            delta = {method: value - base["stats"][method]["r"] for method, value in shifted.items()}
            omissions.append({"calls": calls, "cells": n_cells, "delta": delta})
        clan_deletions = {}
        for clan in base["early"]:
            old = evaluate([row for row in base_cells if row[0] != clan])
            new = evaluate([row for row in added_cells if row[0] != clan])
            clan_deletions[clan] = {"base": old, "added": new}
        output["measures"][measure] = {
            "base": base, "added": added,
            "controls": omissions, "clan_deletions": clan_deletions,
        }
    return output


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I experiments/accent/date-resolution.py S02_V2.csv")
    print(json.dumps(audit(sys.argv[1]), indent=2, allow_nan=False))
