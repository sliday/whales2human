#!/usr/bin/env python3
"""Score peak-summary availability in the pinned S03 CSV."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
import hashlib
import io
from itertools import pairwise
import json
import math
from pathlib import Path
import re

SHA256 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
KINDS = ("mean", "meandist", "meandiff")
GAPS = tuple(f"ICI{k}" for k in range(1, 26))
FIELDS = tuple(f"{kind}_pk{rank}" for rank in (1, 2) for kind in KINDS)


def rows(path, misses):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("S03 SHA-256 mismatch")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    seen = set()
    for line, raw_row in enumerate(reader, 2):
        row = {key: value.strip() for key, value in raw_row.items()}
        day, ident = row["date"], row["codanum"]
        if not re.fullmatch(r"[0-9]{8}", day) or not ident or (day, ident) in seen:
            raise ValueError(f"Invalid or repeated date/coda key on line {line}")
        date.fromisoformat(day)
        seen.add((day, ident))
        marks = row["autovpkcodastr"]
        length = len(marks)
        reason = None
        if not re.fullmatch(r"[ai]{2,26}", marks):
            reason = "invalid string"
        else:
            try:
                positive = all(math.isfinite(float(row[key])) and float(row[key]) > 0
                               for key in GAPS[:length - 1])
            except ValueError:
                positive = False
            if not positive:
                reason = "invalid gap prefix"
            elif any(row[key] for key in GAPS[length - 1:]):
                reason = "nonblank gap suffix"
        if reason:
            misses.append((line, day, ident, reason))
            continue
        available = {key: bool(row[key]) and math.isfinite(float(row[key])) for key in FIELDS}
        yield line, day, ident, marks, available


def group(marks):
    if len(set(marks)) == 1:
        return "all-" + marks[0]
    if "ii" in marks:
        return "mixed adjacent ii"
    if marks.count("i") == 1:
        return "mixed one i"
    return "mixed separated i"


def rate_summary(by_day):
    gains = [(errors["rival"] - errors["gate"]) / Fraction(n) for n, errors in by_day]
    omitted = [(sum(gains) - value) / (len(gains) - 1) for value in gains] if len(gains) > 1 else []
    return {
        "pooled_rival_minus_gate": float(sum(e["rival"] - e["gate"] for _, e in by_day)
                                         / Fraction(sum(n for n, _ in by_day))),
        "equal_date_gate": float(sum(e["gate"] / Fraction(n) for n, e in by_day) / len(gains)),
        "equal_date_rival": float(sum(e["rival"] / Fraction(n) for n, e in by_day) / len(gains)),
        "equal_date_rival_minus_gate": float(sum(gains) / len(gains)),
        "omit_one_date_range": list(map(float, (min(omitted), max(omitted)))) if omitted else [],
    }


def audit(path, misses):
    tables = defaultdict(Counter)
    groups = defaultdict(Counter)
    panel_errors = defaultdict(Counter)
    date_counts = defaultdict(Counter)
    retention = defaultdict(Counter)
    day_errors = defaultdict(Counter)

    for line, day, ident, marks, available in rows(path, misses["exclusions"]):
        panel = group(marks)
        switches = sum(left != right for left, right in pairwise(marks))
        counts = date_counts[day]
        counts["codas"] += 1
        counts[panel] += 1
        groups[panel]["codas"] += 1
        for key, finite in available.items():
            groups[panel][key] += finite

        for name, keep in (
            ("all eligible", True),
            ("rank one", all(available[key] for key in FIELDS[:3])),
            ("both rank-two summaries", all(available[key] for key in FIELDS[4:])),
            ("all six fields", all(available.values())),
        ):
            retention[name]["codas"] += keep
            retention[name]["mixed codas"] += keep and switches > 0
            retention[name]["unlike pairs"] += switches if keep else 0

        rules = [(key, "always", True, "") for key in FIELDS[:3]]
        for polarity in "ia":
            n = marks.count(polarity)
            identical = n == len(marks)
            rules.extend([
                ("mean_pk2", "any", n >= 1, polarity),
                ("meandist_pk2", "gate", identical, polarity),
                ("meandiff_pk2", "gate", identical, polarity),
                ("meandist_pk2", "rival", n >= 2, polarity),
                ("meandiff_pk2", "rival", polarity * 2 in marks, polarity),
            ])
        for key, rule, predicted, polarity in rules:
            label = " ".join(filter(None, (key, polarity, rule)))
            observed = available[key]
            tables[label][f"observed {int(observed)} predicted {int(predicted)}"] += 1
            if observed != predicted:
                panel_errors[panel][label] += 1
                misses["prediction misses"].append((line, day, ident, label, observed, predicted))
                if polarity == "i" and rule in {"gate", "rival"}:
                    day_errors[day, key][rule] += 1

    witnesses = {day: counts["mixed adjacent ii"] for day, counts in date_counts.items()}
    largest = max(witnesses.values())
    total = sum(witnesses.values())
    positive_days = sum(n > 0 for n in witnesses.values())
    primary = {
        key: rate_summary([(counts["codas"], day_errors[day, key])
                           for day, counts in date_counts.items()]) for key in FIELDS[4:]
    }
    for day, counts in date_counts.items():
        for key in primary:
            for rule in ("gate", "rival"):
                counts[f"{key} {rule} errors"] = day_errors[day, key][rule]
    return {
        "exclusions": len(misses["exclusions"]),
        "tables": tables,
        "groups": groups,
        "panel_errors": panel_errors,
        "dates": date_counts,
        "retention": retention,
        "date_rates": primary,
        "witnesses": {
            "codas": total, "dates": positive_days,
            "largest_dates": sorted(day for day, n in witnesses.items() if n == largest),
            "largest_count": largest,
            "codas_after_omission": total - largest,
            "dates_after_omission": positive_days - (largest > 0),
            "floor_passed": total >= 20 and positive_days >= 5,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--private-misses", type=Path,
                        help="Optional nonpublished output for rowwise misses")
    args = parser.parse_args()
    misses = defaultdict(list)
    result = audit(args.input, misses)
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.private_misses:
        with args.private_misses.open("x", encoding="utf-8", newline="\n") as output:
            json.dump(misses, output)


if __name__ == "__main__":
    main()
