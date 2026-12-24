"""Run the paired Pacific catalogue audit and optionally save local mismatch locators."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import random
import re
from statistics import fmean, quantiles

HASHES = (
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
)
MISSING = {"", "NA", "#N/A"}
Key = tuple[date, str]


@dataclass(frozen=True)
class Row:
    key: Key
    rank: int
    line: int
    place: str
    group: str
    gaps: tuple[Decimal, ...]
    kind: str

    @property
    def parent(self):
        return self.key[0], self.place, self.group


def load(path, source):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[source]:
        raise SystemExit(f"Unexpected SHA-256 for input {source + 1}")
    date_pattern, date_format, id_field, place_field = (
        (r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d", "coda_number", "loc"),
        (r"\d{1,2}/\d{1,2}/\d{4}", "%m/%d/%Y", "codanum", "recloc"),
    )[source]
    keys, eligible, counts = Counter(), {}, Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise SystemExit("Missing CSV header")
        for rank, raw in enumerate(reader, 1):
            field = {key: value.strip() for key, value in raw.items()}
            counts["rows"] += 1
            date_text = field["date"]
            try:
                if not re.fullmatch(date_pattern, date_text):
                    raise ValueError
                day = datetime.strptime(date_text, date_format).date()
                if day.year != int(field["year"]):
                    raise ValueError
            except ValueError:
                counts["invalid_date_or_year"] += 1
                continue
            if not field[id_field]:
                counts["blank_id"] += 1
                continue
            key = day, field[id_field]
            keys[key] += 1
            place, group = field[place_field], field["grpvar"]
            if place in MISSING or group in MISSING:
                counts["missing_place_or_group"] += 1
                continue
            count = int(field["nclicks"])
            if not 5 <= count <= 9:
                counts["outside_click_counts"] += 1
                continue
            try:
                gaps = tuple(Decimal(field[f"ICI{i}"]) for i in range(1, count))
                if not all(gap.is_finite() and gap > 0 for gap in gaps):
                    raise InvalidOperation
            except InvalidOperation:
                counts["invalid_gaps"] += 1
                continue
            eligible[key] = Row(key, rank, reader.line_num, place, group, gaps, field.get("coda_type", ""))
    counts["repeated_keys"] = sum(count > 1 for count in keys.values())
    eligible = {key: row for key, row in eligible.items() if keys[key] == 1}
    counts["eligible_unique_rows"] = len(eligible)
    return eligible, keys, dict(counts)


def predecessors(rows):
    ordered = sorted(rows, key=lambda row: row.rank)
    return dict(zip((row.key for row in ordered), [None, *ordered[:-1]]))


def linked_blocks(pacific, idcall, idcall_keys, tolerance):
    blocks, groups, excluded = defaultdict(list), defaultdict(set), Counter()
    for key, row in pacific.items():
        other = idcall.get(key)
        if other is None:
            excluded["key_missing" if key not in idcall_keys else "key_rejected"] += 1
        elif row.place != other.place or len(row.gaps) != len(other.gaps):
            excluded["place_or_count_disagrees"] += 1
        elif any(abs(a - b) > tolerance for a, b in zip(row.gaps, other.gaps)):
            excluded["gaps_disagree"] += 1
        else:
            blocks[(*row.parent, other.group)].append((row, other))
            groups[row.parent].add(other.group)
    retained = {block: pairs for block, pairs in blocks.items() if len(pairs) >= 10}
    excluded["pairs_in_short_blocks"] = sum(len(pairs) for block, pairs in blocks.items() if block not in retained)
    excluded["short_blocks"] = len(blocks) - len(retained)
    return retained, groups, dict(excluded)


def summarize(by_date):
    rates = [record["order_changes"] / record["anchors"] for record in by_date.values()]
    nr = len(rates)
    outside = [
        record["order_changes"] / record["anchors"]
        for record in by_date.values()
        if "GAL" not in record["places"]
    ]
    rng = random.Random(77)
    if nr:
        draws = [fmean(rng.choices(rates, k=nr)) for _ in range(10000)]
        percentiles = quantiles(draws, n=1000, method="inclusive")
        band = [percentiles[24], percentiles[974]]
    else:
        band = None
    omit_one = [fmean(rates[:i] + rates[i + 1:]) for i in range(nr)] if nr > 1 else []
    outside_mean = fmean(outside) if outside else None
    verdict = "inconclusive"
    if nr >= 20 and len(outside) >= 5:
        if min(band[0], min(omit_one), outside_mean) > 0.05:
            verdict = "material reordering"
        elif max(band[1], max(omit_one), outside_mean) < 0.05:
            verdict = "bounded below 5%"
    return {
        "dates": nr,
        "dates_outside_gal": len(outside),
        "date_mean": fmean(rates) if nr else None,
        "bootstrap_95": band,
        "omit_one_range": [min(omit_one), max(omit_one)] if omit_one else None,
        "without_gal": outside_mean,
        "verdict": verdict,
    }


def score(pacific, idcall, idcall_keys, tolerance):
    blocks, groups, excluded = linked_blocks(pacific, idcall, idcall_keys, tolerance)
    full_groups = defaultdict(list)
    for row in pacific.values():
        full_groups[row.parent].append(row)
    full = {group: predecessors(rows) for group, rows in full_groups.items()}
    day_counts, places, misses = defaultdict(Counter), defaultdict(set), []
    for (day, place, group, _), pairs in sorted(blocks.items()):
        before = predecessors([left for left, _ in pairs])
        after = predecessors([right for _, right in pairs])
        omission_eligible = len(groups[day, place, group]) == 1
        place_set = places[day.isoformat()]
        place_set.add(place)
        counts = day_counts[day.isoformat()]
        for left, right in pairs:
            prior = before[left.key]
            if prior is None:
                continue
            other_prior = after[right.key]
            reordered = other_prior is None or other_prior.key != prior.key
            counts["anchors"] += 1
            counts["order_changes"] += reordered
            earlier = full[left.parent][left.key]
            removed = omission_eligible and earlier.key != prior.key
            if omission_eligible:
                counts["omission_anchors"] += 1
                counts["order_changes_on_omission_anchors"] += reordered
                counts["omission_changes"] += removed
                if removed:
                    if earlier.key in idcall_keys:
                        counts["omission_rejected"] += 1
                    else:
                        counts["omission_unmatched"] += 1
                    counts["both_changes"] += reordered
                    counts["offsetting_changes"] += other_prior is not None and earlier.key == other_prior.key
            if reordered:
                if other_prior is None:
                    counts["order_missing_predecessor"] += 1
                else:
                    other_type = pacific[other_prior.key].kind
                    if prior.kind in MISSING or other_type in MISSING:
                        counts["order_missing_types"] += 1
                    elif prior.kind != other_type:
                        counts["order_different_types"] += 1
                    else:
                        counts["order_same_type"] += 1
            if reordered or removed:
                misses.append((
                    left.line, right.line, earlier.line, prior.line,
                    other_prior.line if other_prior else "", reordered, removed,
                ))
    fields = (
        "anchors", "order_changes", "omission_anchors", "order_changes_on_omission_anchors",
        "omission_changes", "omission_unmatched", "omission_rejected", "both_changes",
        "offsetting_changes", "order_missing_predecessor", "order_missing_types",
        "order_different_types", "order_same_type",
    )
    by_date = {
        day: {
            **{field: counts[field] for field in fields},
            "places": sorted(places[day]),
            "order_rate": counts["order_changes"] / counts["anchors"],
        }
        for day, counts in sorted(day_counts.items())
    }
    totals = {field: sum(counts[field] for counts in by_date.values()) for field in fields}
    if totals["anchors"]:
        totals["order_pooled"] = totals["order_changes"] / totals["anchors"]
    omission_dates = [counts for counts in by_date.values() if counts["omission_anchors"]]
    if omission_dates:
        for field in ("omission_changes", "order_changes_on_omission_anchors"):
            totals[f"{field}_date_mean"] = fmean(
                counts[field] / counts["omission_anchors"] for counts in omission_dates
            )
    return {
        "blocks": len(blocks),
        "pairs": sum(map(len, blocks.values())),
        "link_exclusions": excluded,
        "totals": totals,
        "summary": summarize(by_date),
        "by_date": by_date,
    }, misses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s02", type=Path)
    parser.add_argument("s19", type=Path)
    parser.add_argument("--mismatches", type=Path, help="write original row locators to a new local CSV")
    args = parser.parse_args()
    pacific, _, source_a = load(args.s02, 0)
    idcall, keys, source_b = load(args.s19, 1)
    primary, misses = score(pacific, idcall, keys, Decimal("0.00101"))
    sensitivity, _ = score(pacific, idcall, keys, Decimal("0.00050"))
    print(json.dumps({"inputs": [source_a, source_b], "primary": primary, "sensitivity": sensitivity}, indent=2))
    if args.mismatches is not None:
        with args.mismatches.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow((
                "s02_anchor_line", "s19_anchor_line", "s02_full_predecessor_line",
                "s02_shared_predecessor_line", "s19_shared_predecessor_line", "order_change", "omission_change",
            ))
            writer.writerows(misses)


if __name__ == "__main__":
    main()
