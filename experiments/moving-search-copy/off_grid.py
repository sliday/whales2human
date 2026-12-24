"""Test a half-grid planted slope on the frozen common-coverage cases."""

import argparse
from collections import Counter
import csv
from pathlib import Path

import numpy as np

from score import (
    ARMS, DATES, MINUTE, MODELS, SCALE, SECOND, cases, evaluate, interval,
    ranges_and_tracks, records,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("primary_cases", type=Path, help="CSV produced by score.py --cases")
    args = parser.parse_args()
    with args.primary_cases.open(encoding="utf-8-sig", newline="") as handle:
        primary = {
            (row["date"], int(row["a"]), int(row["b"]), int(row["minute"])): row
            for row in csv.DictReader(handle)
            if not int(row["old"])
            and all(int(row[f"{arm}_{model}_covered"]) for arm in ARMS for model in MODELS)
        }
    totals = Counter()
    windows, tracks = ranges_and_tracks(records())
    for key, minute, old, a, _ in cases(windows, tracks):
        row = primary.pop((*key, minute), None)
        if row is None:
            continue
        assert not old
        date = key[0]
        totals[date, "windows"] += 1
        totals[date, "on_grid_hits"] += int(row["plant_moving_compatible"])

        # Use the original 350 ms offset, jitter and every-seventh deletion,
        # plus half of one slope step. Round down by less than 10 ns.
        ordinal = np.arange(len(a))
        kept = (ordinal + 1) % 7 != 0
        shifted = (
            SCALE * a + (13 * (a - 15 * SECOND)) // 2
            + 35_000 * SCALE + (2 - ordinal % 5) * 100 * SCALE
        )
        off_grid = interval(shifted[kept], 0, MINUTE * SCALE)
        *_, covered, compatible = evaluate(a, off_grid)["moving"]
        totals[date, "off_grid_covered"] += covered
        totals[date, "off_grid_hits"] += compatible
    assert not primary, "Some frozen cases were missing from the replay"
    fields = ("windows", "on_grid_hits", "off_grid_covered", "off_grid_hits")
    print("date", *fields)
    for date in DATES:
        print(date, *(totals[date, field] for field in fields))
    print("total", *(sum(totals[date, field] for date in DATES) for field in fields))


if __name__ == "__main__":
    main()
