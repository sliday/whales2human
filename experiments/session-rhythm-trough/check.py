#!/usr/bin/env python3
"""Independent exact tally of the native T-1762 rhythm bands."""

import argparse
from collections import defaultdict
import csv
from datetime import date
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random


def date_of(raw, month_first):
    first, second, year = map(int, raw.replace("-", "/").split("/"))
    month, day = (first, second) if month_first else (second, first)
    return date(year, month, day)


def direct_band(gaps):
    ln_bounds = ((Decimal("-.12"), Decimal(".12")), (Decimal(".20"), Decimal(".44")),
                 (Decimal(".52"), Decimal(".76")))
    ratio = (gaps[0] + gaps[1]) / (gaps[2] + gaps[3])
    with localcontext() as context:
        context.prec = 55
        log_ratio = (Decimal(ratio.numerator) / Decimal(ratio.denominator)).ln()
    for i, (lo, hi) in enumerate(ln_bounds):
        if lo <= log_ratio < hi:
            return i
    return 3


def independently_rebuild(path, historical, expected_pin):
    if sha256(path.read_bytes()).hexdigest() != expected_pin:
        raise SystemExit("Input version differs from the registration")
    registered = defaultdict(list)
    cell_totals = defaultdict(lambda: [0, 0, 0, 0])
    duplicates = 0
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.reader(source)
        header = next(reader)
        for raw in reader:
            row = dict(zip(header, raw, strict=True))
            if historical:
                name = row["grpvar"].strip()
                if row["recloc"].strip() != "CAR" or not (name.isdecimal() and int(name) > 0):
                    continue
                date_key, count_key = "date", "nclicks"
            else:
                name = row["Unit"].strip()
                if row["Clan"].strip() != "EC1" or name.casefold() in (
                    "", "na", "n/a", "#n/a", "unk", "unknown", "zzz",
                ):
                    continue
                date_key, count_key = "Date", "nClicks"
            try:
                day = date_of(row[date_key], historical)
                permitted = day.year == int(row["year"]) <= 1995 if historical else 2005 <= day.year <= 2016
                if not permitted or int(row[count_key]) != 5:
                    continue
                gaps = tuple(Fraction(value) for value in (row[f"ICI{k}"].strip() for k in range(1, 5)))
            except (ValueError, ZeroDivisionError):
                continue
            if min(gaps) <= Fraction(15, 1000):
                continue
            if any(max(map(abs, (old[i] - gaps[i] for i in range(4)))) < Fraction(2, 1000)
                   for old in registered[day]):
                duplicates += 1
                continue
            registered[day].append(gaps)
            cell_totals[day, name][direct_band(gaps)] += 1
    strong = {key: row for key, row in sorted(cell_totals.items()) if sum(row) >= 20}
    return strong, duplicates


def exact_mean(values):
    values = list(values)
    return sum(values, Fraction()) / len(values)


def summarize(groups):
    contrasts = defaultdict(list)
    weeks = defaultdict(list)
    pooled = [0] * 4
    for (day, _), record in groups.items():
        left, middle, right, outside = record
        for i, value in enumerate(record):
            pooled[i] += value
        contrasts[day].append(Fraction(min(left, right) - middle, left + middle + right + outside))
    for day, scores in sorted(contrasts.items()):
        weeks[day.isocalendar().year, day.isocalendar().week].append(exact_mean(scores))
    full = exact_mean(exact_mean(values) for values in contrasts.values())
    block_info = [(float(sum(values)), len(values)) for values in weeks.values()]
    rng = Random(176265)
    distributions = []
    for _ in range(9999):
        selected = [block_info[int(rng.random() * len(block_info))] for _ in block_info]
        distributions.append(sum(value for value, _ in selected) / sum(n for _, n in selected))
    distributions.sort()
    quantiles = []
    for p in (.025, .975):
        index, weight = divmod(p * (len(distributions) - 1), 1)
        i = int(index)
        quantiles.append((1 - weight) * distributions[i] + weight * distributions[i + 1])
    return len(contrasts), len(weeks), pooled, float(full), quantiles


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dominica", required=True, type=Path)
    cli.add_argument("--idcall", required=True, type=Path)
    args = cli.parse_args()
    archives = (
        ("S01 EC1", args.dominica, False, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
        ("S19 Watkins", args.idcall, True, "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"),
    )
    for name, path, historical, pin in archives:
        groups, duplicates = independently_rebuild(path, historical, pin)
        dates, weeks, pooled, estimate, interval = summarize(groups)
        cells = {(day.isoformat(), group): tally for (day, group), tally in groups.items()}
        digest = sha256(json.dumps(list(cells.items()), separators=(",", ":")).encode()).hexdigest()
        print(json.dumps({"archive": name, "dates": dates, "weeks": weeks, "strata": len(groups),
                          "near_copies": duplicates, "pooled_bands": pooled, "estimate": estimate,
                          "interval": interval, "cell_digest": digest}, sort_keys=True))


if __name__ == "__main__":
    main()
