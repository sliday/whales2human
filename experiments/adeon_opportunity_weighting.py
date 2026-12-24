#!/usr/bin/env python3
"""Summarize T-1435 date contrasts with pair-opportunity weights."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path


EXPECTED_TABLE_SHA256 = "7f9640dfe1be185e446b1e8dd88abe1059573a7122765c05d16283804769853f"
EXPECTED_PLAN_SHA256 = "0ab69c401b93a9565ab2baa4d066f126997e27613b0cada6ea73e7e818fc10b4"
ROUND_HALF = Decimal("0.00005")
MIN_EFFECT = Decimal("0.050")
MATERIAL_SHIFT = Decimal("0.050")


def table_rows(path: Path) -> tuple[list[tuple[str, int, Decimal]], int]:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_TABLE_SHA256:
        raise SystemExit(f"table SHA-256 mismatch: {digest}")
    lines = raw.decode("utf-8").splitlines()
    header_index = next(i for i, line in enumerate(lines) if "| Date (UTC) |" in line)
    header = [cell.strip().replace("`", "") for cell in lines[header_index].split("|")[1:-1]]
    pair_index = header.index("Pairs (Same / Diff)")
    delta_index = header.index("ΔBER_AMP")
    rows: list[tuple[str, int, Decimal]] = []
    excluded = 0
    for line in lines[header_index + 2 :]:
        cells = [cell.strip().replace("`", "") for cell in line.split("|")[1:-1]]
        if not cells or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", cells[0]):
            if "Scored `16` d totals" in line:
                break
            continue
        pair = re.fullmatch(r"([\d,]+) \(([\d,]+)/([\d,]+)\)", cells[pair_index])
        if cells[pair_index] == "0":
            excluded += 1
            continue
        if pair is None:
            raise SystemExit(f"cannot parse pair counts for {cells[0]}")
        total_pairs, same, different = (
            int(value.replace(",", "")) for value in pair.groups()
        )
        if same + different != total_pairs:
            raise SystemExit(f"same/different pair counts do not sum for {cells[0]}")
        if same == 0 or different == 0:
            excluded += 1
            continue
        count = same + different
        delta = Decimal(cells[delta_index])
        rows.append((cells[0], count, delta))
    if len(rows) != 16 or excluded != 10 or sum(row[1] for row in rows) != 490590:
        raise SystemExit(f"row accounting mismatch: scored={len(rows)} excluded={excluded}")
    return rows, excluded


def summarize(rows: list[tuple[str, int, Decimal]]) -> dict[str, object]:
    total = sum(n for _, n, _ in rows)
    weighted = sum(Decimal(n) * delta for _, n, delta in rows) / Decimal(total)
    equal = sum((delta for _, _, delta in rows), Decimal(0)) / Decimal(len(rows))
    weights = [(date, Decimal(n) / Decimal(total)) for date, n, _ in rows]
    hhi = sum((weight * weight for _, weight in weights), Decimal(0))
    largest_date, largest_weight = max(weights, key=lambda item: item[1])
    leave_one_out = []
    for date, n, delta in rows:
        loo = (sum(Decimal(count) * contrast for d, count, contrast in rows if d != date)
               / Decimal(total - n))
        leave_one_out.append((date, loo))
    weighted_low = weighted - ROUND_HALF
    weighted_high = weighted + ROUND_HALF
    difference = weighted - equal
    difference_low = difference - 2 * ROUND_HALF
    difference_high = difference + 2 * ROUND_HALF
    loo_low = min(value for _, value in leave_one_out) - ROUND_HALF
    loo_high = max(value for _, value in leave_one_out) + ROUND_HALF
    robust = weighted_low >= MIN_EFFECT and loo_low >= MIN_EFFECT
    material = (difference_low >= MATERIAL_SHIFT or difference_high <= -MATERIAL_SHIFT)
    if robust:
        label = "opportunity-weight robust at the minimum-strength gate"
    elif weighted_high < MIN_EFFECT or material:
        label = "aggregation-sensitive"
    else:
        label = "sensitivity unresolved"
    return {
        "scored_dates": len(rows), "excluded_zero_overlap_dates": 10,
        "eligible_pairs": total,
        "equal_date_mean_of_published_date_contrasts": str(equal),
        "opportunity_weighted_mean_of_date_contrasts": str(weighted),
        "opportunity_weighted_rounding_interval": [str(weighted_low), str(weighted_high)],
        "weighted_minus_equal_date": str(difference),
        "difference_rounding_interval": [str(difference_low), str(difference_high)],
        "max_pair_weight_date": largest_date,
        "max_pair_weight_share": str(largest_weight),
        "effective_date_count_1_over_sum_w2": str(Decimal(1) / hhi),
        "leave_one_date_out_min_date": min(leave_one_out, key=lambda item: item[1])[0],
        "leave_one_date_out_min": str(min(value for _, value in leave_one_out)),
        "leave_one_date_out_max_date": max(leave_one_out, key=lambda item: item[1])[0],
        "leave_one_date_out_max": str(max(value for _, value in leave_one_out)),
        "leave_one_date_out_rounding_envelope": [str(loo_low), str(loo_high)],
        "decision": label,
        "date_rows": [
            {"date": date, "pairs": n, "published_delta": str(delta),
             "normalized_weight": str(Decimal(n) / Decimal(total))}
            for date, n, delta in rows
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--table", type=Path, default=Path("theories/current/adeon-click-attribution.md"))
    parser.add_argument("--plan", type=Path, default=Path("experiments/adeon-opportunity-weighting-plan.md"))
    args = parser.parse_args()
    plan_hash = hashlib.sha256(args.plan.read_bytes()).hexdigest()
    if plan_hash != EXPECTED_PLAN_SHA256:
        raise SystemExit(f"plan SHA-256 mismatch: {plan_hash}")
    rows, _ = table_rows(args.table)
    print(json.dumps(summarize(rows), indent=2))


if __name__ == "__main__":
    main()
