#!/usr/bin/env python3
"""Aggregate S19A within-record density versus catalogue-label disagreement."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import random
import statistics
import unicodedata
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HEB = {"ינואר":"01","פברואר":"02","מרץ":"03","אפריל":"04","מאי":"05","יוני":"06","יולי":"07","אוגוסט":"08","ספטמבר":"09","אוקטובר":"10","נובמבר":"11","דצמבר":"12"}
UNCLASSIFIED = {"", "noise", "-noise", "i", "na", "#n/a"}


def date_key(raw: str) -> str:
    s = (raw or "").strip()
    for heb, month in HEB.items():
        s = s.replace(heb, month)
    parts = s.split("-")
    if len(parts) == 3 and len(parts[0]) <= 2 and len(parts[2]) == 4:
        s = f"{parts[2]}-{int(parts[1]):02d}-{int(parts[0]):02d}"
    return dt.date.fromisoformat(s).isoformat()


def number(raw: str) -> float | None:
    try:
        x = float((raw or "").strip())
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def label(raw: str) -> str | None:
    s = unicodedata.normalize("NFC", (raw or "").strip()).lower()
    return None if s in UNCLASSIFIED else s


def density(times: list[float]) -> list[int]:
    order = sorted(enumerate(times), key=lambda z: (z[1], z[0]))
    out = [0] * len(times)
    left = right = 0
    for pos, (idx, t) in enumerate(order):
        while left < len(order) and order[left][1] < t - 60.0:
            left += 1
        right = max(right, pos)
        while right + 1 < len(order) and order[right + 1][1] <= t + 60.0:
            right += 1
        out[idx] = right - left
    return out


def percentile(values: list[float], p: float) -> float:
    xs = sorted(values)
    q = (len(xs) - 1) * p
    lo = math.floor(q)
    hi = math.ceil(q)
    return xs[lo] + (xs[hi] - xs[lo]) * (q - lo)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--retagged", required=True, type=Path)
    args = ap.parse_args()
    digest = hashlib.sha256(args.retagged.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA:
        raise SystemExit(f"input SHA mismatch: {digest}")

    records: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    n_all = n_bad_time = n_bad_labels = 0
    with args.retagged.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            n_all += 1
            try:
                day = date_key(row.get("Date", ""))
            except (ValueError, TypeError):
                n_bad_time += 1
                continue
            tag = (row.get("Tag") or "").strip()
            rec = (row.get("REC") or "").strip()
            t = number(row.get("TsTo", ""))
            nc_f = number(row.get("nClicks", ""))
            if not tag or not rec or t is None:
                n_bad_time += 1
                continue
            nc = int(nc_f) if nc_f is not None and nc_f.is_integer() and nc_f >= 2 else None
            a = label(row.get("guy_coda_type", ""))
            b = label(row.get("decision_tree_coda_type", ""))
            if nc is None or a is None or b is None:
                n_bad_labels += 1
            records[(tag, day, rec)].append({"t": t, "nc": nc, "a": a, "b": b})

    cells: dict[tuple, list[int]] = defaultdict(lambda: [0, 0, 0, 0])
    n_timed = n_usable = zero_span_rows = 0
    for rk, rows in records.items():
        times = [r["t"] for r in rows]
        dens = density(times)
        mid = statistics.median(dens)
        mn, mx = min(times), max(times)
        if mx == mn:
            zero_span_rows += len(rows)
            continue
        for r, d in zip(rows, dens):
            n_timed += 1
            if r["nc"] is None or r["a"] is None or r["b"] is None:
                continue
            n_usable += 1
            side = 1 if d > mid else 0
            dec = min(9, int(10 * (r["t"] - mn) / (mx - mn)))
            c = cells[(rk, r["a"], r["nc"], dec)]
            c[2 * side] += int(r["a"] != r["b"])
            c[2 * side + 1] += 1

    by_record: dict[tuple, list[float]] = defaultdict(list)
    for (rk, _form, _nc, _dec), (lo_bad, lo_n, hi_bad, hi_n) in cells.items():
        if hi_n and lo_n:
            by_record[rk].append(hi_bad / hi_n - lo_bad / lo_n)
    per_date_records: dict[str, list[float]] = defaultdict(list)
    for (_tag, day, _rec), diffs in by_record.items():
        if diffs:
            per_date_records[day].append(statistics.mean(diffs))
    per_date = {day: statistics.mean(v) for day, v in per_date_records.items()}
    dates = sorted(per_date)
    date_values = [per_date[d] for d in dates]
    estimate = statistics.mean(date_values) if date_values else None
    rng = random.Random(62023)
    boot = [statistics.mean(rng.choices(date_values, k=len(date_values))) for _ in range(9999)] if date_values else []
    loo = [statistics.mean(v for d, v in per_date.items() if d != omit) for omit in dates if len(dates) > 1]
    matched = [c for c in cells.values() if c[1] and c[3]]
    matched_cells = len(matched)
    matched_rows = sum(c[1] + c[3] for c in matched)
    out = {
        "input_sha256": digest,
        "rows_total": n_all,
        "rows_timed": n_timed,
        "rows_usable": n_usable,
        "rows_excluded_or_unusable": n_all - n_usable,
        "rows_missing_unclassified_or_short": n_bad_labels,
        "rows_excluded_for_zero_span_records": zero_span_rows,
        "records_total": len(records),
        "matched_cells": matched_cells,
        "zero_contrast_cells": sum(c[2] * c[1] == c[0] * c[3] for c in matched),
        "matched_rows": matched_rows,
        "low_density_discordant_rows": sum(c[0] for c in matched),
        "low_density_matched_rows": sum(c[1] for c in matched),
        "high_density_discordant_rows": sum(c[2] for c in matched),
        "high_density_matched_rows": sum(c[3] for c in matched),
        "matched_records": len(by_record),
        "contributing_dates": len(dates),
        "zero_contrast_dates": sum(v == 0.0 for v in date_values),
        "date_weighted_high_minus_low_disagreement": estimate,
        "bootstrap_95_percentile_interval": [percentile(boot, .025), percentile(boot, .975)] if boot else None,
        "leave_one_date_out_range": [min(loo), max(loo)] if loo else None,
        "ordered_date_group_contrasts": [{"date_group": f"D{i+1:02d}", "difference": round(per_date[d], 12)} for i, d in enumerate(dates)],
        "criterion": "supported" if len(dates) >= 5 and estimate is not None and estimate > 0 and boot and percentile(boot, .025) > 0 and loo and min(loo) > 0 else ("inconclusive" if len(dates) < 5 else "not_met"),
    }
    print(json.dumps(out, sort_keys=True, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
