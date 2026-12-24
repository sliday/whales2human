#!/usr/bin/env python3
"""Independently recount the S03 audit and compare with the scorer."""

import argparse
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
from math import isclose
from pathlib import Path
import re
from statistics import mean
import subprocess
import sys


def eligible(row):
    codes = row["autovpkcodastr"]
    if len(codes) not in range(2, 27) or set(codes) - {"a", "i"}:
        return False
    for index in range(1, 26):
        value = row[f"ICI{index}"]
        if index >= len(codes):
            if value:
                return False
            continue
        try:
            gap = Decimal(value)
        except InvalidOperation:
            return False
        if not gap.is_finite() or gap <= 0:
            return False
    return True


def compare(path, output):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
    ):
        raise ValueError("S03 SHA-256 mismatch")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = [{key: value.strip() for key, value in row.items()} for row in csv.DictReader(stream)]
    keys = {(row["date"], row["codanum"]) for row in rows}
    assert len(keys) == len(rows)
    for day, ident in keys:
        assert re.fullmatch(r"[0-9]{8}", day) and ident
        datetime.strptime(day, "%Y%m%d")
    use = [row for row in rows if eligible(row)]
    all_rows = set(range(len(use)))
    assert output["exclusions"] == len(rows) - len(use)
    marks = [row["autovpkcodastr"] for row in use]
    dates = {row["date"] for row in use}
    day_sets = {day: {i for i, row in enumerate(use) if row["date"] == day} for day in dates}
    ends = ("mean_pk1", "meandist_pk1", "meandiff_pk1", "mean_pk2", "meandist_pk2", "meandiff_pk2")
    finite = {field: {i for i, row in enumerate(use)
                      if row[field] and Decimal(row[field]).is_finite()} for field in ends}
    predictions = {(field, "", "always"): all_rows for field in ends[:3]}
    for code in ("i", "a"):
        all_code = {i for i, s in enumerate(marks) if set(s) == {code}}
        seen = {i for i, s in enumerate(marks) if code in set(s)}
        repeated = {i for i, s in enumerate(marks) if len(re.findall(code, s)) >= 2}
        adjacent = {i for i, s in enumerate(marks) if re.search(f"{code}{{2}}", s)}
        predictions["mean_pk2", code, "any"] = seen
        predictions["meandist_pk2", code, "gate"] = all_code
        predictions["meandiff_pk2", code, "gate"] = all_code
        predictions["meandist_pk2", code, "rival"] = repeated
        predictions["meandiff_pk2", code, "rival"] = adjacent

    all_a = predictions["meandiff_pk2", "a", "gate"]
    all_i = predictions["meandiff_pk2", "i", "gate"]
    mixed = all_rows - all_a - all_i
    two = predictions["meandist_pk2", "i", "rival"]
    witness = mixed & predictions["meandiff_pk2", "i", "rival"]
    panels = {"all-a": all_a, "all-i": all_i, "mixed one i": mixed - two,
              "mixed separated i": (mixed & two) - witness, "mixed adjacent ii": witness}

    for (field, polarity, rule), expected in predictions.items():
        label = " ".join(piece for piece in (field, polarity, rule) if piece)
        available = finite[field]
        tests = output["tables"][label]
        assert tests.get("observed 1 predicted 1", 0) == len(expected & available), label
        assert tests.get("observed 1 predicted 0", 0) == len(available - expected), label
        assert tests.get("observed 0 predicted 1", 0) == len(expected - available), label
        assert tests.get("observed 0 predicted 0", 0) == len(all_rows - expected - available), label
        for panel, group in panels.items():
            assert output["panel_errors"].get(panel, {}).get(label, 0) == len(
                group & (expected ^ available)
            ), (panel, label)
    for panel, group in panels.items():
        panel_output = output["groups"].get(panel, {})
        assert panel_output.get("codas", 0) == len(group)
        assert all(panel_output.get(field, 0) == len(group & finite[field]) for field in ends)

    rank_one = set.intersection(*(finite[field] for field in ends[:3]))
    summaries = finite["meandist_pk2"] & finite["meandiff_pk2"]
    for panel, ids in [("all eligible", all_rows), ("rank one", rank_one),
                       ("both rank-two summaries", summaries),
                       ("all six fields", set.intersection(*finite.values()))]:
        assert output["retention"][panel] == {
            "codas": len(ids),
            "mixed codas": len(ids & mixed),
            "unlike pairs": sum(len(re.split(r"(?<=a)(?=i)|(?<=i)(?=a)", marks[i])) - 1 for i in ids),
        }

    witness_counts = {day: len(ids & witness) for day, ids in day_sets.items()}
    peak = max(witness_counts.values())
    witness_dates = sum(bool(n) for n in witness_counts.values())
    assert output["witnesses"] == {
        "codas": len(witness), "dates": witness_dates,
        "largest_dates": sorted(day for day in dates if witness_counts[day] == peak),
        "largest_count": peak, "codas_after_omission": len(witness) - peak,
        "dates_after_omission": witness_dates - bool(peak),
        "floor_passed": len(witness) >= 20 and witness_dates >= 5,
    }
    for field in ends[4:]:
        fractions = {}
        for rule in ("gate", "rival"):
            errors = predictions[field, "i", rule] ^ finite[field]
            fractions[rule] = {day: len(errors & ids) / len(ids) for day, ids in day_sets.items()}
            for day, ids in day_sets.items():
                assert output["dates"][day][f"{field} {rule} errors"] == len(errors & ids)
                assert output["dates"][day]["codas"] == len(ids)
                for panel, group in panels.items():
                    assert output["dates"][day].get(panel, 0) == len(group & ids)
        gain = {day: fractions["rival"][day] - fractions["gate"][day] for day in dates}
        loo = [mean(gain[day] for day in dates - {omit}) for omit in dates]
        reference = output["date_rates"][field]
        pairs = {
            "equal_date_gate": mean(fractions["gate"].values()),
            "equal_date_rival": mean(fractions["rival"].values()),
            "equal_date_rival_minus_gate": mean(gain.values()),
            "pooled_rival_minus_gate": sum(gain[day] * len(day_sets[day]) for day in dates) / len(use),
        }
        assert all(isclose(value, reference[key], abs_tol=1e-12) for key, value in pairs.items())
        assert all(isclose(x, y, abs_tol=1e-12) for x, y in
                   zip((min(loo), max(loo)), reference["omit_one_date_range"]))
    print(f"Independent audit matched {len(use)}/{len(rows)} rows on {len(dates)} dates "
          f"and {len(witness)} mixed adjacent-ii witnesses on {witness_dates} dates.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    args = parser.parse_args()
    scorer = Path(__file__).with_name("score.py")
    raw_output = subprocess.check_output(
        [sys.executable, "-I", "-X", "utf8", str(scorer), "--input", str(args.input)]
    )
    compare(args.input, json.loads(raw_output))


if __name__ == "__main__":
    main()
