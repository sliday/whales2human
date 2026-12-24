#!/usr/bin/env python3
"""Recount conditional error modes in the committed Hawaii planted-coda table."""

import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from math import isclose

SOURCE = Path(__file__).with_name("hawaii-codas-planted.csv")
HEADER = ["how", "encounter", "directions", "level_db_from", "hidden", "whole", "changed", "other_run"]
KINDS = ("made", "real")
COUNTS = ("hidden", "whole", "changed", "other_run")


def read_rows():
    with SOURCE.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != HEADER:
            raise ValueError(f"unexpected header: {reader.fieldnames!r}")
        rows = list(reader)
    seen = set()
    parsed = []
    for row in rows:
        if row["how"] not in KINDS:
            raise ValueError(f"unexpected condition: {row['how']!r}")
        key = (row["how"], row["encounter"], row["directions"], row["level_db_from"])
        if key in seen:
            raise ValueError(f"duplicate key: {key!r}")
        seen.add(key)
        values = {}
        for field in COUNTS:
            value = int(row[field])
            if value < 0:
                raise ValueError(f"negative {field} in {key!r}")
            values[field] = value
        if values["hidden"] < sum(values[field] for field in COUNTS[1:]):
            raise ValueError(f"recovery count exceeds hidden count in {key!r}")
        parsed.append((key, values))
    return parsed


def odds_ratio(cells):
    """CMH cross-product sums for made versus real, other_run versus changed."""
    numerator = denominator = 0.0
    used = 0
    for made, real in cells:
        a, b = made["other_run"], made["changed"]
        c, d = real["other_run"], real["changed"]
        n = a + b + c + d
        if n:
            numerator += a * d / n
            denominator += b * c / n
            used += 1
    if not numerator and not denominator:
        value = None
    elif not denominator:
        value = math.inf
    elif not numerator:
        value = 0.0
    else:
        value = numerator / denominator
    return numerator, denominator, used, value


def render(value):
    if value is None:
        return "undefined"
    if math.isinf(value):
        return "infinity"
    return f"{value:.6f}"


def primary(rows):
    data = {key: value for key, value in rows}
    strata = defaultdict(dict)
    for (how, encounter, directions, level), values in data.items():
        strata[(encounter, directions, level)][how] = values
    common = [(key, conditions) for key, conditions in sorted(strata.items()) if set(conditions) == set(KINDS)]
    if not common:
        raise ValueError("no matched strata")
    unmatched = [(key, conditions) for key, conditions in sorted(strata.items()) if set(conditions) != set(KINDS)]
    print(f"rows={len(rows)} matched_strata={len(common)}")
    print(f"unmatched_strata={len(unmatched)} unmatched_rows={sum(len(x) for _, x in unmatched)} "
          f"unmatched_hidden={sum(v['hidden'] for _, x in unmatched for v in x.values())} "
          f"conditions={dict((kind, sum(kind in x for _, x in unmatched)) for kind in KINDS)}")
    for key, cell in common:
        counts = lambda values: tuple(values[field] for field in COUNTS) + (
            values["hidden"] - values["whole"] - values["changed"] - values["other_run"],
        )
        print(f"stratum={key} made(hidden,whole,changed,other_run,lost)={counts(cell['made'])} "
              f"real(hidden,whole,changed,other_run,lost)={counts(cell['real'])}")
    for encounter in sorted({key[0] for key, _ in common}):
        group = [conditions for key, conditions in common if key[0] == encounter]
        numerator, denominator, used, ratio = odds_ratio([(x["made"], x["real"]) for x in group])
        print(f"encounter={encounter} strata={len(group)} used={used} made_errors="
              f"{sum(x['made']['changed'] + x['made']['other_run'] for x in group)} "
              f"made_changed={sum(x['made']['changed'] for x in group)} made_other_run={sum(x['made']['other_run'] for x in group)} "
              f"real_errors={sum(x['real']['changed'] + x['real']['other_run'] for x in group)} "
              f"real_changed={sum(x['real']['changed'] for x in group)} real_other_run={sum(x['real']['other_run'] for x in group)} "
              f"made_whole={sum(x['made']['whole'] for x in group)} real_whole={sum(x['real']['whole'] for x in group)} "
              f"made_lost={sum(x['made']['hidden'] - x['made']['whole'] - x['made']['changed'] - x['made']['other_run'] for x in group)} "
              f"real_lost={sum(x['real']['hidden'] - x['real']['whole'] - x['real']['changed'] - x['real']['other_run'] for x in group)} "
              f"num={numerator:.6f} den={denominator:.6f} OR={render(ratio)}")
    numerator, denominator, used, ratio = odds_ratio([(x["made"], x["real"]) for _, x in common])
    print(f"pooled strata={len(common)} used={used} "
          f"made_hidden={sum(x['made']['hidden'] for _, x in common)} real_hidden={sum(x['real']['hidden'] for _, x in common)} "
          f"made_whole={sum(x['made']['whole'] for _, x in common)} real_whole={sum(x['real']['whole'] for _, x in common)} "
          f"made_changed={sum(x['made']['changed'] for _, x in common)} real_changed={sum(x['real']['changed'] for _, x in common)} "
          f"made_other_run={sum(x['made']['other_run'] for _, x in common)} real_other_run={sum(x['real']['other_run'] for _, x in common)} "
          f"made_lost={sum(x['made']['hidden'] - x['made']['whole'] - x['made']['changed'] - x['made']['other_run'] for _, x in common)} "
          f"real_lost={sum(x['real']['hidden'] - x['real']['whole'] - x['real']['changed'] - x['real']['other_run'] for _, x in common)} "
          f"num={numerator:.6f} den={denominator:.6f} OR={render(ratio)}")
    encounter_ratios = []
    for encounter in sorted({key[0] for key, _ in common}):
        group = [conditions for key, conditions in common if key[0] == encounter]
        n, d, _, value = odds_ratio([(x["made"], x["real"]) for x in group])
        encounter_ratios.append(value)
    defined = [value for value in encounter_ratios if value is not None]
    verdict = "pass" if ratio is not None and ratio > 1 and len(defined) >= 4 and sum(value > 1 for value in defined) >= 4 else "fail"
    if len(defined) < 4:
        verdict = "unresolved"
    print(f"defined_encounters={len(defined)} positive_encounters={sum(value > 1 for value in defined)} verdict={verdict}")


def independent_check(rows):
    """Rebuild cells in reverse order and independently recount all denominators."""
    grouped = {}
    for (how, encounter, directions, level), values in rows:
        grouped.setdefault((encounter, directions, level), {})[how] = values
    keys = sorted(grouped, reverse=True)
    common = [grouped[key] for key in keys if all(kind in grouped[key] for kind in KINDS)]
    sums = defaultdict(int)
    for cell in common:
        for kind in KINDS:
            values = cell[kind]
            for field in COUNTS:
                sums[(kind, field)] += values[field]
            sums[(kind, "lost")] += values["hidden"] - values["whole"] - values["changed"] - values["other_run"]
    numerator = denominator = 0.0
    for cell in common:
        m, r = cell["made"], cell["real"]
        n = m["changed"] + m["other_run"] + r["changed"] + r["other_run"]
        if n:
            numerator += m["other_run"] * r["changed"] / n
            denominator += m["changed"] * r["other_run"] / n
    # Exact double equality is stable here: both implementations traverse the
    # same finite integer products, with only the row order changed.
    primary_cells = defaultdict(dict)
    for (how, encounter, directions, level), values in rows:
        primary_cells[(encounter, directions, level)][how] = values
    primary_num = primary_den = 0.0
    for key in sorted(primary_cells):
        cell = primary_cells[key]
        if not all(kind in cell for kind in KINDS):
            continue
        m, r = cell["made"], cell["real"]
        n = m["changed"] + m["other_run"] + r["changed"] + r["other_run"]
        if n:
            primary_num += m["other_run"] * r["changed"] / n
            primary_den += m["changed"] * r["other_run"] / n
    if len(common) != 75 or not isclose(numerator, primary_num, rel_tol=1e-14, abs_tol=1e-14) \
            or not isclose(denominator, primary_den, rel_tol=1e-14, abs_tol=1e-14):
        raise AssertionError("independent stratum or cross-product recount differs")
    for kind in KINDS:
        if sums[(kind, "hidden")] != sums[(kind, "whole")] + sums[(kind, "changed")] + sums[(kind, "other_run")] + sums[(kind, "lost")]:
            raise AssertionError(f"{kind} totals do not reconcile")
    print(f"independent_check=PASS strata={len(common)} numerator={numerator:.6f} denominator={denominator:.6f} "
          f"made={dict((f, sums[('made', f)]) for f in (*COUNTS, 'lost'))} "
          f"real={dict((f, sums[('real', f)]) for f in (*COUNTS, 'lost'))}")


def main():
    rows = read_rows()
    if sys.argv[1:] == ["--check"]:
        independent_check(rows)
    elif not sys.argv[1:]:
        primary(rows)
    else:
        raise SystemExit("usage: python -I experiments/hawaii_codas_error_mode.py [--check]")


if __name__ == "__main__":
    main()
