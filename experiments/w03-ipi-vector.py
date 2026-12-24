#!/usr/bin/env python3
"""Compare exact S19A IPI-vector ties in same-call views and matched decoys."""

from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


EXPECTED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = ("sw091a", "sw091b")
DATE = "01-04-2015"
ICI_TOL_MS = Decimal("2.000")
OFFSET_HALF_WIDTH_MS = Decimal("2.000")
NATIVE_TICKS_PER_MS = Decimal(120)
LATE_LINES = range(2659, 2700)
LATE_WIDE_MS = Decimal("4.000")


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    n: int
    start_ms: Decimal
    gaps_ms: tuple[Decimal, ...]
    fields: dict[str, str]


def dec(value: str) -> Decimal | None:
    try:
        out = Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        return None
    return out if out.is_finite() else None


def read_rows(path: Path) -> tuple[list[Row], dict[str, int]]:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"input checksum mismatch: {digest}")
    rows: list[Row] = []
    counts = {tag: 0 for tag in TAGS}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            tag = r.get("Tag", "").strip()
            if tag not in TAGS or r.get("Date", "").strip() != DATE:
                continue
            n_value = dec(r.get("nClicks", ""))
            start = dec(r.get("TsTo", ""))
            if n_value is None or n_value != n_value.to_integral_value() or not (2 <= int(n_value) <= 40) or start is None:
                continue
            n = int(n_value)
            gaps: list[Decimal] = []
            valid = True
            for k in range(1, n):
                value = dec(r.get(f"ICI{k}", ""))
                if value is None or value <= 0:
                    valid = False
                    break
                gaps.append(value * 1000)
            if not valid:
                continue
            counts[tag] += 1
            rows.append(Row(line, tag, n, start * 1000, tuple(gaps), r))
    return rows, counts


def gap_compatible(a: Row, b: Row) -> bool:
    return a.n == b.n and all(abs(x - y) <= ICI_TOL_MS for x, y in zip(a.gaps_ms, b.gaps_ms))


def candidate_edges(rows: list[Row]) -> list[tuple[Row, Row, Decimal]]:
    left = [r for r in rows if r.tag == TAGS[0]]
    right = [r for r in rows if r.tag == TAGS[1]]
    return [(a, b, b.start_ms - a.start_ms) for a in left for b in right if gap_compatible(a, b)]


def chosen_offset(candidates: list[tuple[Row, Row, Decimal]]) -> tuple[Decimal, int]:
    values = sorted(d for _, _, d in candidates)
    best: tuple[int, Decimal] | None = None
    for center in values:
        lo = bisect.bisect_left(values, center - OFFSET_HALF_WIDTH_MS)
        hi = bisect.bisect_right(values, center + OFFSET_HALF_WIDTH_MS)
        key = (hi - lo, center)
        if best is None or key[0] > best[0] or (key[0] == best[0] and (abs(key[1]), key[1]) < (abs(best[1]), best[1])):
            best = key
    assert best is not None
    center = best[1]
    cluster = sorted(d for d in values if abs(d - center) <= OFFSET_HALF_WIDTH_MS)
    middle = len(cluster) // 2
    offset = cluster[middle] if len(cluster) % 2 else (cluster[middle - 1] + cluster[middle]) / 2
    return offset, len(cluster)


def unique_matches(candidates: list[tuple[Row, Row, Decimal]], offset: Decimal,
                   width: Decimal = OFFSET_HALF_WIDTH_MS) -> tuple[list[tuple[Row, Row]], int, int]:
    edges = [(a, b) for a, b, d in candidates if abs(d - offset) <= width]
    deg_a: dict[int, int] = defaultdict(int)
    deg_b: dict[int, int] = defaultdict(int)
    for a, b in edges:
        deg_a[a.line] += 1
        deg_b[b.line] += 1
    unique = [(a, b) for a, b in edges if deg_a[a.line] == 1 and deg_b[b.line] == 1]
    amb_a = sum(1 for n in deg_a.values() if n > 1)
    amb_b = sum(1 for n in deg_b.values() if n > 1)
    return unique, amb_a, amb_b


def ticks(row: Row, *, sentinel_missing: bool = False) -> tuple[int, ...] | None:
    values: list[int] = []
    for k in range(1, row.n + 1):
        value = dec(row.fields.get(f"IPI{k}", ""))
        if value is None or (sentinel_missing and value == 65535):
            return None
        values.append(int((value * NATIVE_TICKS_PER_MS).to_integral_value(rounding=ROUND_HALF_UP)))
    return tuple(values)


def make_decoys(matches: list[tuple[Row, Row]]) -> list[tuple[Row, Row]]:
    by_n: dict[int, list[tuple[Row, Row]]] = defaultdict(list)
    for edge in matches:
        by_n[edge[0].n].append(edge)
    actual = {(a.line, b.line) for a, b in matches}
    decoys: list[tuple[Row, Row]] = []
    for n in sorted(by_n):
        group = sorted(by_n[n], key=lambda edge: edge[0].start_ms)
        if len(group) < 2:
            continue
        b_rows = sorted((b for _, b in group), key=lambda r: r.start_ms)
        for i, (a, _) in enumerate(group):
            pair = (a, b_rows[(i + 1) % len(b_rows)])
            if (pair[0].line, pair[1].line) not in actual:
                decoys.append(pair)
    return decoys


def show_scores(matches: list[tuple[Row, Row]], decoys: list[tuple[Row, Row]], *,
                sentinel_missing: bool = False) -> None:
    vectors = {row.line: ticks(row, sentinel_missing=sentinel_missing)
               for pair in matches for row in pair}
    actual = {a.line: vectors[a.line] == vectors[b.line] for a, b in matches
              if vectors[a.line] is not None and vectors[b.line] is not None}
    control = {a.line: vectors[a.line] == vectors[b.line] for a, b in decoys
               if vectors[a.line] is not None and vectors[b.line] is not None}
    keys = actual.keys() & control.keys()
    paired = len(keys)
    actual_complete, decoy_complete = len(actual), len(control)
    actual_ties_all, decoy_ties_all = sum(actual.values()), sum(control.values())
    paired_actual_ties = sum(actual[key] for key in keys)
    paired_decoy_ties = sum(control[key] for key in keys)
    discordant = [idx for idx, (a, _) in enumerate(matches, 1)
                  if a.line in keys and actual[a.line] != control[a.line]]
    print(f"complete_same_call_vectors={actual_complete};complete_decoy_vectors={decoy_complete};paired_complete_comparisons={paired}")
    match_counts: dict[int, int] = defaultdict(int)
    for a, _ in matches:
        match_counts[a.n] += 1
    singleton_counts = sorted(n for n, count in match_counts.items() if count == 1)
    print("matches_by_nClicks=" + ",".join(f"{n}:{match_counts[n]}" for n in sorted(match_counts)))
    print("no_decoy_singleton_nClicks=" + ",".join(map(str, singleton_counts)))
    print(f"all_same_call_vector_ties={actual_ties_all}/{actual_complete};all_decoy_vector_ties={decoy_ties_all}/{decoy_complete}")
    print(f"paired_same_call_vector_ties={paired_actual_ties}/{paired};paired_decoy_vector_ties={paired_decoy_ties}/{paired};paired_rate_difference={(paired_actual_ties-paired_decoy_ties)/paired if paired else 'NA'}")
    print("discordant_derived_pair_indices=" + ",".join(map(str, discordant)))


def show_review(candidates: list[tuple[Row, Row, Decimal]], matches: list[tuple[Row, Row]],
                decoys: list[tuple[Row, Row]], offset: Decimal) -> None:
    first_lines = [a.line for a, _ in matches]
    print(f"review_frozen_sw091a_lines={min(first_lines)}..{max(first_lines)};offset_b_minus_a_ms={offset:.4f}")
    sentinel_lines = sorted({r.line for pair in matches for r in pair
                             if any(dec(r.fields.get(f"IPI{k}", "")) == 65535
                                    for k in range(1, r.n + 1))})
    print("review_sentinel_filtered_frozen_bout;source_lines=" + ",".join(map(str, sentinel_lines)))
    show_scores(matches, decoys, sentinel_missing=True)

    late = [edge for edge in candidates if edge[0].line in LATE_LINES]
    late_offset, cluster = chosen_offset(late)
    print(f"review_late_candidate_edges={len(late)};offset_cluster_edges={cluster};"
          f"offset_b_minus_a_ms={late_offset:.4f}")
    for width in (OFFSET_HALF_WIDTH_MS, LATE_WIDE_MS):
        included, amb_a, amb_b = unique_matches(late, late_offset, width)
        controls = make_decoys(included)
        shifts = [b.start_ms - a.start_ms - offset for a, b in included]
        print(f"review_late_width_ms={width};matches={len(included)};decoys={len(controls)};"
              f"ambiguous={amb_a + amb_b};shift_from_frozen_ms={min(shifts):.4f}..{max(shifts):.4f}")
        show_scores(included, controls, sentinel_missing=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--retag", required=True, type=Path)
    parser.add_argument("--review", action="store_true", help="add the two post-score bout checks")
    args = parser.parse_args()
    rows, tag_counts = read_rows(args.retag)
    candidates = candidate_edges(rows)
    if not candidates:
        raise SystemExit("no ICI/time candidate edges")
    offset, cluster_n = chosen_offset(candidates)
    matches, ambiguous_a, ambiguous_b = unique_matches(candidates, offset)
    decoys = make_decoys(matches)
    print(f"input_sha256={EXPECTED_SHA256}")
    print(f"scope=2015-04-01 (source Date=01-04-2015);tags={TAGS[0]},{TAGS[1]};valid_ici_rows={tag_counts[TAGS[0]]},{tag_counts[TAGS[1]]}")
    print(f"ici_candidate_edges={len(candidates)};offset_cluster_edges={cluster_n};reciprocal_unique_matches={len(matches)}")
    print(f"ambiguous_rows_A={ambiguous_a};ambiguous_rows_B={ambiguous_b};decoys={len(decoys)}")
    show_scores(matches, decoys)
    if args.review:
        show_review(candidates, matches, decoys, offset)


if __name__ == "__main__":
    main()
