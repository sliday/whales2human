"""Recount observed co-rosters from individual encounter sets with openpyxl."""
import argparse
from collections import defaultdict
from datetime import datetime, timedelta
from importlib.util import module_from_spec, spec_from_file_location
from math import fsum, isclose
from pathlib import Path
import sys

from openpyxl import load_workbook

sys.dont_write_bytecode = True
SPEC = spec_from_file_location("reference_schedule", Path(__file__).with_name("score.py"))
REFERENCE = module_from_spec(SPEC)
SPEC.loader.exec_module(REFERENCE)


def individual_keys(path):
    by_year = defaultdict(set)
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook["Pix"].values
        header = next(rows)
        indices = [header.index(field) for field in ("DateTime", "Encounter", "IDN", "Males")]
        for row in rows:
            moment, encounter, identity, males = (row[index] for index in indices)
            try:
                day = moment.date() if isinstance(moment, datetime) else (
                    workbook.epoch + timedelta(days=int(moment))
                ).date()
                encounter, identity = float(encounter), float(identity)
                if (2005 <= day.year <= 2016 and encounter > 0 and identity > 0
                        and encounter.is_integer() and identity.is_integer() and float(males) == 0):
                    by_year[day.year, int(identity)].add((day, int(encounter)))
            except (TypeError, ValueError, OverflowError):
                continue
    finally:
        workbook.close()
    return by_year


def average(sequence):
    values = list(sequence)
    return fsum(values) / len(values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photo", required=True, type=Path)
    args = parser.parse_args()
    conditioned = REFERENCE.condition(args.photo)
    if conditioned is None:
        raise SystemExit("Registered support or mixing gate failed")
    months, candidates, links, means, _scales, _null = conditioned
    expected_counts = REFERENCE.co_counts(months, candidates)
    by_year = individual_keys(args.photo)
    all_rosters = defaultdict(set)
    for (_year, whale), keys in by_year.items():
        for key in keys:
            all_rosters[key].add(whale)
    original, _exclusions = REFERENCE.read_rosters(args.photo)
    if dict(all_rosters) != original:
        raise SystemExit("Independent workbook roster extraction disagrees")
    baseline_by_link, history_by_link = [], []
    counted = set()
    for year, pairs in links.items():
        baseline_losses, history_losses = [], []
        for first, second in pairs:
            values = []
            for y in (year, year + 1):
                a, b = by_year[y, first], by_year[y, second]
                key = y, first, second
                joint = len(a.intersection(b))
                if joint != expected_counts[key]:
                    raise SystemExit("Independent intersection count disagrees")
                counted.add(key)
                values.append(joint * 2 / (len(a) + len(b)))
            prior, target = values
            baseline = means[year + 1, first, second]
            extension = (prior - means[year, first, second]) * 0.25
            adjusted = sorted((0.0, baseline + extension, 1.0))[1]
            baseline_losses.append((target - baseline) ** 2)
            history_losses.append((target - adjusted) ** 2)
        baseline_by_link.append(average(baseline_losses))
        history_by_link.append(average(history_losses))
    baseline, history = average(baseline_by_link), average(history_by_link)
    direct = REFERENCE.errors(REFERENCE.losses(expected_counts, links, means, _scales))
    if not all(isclose(left, right, rel_tol=0, abs_tol=1e-12) for left, right in zip(direct, (baseline, history))):
        raise SystemExit("Independently recomputed loss disagrees")
    print(f"verified_rosters={len(all_rosters)} verified_dyad_years={len(counted)}")
    print(f"baseline={baseline:.9f} history={history:.9f} gain={baseline - history:.9f}")


if __name__ == "__main__":
    main()
