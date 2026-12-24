#!/usr/bin/env python3
"""Independent list/set recount for the S01/S19A row audit."""

import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re


HASHES = {
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "codas": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def read_checked(file_path, expected, columns):
    content = file_path.read_bytes()
    assert hashlib.sha256(content).hexdigest() == expected, f"digest mismatch: {file_path.name}"
    data = list(csv.DictReader(content.decode("utf-8-sig").splitlines()))
    assert data and set(columns).issubset(data[0]), f"schema mismatch: {file_path.name}"
    return data


def date_token(text, s19):
    text = text.strip()
    if s19:
        hit = re.fullmatch(r"(\d{2})-(\d{2}|מרץ|מאי)-(\d{4})", text)
        if hit is None:
            return None
        day_s, mon_s, year_s = hit.groups()
        month = {"מרץ": 3, "מאי": 5}.get(mon_s)
        if month is None:
            month = int(mon_s)
    else:
        hit = re.fullmatch(r"(\d{2})[/-](\d{2})[/-](\d{4})", text)
        if hit is None:
            return None
        day_s, mon_s, year_s = hit.groups()
        month = int(mon_s)
    try:
        return date(int(year_s), month, int(day_s)).isoformat()
    except ValueError:
        return None


def num(text, integer=False):
    try:
        if integer:
            return int(text) if re.fullmatch(r"\d+", text.strip()) else None
        return Decimal(text.strip())
    except (ValueError, InvalidOperation):
        return None


def differs(a, b, field):
    if field == "nClicks":
        x, y = num(a, True), num(b, True)
    else:
        x, y = num(a), num(b)
    return x is None or y is None or x != y


def recount(left, right, left_key, right_key):
    # The right-side index stores all row offsets so duplicate keys remain ambiguous.
    li = {}
    ri = {}
    for idx, row in enumerate(left):
        key = left_key(row)
        if key is not None:
            li.setdefault(key, []).append(idx)
    for idx, row in enumerate(right):
        key = right_key(row)
        if key is not None:
            ri.setdefault(key, []).append(idx)

    left_only = li.keys() - ri.keys()
    right_only = ri.keys() - li.keys()
    shared = li.keys() & ri.keys()
    links = {key for key in shared if len(li[key]) == len(ri[key]) == 1}
    ambiguous = shared - links
    left_repeats = {key for key, ids in li.items() if len(ids) > 1}
    right_repeats = {key for key, ids in ri.items() if len(ids) > 1}
    result = {
        "left_rows": len(left), "right_rows": len(right),
        "left_invalid_rows": len(left) - sum(map(len, li.values())),
        "right_invalid_rows": len(right) - sum(map(len, ri.values())),
        "left_ambiguous_rows": sum(len(li[key]) for key in ambiguous),
        "right_ambiguous_rows": sum(len(ri[key]) for key in ambiguous),
        "left_unique_keys": sum(len(ids) == 1 for ids in li.values()),
        "right_unique_keys": sum(len(ids) == 1 for ids in ri.values()),
        "unique_matches": len(links),
        "unmatched_left_valid_rows": sum(len(li[key]) for key in left_only),
        "unmatched_right_valid_rows": sum(len(ri[key]) for key in right_only),
        "duplicate_key_groups": {
            "left": len(left_repeats), "right": len(right_repeats),
            "shared": len(left_repeats & right_repeats),
        },
        "historical_duplicate_first": {
            "left_ambiguous_rows": sum(len(li[key]) for key in ambiguous | left_repeats),
            "right_ambiguous_rows": sum(len(ri[key]) for key in ambiguous | right_repeats),
            "unmatched_left_valid_rows": len(left_only - left_repeats),
            "unmatched_right_valid_rows": len(right_only - right_repeats),
        },
        "metadata_fields_disagreeing": {field: 0 for field in ["nClicks"] + [f"ICI{i}" for i in range(1, 10)]},
        "matched_rows_with_metadata_disagreement": 0,
    }
    compare_fields = ["nClicks"] + [f"ICI{i}" for i in range(1, 10)]
    for key in links:
        a, b = left[li[key][0]], right[ri[key][0]]
        field_bad = {f: int(differs(a.get(f, ""), b.get(f, ""), f)) for f in compare_fields}
        bad = sum(field_bad.values())
        result["metadata_fields_disagreeing"] = {f: result["metadata_fields_disagreeing"][f] + field_bad[f] for f in compare_fields}
        result["matched_rows_with_metadata_disagreement"] += int(bad > 0)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01-dialogues", type=Path, required=True)
    ap.add_argument("--s01-codas", type=Path, required=True)
    ap.add_argument("--s19a-retag", type=Path, required=True)
    args = ap.parse_args()
    icip = [f"ICI{i}" for i in range(1, 10)]
    dialogue = read_checked(args.s01_dialogues, HASHES["dialogues"], ["REC", "TsTo", "nClicks", *icip])
    codas = read_checked(args.s01_codas, HASHES["codas"], ["Date", "codaNUM2018", "nClicks", *icip])
    retag = read_checked(args.s19a_retag, HASHES["retag"], ["Date", "codaNUM2018", "REC", "TsTo", "nClicks", *icip])

    def cat_key(row, is_s19):
        d = date_token(row.get("Date", ""), is_s19)
        c = num(row.get("codaNUM2018", ""), True)
        return (d, c) if d is not None and c is not None else None

    primary = recount(codas, retag,
                      lambda r: cat_key(r, False),
                      lambda r: cat_key(r, True))
    primary = {
        "s01_rows": primary.pop("left_rows"),
        "s19a_rows": primary.pop("right_rows"),
        "s01_invalid_rows": primary.pop("left_invalid_rows"),
        "s19a_invalid_rows": primary.pop("right_invalid_rows"),
        "s01_ambiguous_rows": primary.pop("left_ambiguous_rows"),
        "s19a_ambiguous_rows": primary.pop("right_ambiguous_rows"),
        "s01_unique_keys": primary.pop("left_unique_keys"),
        "s19a_unique_keys": primary.pop("right_unique_keys"),
        "unique_matches": primary.pop("unique_matches"),
        "unmatched_s01_valid_rows": primary.pop("unmatched_left_valid_rows"),
        "unmatched_s19a_valid_rows": primary.pop("unmatched_right_valid_rows"),
        "metadata_fields_disagreeing": primary.pop("metadata_fields_disagreeing"),
        "matched_rows_with_metadata_disagreement": primary.pop("matched_rows_with_metadata_disagreement"),
    }

    def rec_time(row):
        rec, ts = row.get("REC", "").strip(), row.get("TsTo", "").strip()
        return (rec, ts) if rec and ts else None

    secondary = recount(dialogue, retag, rec_time, rec_time)
    print(json.dumps({
        "status": "aggregate-only; catalogue-row correspondence, not sound or animal identity",
        "inputs": {"s01_dialogue_rows": len(dialogue), "s01_coda_rows": len(codas), "s19a_rows": len(retag)},
        "primary_date_and_catalogue_key": primary,
        "secondary_exact_rec_timestamp_key": secondary,
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
