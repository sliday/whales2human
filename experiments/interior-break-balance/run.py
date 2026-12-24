"""Replay the frozen interior-break comparison on the two cited releases."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from statistics import mean

ARCHIVES = {
    "S02": (
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        ("loc", "grpvar", "clan_name", "coda_type"),
    ),
    "S782M": (
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
        ("loc", "grpvar", "file", "codatype"),
    ),
}
MISSING = {"", "na", "nan", "#n/a", "none", "null"}
MIN_GAP = Decimal("0.015")
COPY_RADIUS = Decimal("0.002")
PANELS = ("primary", "nonadjacent")


def read_cells(path, archive):
    digest, fields = ARCHIVES[archive]
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{archive} SHA-256 does not match the plan")
    counts = Counter()
    copies = defaultdict(list)
    cells = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            counts["rows"] += 1
            n = int(row["nclicks"])
            if not 6 <= n <= 9:
                counts["other_count"] += 1
                continue
            try:
                year = int(row["year"])
                if archive == "S02":
                    token = row["date"].strip()
                    day = date.fromisoformat(token)
                    if day.isoformat() != token or day.year != year:
                        raise ValueError
                else:
                    day = date(year, int(row["month"]), int(row["day"]))
            except ValueError:
                counts["invalid_date"] += 1
                continue
            labels = tuple(row[name].strip() for name in fields)
            if any(label.lower() in MISSING for label in labels):
                counts["missing_labels"] += 1
                continue
            try:
                gaps = tuple(Decimal(row[f"ICI{j}"]) for j in range(1, n))
            except InvalidOperation:
                counts["invalid_gaps"] += 1
                continue
            if any(not value.is_finite() or value < MIN_GAP for value in gaps):
                counts["invalid_gaps"] += 1
                continue
            earlier = copies[day, labels[0], n]
            if any(all(abs(a - b) <= COPY_RADIUS for a, b in zip(gaps, kept))
                   for kept in earlier):
                counts["near_copies"] += 1
                continue
            earlier.append(gaps)
            interior = sorted(range(2, n - 1), key=lambda j: gaps[j - 1], reverse=True)
            a, b, third = interior[:3]
            if gaps[a - 1] == gaps[b - 1] or gaps[b - 1] == gaps[third - 1]:
                counts["rank_ties"] += 1
                continue
            counts["ranked_rows"] += 1
            cells[day, *labels, n].append((line, a, b))
    return cells, counts


def imbalance(n, first, second):
    """Three times the imbalance in squared clicks, as an integer."""
    p, q = sorted((first, second))
    return 3 * (p * p + (q - p) ** 2 + (n - q) ** 2) - n * n


def score_cells(cells, miss_writer, archive):
    daily = {panel: defaultdict(list) for panel in PANELS}
    excluded = Counter()
    for key, calls in cells.items():
        day, n = key[0], key[-1]
        totals = {panel: Counter() for panel in PANELS}
        contributing = {panel: set() for panel in PANELS}
        for (left, a, b), (right, c, d) in combinations(calls, 2):
            if a == d or c == b:
                excluded["collision"] += 1
                continue
            if a == c or b == d:
                excluded["fixed_position"] += 1
                continue
            observed = imbalance(n, a, b) + imbalance(n, c, d)
            crossed = imbalance(n, a, d) + imbalance(n, c, b)
            separated = min(abs(a - b), abs(c - d), abs(a - d), abs(c - b)) >= 2
            if not separated:
                excluded["shared_click"] += 1
            for panel in PANELS if separated else PANELS[:1]:
                acc = totals[panel]
                acc["pairs"] += 1
                acc["observed"] += observed
                acc["crossed"] += crossed
                direction = "wins" if crossed > observed else "losses" if crossed < observed else "ties"
                acc[direction] += 1
                contributing[panel].update((left, right))
                if miss_writer is not None and crossed <= observed:
                    miss_writer.writerow((archive, panel, left, right,
                                          str(Fraction(crossed - observed, 6))))
        for panel, acc in totals.items():
            if acc["pairs"]:
                acc["codas"] = len(contributing[panel])
                daily[panel][day].append(acc)
    return daily, excluded


def summarize(dates):
    rows = []
    for day, cells in sorted(dates.items()):
        counts = Counter()
        for cell in cells:
            counts.update(cell)
        observed = mean(Fraction(cell["observed"], 6 * cell["pairs"]) for cell in cells)
        crossed = mean(Fraction(cell["crossed"], 6 * cell["pairs"]) for cell in cells)
        rows.append({"date": day.isoformat(), "cells": len(cells), "codas": counts["codas"],
                     "pairs": counts["pairs"], "wins": counts["wins"], "losses": counts["losses"],
                     "ties": counts["ties"], "observed": float(observed),
                     "crossed": float(crossed), "delta": float(crossed - observed)})
    metrics = {name: sum(row[name] for row in rows)
               for name in ("cells", "codas", "pairs", "wins", "losses", "ties")}
    summary = {"dates": len(rows), **metrics}
    summary["supported"] = len(rows) >= 10 and metrics["cells"] >= 20 and metrics["codas"] >= 100
    if not rows:
        return summary, rows
    summary.update({name: mean(row[name] for row in rows) for name in ("observed", "crossed", "delta")})
    scores = [row["delta"] for row in rows]
    generator = Random(754)
    sampled = sorted(sum(scores[generator.randrange(len(scores))] for _ in scores) / len(scores)
                     for _ in range(10000))
    summary["interval"] = [sampled[249], sampled[9749]]
    years = sorted({row["date"][:4] for row in rows})
    if len(years) > 1:
        omissions = [mean(row["delta"] for row in rows if not row["date"].startswith(year))
                     for year in years]
        summary["omit_year_range"] = [min(omissions), max(omissions)]
    if len(rows) > 1:
        omissions = [(sum(scores) - score) / (len(scores) - 1) for score in scores]
        summary["omit_date_range"] = [min(omissions), max(omissions)]
        largest = max(range(len(rows)), key=lambda index: rows[index]["pairs"])
        summary["largest_date"] = rows[largest]
        summary["without_largest_date"] = omissions[largest]
    return summary, rows


def verdict(summaries):
    if any(panel["supported"] and panel["interval"][1] <= 0 for panel in summaries):
        return "retired"
    if all(panel["supported"] and panel["interval"][0] > 0
           and panel.get("omit_year_range", [0])[0] > 0 for panel in summaries):
        return "passes"
    return "inconclusive"


def score(paths, miss_writer=None, show_dates=False):
    output = {}
    for archive, path in zip(ARCHIVES, paths):
        cells, rows = read_cells(path, archive)
        daily, exclusions = score_cells(cells, miss_writer, archive)
        output[archive] = {"row_counts": dict(rows), "pair_exclusions": dict(exclusions)}
        for panel, dates in daily.items():
            summary, day_rows = summarize(dates)
            output[archive][panel] = summary
            if show_dates:
                summary["by_date"] = day_rows
    output["verdict"] = {panel: verdict([output[archive][panel] for archive in ARCHIVES])
                         for panel in PANELS}
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pacific", type=Path)
    parser.add_argument("mediterranean", type=Path)
    parser.add_argument("--dates", action="store_true", help="include a summary of every date")
    parser.add_argument("--misses", type=Path, help="write negative and tied pair locators locally")
    args = parser.parse_args()
    paths = (args.pacific, args.mediterranean)
    if args.misses:
        with args.misses.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("archive", "panel", "left_csv_line", "right_csv_line", "delta"))
            output = score(paths, writer, args.dates)
    else:
        output = score(paths, show_dates=args.dates)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
