#!/usr/bin/env python3
"""Aggregate-only exact row correspondence audit for S01 and S19A."""

import argparse
import csv
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re


EXPECTED = {
    "s01_dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "s01_codas": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "s19a_retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def read_csv(path, digest, required):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise SystemExit(f"SHA-256 mismatch: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or not set(required).issubset(reader.fieldnames):
            raise SystemExit(f"Unexpected schema: {path.name}")
        return list(reader)


def day_key(value, source):
    value = value.strip()
    if source == "s01":
        pattern = r"^(\d{2})[/-](\d{2})[/-](\d{4})$"
        match = re.fullmatch(pattern, value)
        if not match:
            return None
        day, month, year = map(int, match.groups())
    else:
        match = re.fullmatch(r"^(\d{2})-(\d{2}|מרץ|מאי)-(\d{4})$", value)
        if not match:
            return None
        day_s, month_s, year_s = match.groups()
        month = {"מרץ": 3, "מאי": 5}.get(month_s, int(month_s) if month_s.isdigit() else 0)
        day, year = int(day_s), int(year_s)
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def int_value(value):
    value = value.strip()
    if not re.fullmatch(r"\d+", value):
        return None
    return int(value)


def decimal_value(value):
    try:
        return Decimal(value.strip())
    except (InvalidOperation, ValueError):
        return None


def primary_key(row, source):
    day = day_key(row.get("Date", ""), source)
    number = int_value(row.get("codaNUM2018", ""))
    return (day, number) if day is not None and number is not None else None


def secondary_key(row):
    rec = row.get("REC", "").strip()
    ts = row.get("TsTo", "").strip()
    return (rec, ts) if rec and ts else None


def row_metadata_disagreements(left, right):
    fields = ["nClicks"] + [f"ICI{i}" for i in range(1, 10)]
    bad = {}
    for field in fields:
        a, b = left.get(field, ""), right.get(field, "")
        if field == "nClicks":
            equal = int_value(a) is not None and int_value(a) == int_value(b)
        else:
            da, db = decimal_value(a), decimal_value(b)
            equal = da is not None and db is not None and da == db
        bad[field] = int(not equal)
    return bad


def unique_join(left_rows, right_rows, key_fn, compare):
    left_keys = [key_fn(row) for row in left_rows]
    right_keys = [key_fn(row) for row in right_rows]
    left_count = Counter(key for key in left_keys if key is not None)
    right_count = Counter(key for key in right_keys if key is not None)
    left_duplicates = {key for key, count in left_count.items() if count > 1}
    right_duplicates = {key for key, count in right_count.items() if count > 1}
    left_unmatched = sum(count for key, count in left_count.items() if key not in right_count)
    right_unmatched = sum(count for key, count in right_count.items() if key not in left_count)
    # Rule 6 assigns absent keys to unmatched before testing their multiplicity.
    left_unshared_duplicates = sum(left_count[key] for key in left_duplicates if key not in right_count)
    right_unshared_duplicates = sum(right_count[key] for key in right_duplicates if key not in left_count)
    shared_ambiguous = (left_duplicates | right_duplicates) & left_count.keys() & right_count.keys()
    left_ambiguous = sum(left_count[key] for key in shared_ambiguous)
    right_ambiguous = sum(right_count[key] for key in shared_ambiguous)
    left_by_key = {key: row for key, row in zip(left_keys, left_rows) if key is not None and left_count[key] == 1}
    result = {
        "left_rows": len(left_rows),
        "right_rows": len(right_rows),
        "left_invalid_rows": sum(key is None for key in left_keys),
        "right_invalid_rows": sum(key is None for key in right_keys),
        "left_ambiguous_rows": left_ambiguous,
        "right_ambiguous_rows": right_ambiguous,
        "left_unique_keys": sum(count == 1 for count in left_count.values()),
        "right_unique_keys": sum(count == 1 for count in right_count.values()),
        "unique_matches": 0,
        "unmatched_left_valid_rows": left_unmatched,
        "unmatched_right_valid_rows": right_unmatched,
        "duplicate_key_groups": {
            "left": len(left_duplicates), "right": len(right_duplicates),
            "shared": len(left_duplicates & right_duplicates),
        },
        "historical_duplicate_first": {
            "left_ambiguous_rows": left_ambiguous + left_unshared_duplicates,
            "right_ambiguous_rows": right_ambiguous + right_unshared_duplicates,
            "unmatched_left_valid_rows": left_unmatched - left_unshared_duplicates,
            "unmatched_right_valid_rows": right_unmatched - right_unshared_duplicates,
        },
        "metadata_fields_disagreeing": {field: 0 for field in ["nClicks"] + [f"ICI{i}" for i in range(1, 10)]},
        "matched_rows_with_metadata_disagreement": 0,
    }
    for row, key in zip(right_rows, right_keys):
        if key not in left_by_key or right_count[key] != 1:
            continue
        result["unique_matches"] += 1
        mismatches = compare(left_by_key[key], row)
        result["metadata_fields_disagreeing"] = {field: result["metadata_fields_disagreeing"][field] + count for field, count in mismatches.items()}
        result["matched_rows_with_metadata_disagreement"] += any(mismatches.values())
    assert result["left_invalid_rows"] + left_unmatched + left_ambiguous + result["unique_matches"] == len(left_rows)
    assert result["right_invalid_rows"] + right_unmatched + right_ambiguous + result["unique_matches"] == len(right_rows)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--s01-dialogues", type=Path, required=True)
    parser.add_argument("--s01-codas", type=Path, required=True)
    parser.add_argument("--s19a-retag", type=Path, required=True)
    args = parser.parse_args()

    dialogues = read_csv(args.s01_dialogues, EXPECTED["s01_dialogues"], ["REC", "TsTo", "nClicks"] + [f"ICI{i}" for i in range(1, 10)])
    codas = read_csv(args.s01_codas, EXPECTED["s01_codas"], ["Date", "codaNUM2018", "nClicks"] + [f"ICI{i}" for i in range(1, 10)])
    retag = read_csv(args.s19a_retag, EXPECTED["s19a_retag"], ["Date", "codaNUM2018", "REC", "TsTo", "nClicks"] + [f"ICI{i}" for i in range(1, 10)])

    # Primary needs distinct date parsers on its two inputs.
    codas_keys = [primary_key(row, "s01") for row in codas]
    retag_keys = [primary_key(row, "s19a") for row in retag]
    left_count, right_count = Counter(k for k in codas_keys if k is not None), Counter(k for k in retag_keys if k is not None)
    primary = {
        "s01_rows": len(codas),
        "s19a_rows": len(retag),
        "s01_invalid_rows": sum(k is None for k in codas_keys),
        "s19a_invalid_rows": sum(k is None for k in retag_keys),
        "s01_ambiguous_rows": sum(k is not None and left_count[k] > 1 for k in codas_keys),
        "s19a_ambiguous_rows": sum(k is not None and right_count[k] > 1 for k in retag_keys),
        "s01_unique_keys": sum(count == 1 for count in left_count.values()),
        "s19a_unique_keys": sum(count == 1 for count in right_count.values()),
        "unique_matches": 0,
        "unmatched_s01_valid_rows": 0,
        "unmatched_s19a_valid_rows": 0,
        "metadata_fields_disagreeing": {field: 0 for field in ["nClicks"] + [f"ICI{i}" for i in range(1, 10)]},
        "matched_rows_with_metadata_disagreement": 0,
    }
    left_by_key = {k: row for k, row in zip(codas_keys, codas) if k is not None and left_count[k] == 1}
    for row, key in zip(retag, retag_keys):
        if key is None or right_count[key] > 1:
            continue
        if left_count[key] != 1:
            if left_count[key] == 0:
                primary["unmatched_s19a_valid_rows"] += 1
            continue
        mismatches = row_metadata_disagreements(left_by_key[key], row)
        primary["unique_matches"] += 1
        primary["metadata_fields_disagreeing"] = {field: primary["metadata_fields_disagreeing"][field] + count for field, count in mismatches.items()}
        primary["matched_rows_with_metadata_disagreement"] += any(mismatches.values())
    primary["unmatched_s01_valid_rows"] = sum(
        count == 1 and right_count[key] == 0 for key, count in left_count.items()
    )

    secondary = unique_join(dialogues, retag, secondary_key, row_metadata_disagreements)
    result = {
        "status": "aggregate-only; catalogue-row correspondence, not sound or animal identity",
        "inputs": {"s01_dialogue_rows": len(dialogues), "s01_coda_rows": len(codas), "s19a_rows": len(retag)},
        "primary_date_and_catalogue_key": primary,
        "secondary_exact_rec_timestamp_key": secondary,
    }
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
