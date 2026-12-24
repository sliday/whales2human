#!/usr/bin/env python3
"""Independent standard-library recount for the T-1987 vector-tie audit."""

from __future__ import annotations

import argparse
import csv
import hashlib
from statistics import median
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = ("sw091a", "sw091b")
DAY = "01-04-2015"
TOL = Decimal("2.000")


def number(raw: str) -> Decimal | None:
    if raw is None or not raw.strip():
        return None
    try:
        x = Decimal(raw.strip())
    except InvalidOperation:
        return None
    return x if x.is_finite() else None


def load(path: Path) -> tuple[list[dict], dict[str, int]]:
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("pinned S19A SHA mismatch")
    out: list[dict] = []
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        for line_no, row in enumerate(reader, 2):
            tag = row.get("Tag", "").strip()
            if tag not in TAGS or row.get("Date", "").strip() != DAY:
                continue
            size = number(row.get("nClicks", ""))
            start = number(row.get("TsTo", ""))
            if size is None or size != size.to_integral_value() or size < 2 or size > 40 or start is None:
                continue
            n = int(size)
            gaps = []
            for pos in range(1, n):
                gap = number(row.get(f"ICI{pos}", ""))
                if gap is None or gap <= 0:
                    break
                gaps.append(1000 * gap)
            if len(gaps) != n - 1:
                continue
            counts[tag] += 1
            out.append({"line": line_no, "tag": tag, "n": n, "start": 1000 * start, "gaps": gaps, "row": row})
    return out, dict(counts)


def equal_gaps(a: dict, b: dict) -> bool:
    if a["n"] != b["n"]:
        return False
    return all(abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"]))


def all_edges(rows: list[dict]) -> list[tuple[dict, dict, Decimal]]:
    a_rows = [r for r in rows if r["tag"] == TAGS[0]]
    b_rows = [r for r in rows if r["tag"] == TAGS[1]]
    edge_data = []
    for a in a_rows:
        for b in b_rows:
            if equal_gaps(a, b):
                edge_data.append((a, b, b["start"] - a["start"]))
    return edge_data


def offset_for(edge_data: list[tuple[dict, dict, Decimal]]) -> tuple[Decimal, int]:
    deltas = [edge[2] for edge in edge_data]
    if not deltas:
        raise SystemExit("no candidate ICI/time edges")
    # Search each observed offset as the interval anchor, then apply the frozen tie break.
    scored = []
    for center in set(deltas):
        n_inside = sum(abs(d - center) <= TOL for d in deltas)
        scored.append((n_inside, abs(center), center))
    _, _, anchor = min(scored, key=lambda q: (-q[0], q[1], q[2]))
    cluster = sorted(d for d in deltas if abs(d - anchor) <= TOL)
    return median(cluster), len(cluster)


def pair_views(edge_data: list[tuple[dict, dict, Decimal]], offset: Decimal,
               window: Decimal = TOL) -> tuple[list[tuple[dict, dict]], int]:
    kept = [(a, b) for a, b, d in edge_data if abs(d - offset) <= window]
    by_a = Counter(a["line"] for a, _ in kept)
    by_b = Counter(b["line"] for _, b in kept)
    unique = [(a, b) for a, b in kept if by_a[a["line"]] == 1 and by_b[b["line"]] == 1]
    ambiguous_left = sum(value > 1 for value in by_a.values())
    ambiguous_right = sum(value > 1 for value in by_b.values())
    return unique, ambiguous_left + ambiguous_right


def integer_vector(row: dict, sentinel_missing: bool) -> tuple[int, ...] | None:
    vector = []
    for pos in range(1, row["n"] + 1):
        val = number(row["row"].get(f"IPI{pos}", ""))
        if val is None or (sentinel_missing and val == Decimal(65535)):
            return None
        vector.append(int((val * 120).to_integral_value(rounding=ROUND_HALF_UP)))
    return tuple(vector)


def evaluate(matches: list[tuple[dict, dict]], sentinel_missing: bool = False) -> tuple[int, int, int, int, int, int, int, int, list[int], list[int]]:
    groups: dict[int, list[tuple[dict, dict]]] = defaultdict(list)
    for edge in matches:
        groups[edge[0]["n"]].append(edge)
    decoy_edges = []
    true_ids = {(a["line"], b["line"]) for a, b in matches}
    for n, values in groups.items():
        ordered_a = sorted(values, key=lambda e: e[0]["start"])
        ordered_b = sorted((b for _, b in values), key=lambda e: e["start"])
        if len(values) < 2:
            continue
        for j, (a, _) in enumerate(ordered_a):
            b = ordered_b[(j + 1) % len(ordered_b)]
            if (a["line"], b["line"]) not in true_ids:
                decoy_edges.append((a, b))
    vectors = {r["line"]: integer_vector(r, sentinel_missing) for pair in matches for r in pair}
    full_same = sum(all(vectors[r["line"]] is not None for r in pair) for pair in matches)
    full_decoy = sum(all(vectors[r["line"]] is not None for r in pair) for pair in decoy_edges)
    decoys = {a["line"]: b for a, b in decoy_edges}
    same_ties_all = decoy_ties_all = same_ties_paired = decoy_ties_paired = eligible = 0
    for a, b in matches:
        x, y = vectors[a["line"]], vectors[b["line"]]
        if x is not None and y is not None:
            same_ties_all += x == y
    for a, b in decoy_edges:
        x, y = vectors[a["line"]], vectors[b["line"]]
        if x is not None and y is not None:
            decoy_ties_all += x == y
    discordant = []
    for index, (a, b) in enumerate(matches, 1):
        d = decoys.get(a["line"])
        x, y = vectors[a["line"]], vectors[b["line"]]
        z = vectors[d["line"]] if d is not None else None
        if x is None or y is None or z is None:
            continue
        eligible += 1
        same = (x == y)
        decoy = (x == z)
        same_ties_paired += same
        decoy_ties_paired += decoy
        if same != decoy:
            discordant.append(index)
    singletons = sorted(n for n, values in groups.items() if len(values) == 1)
    return len(decoy_edges), full_same, full_decoy, eligible, same_ties_all, decoy_ties_all, same_ties_paired, decoy_ties_paired, singletons, discordant


def print_scores(matches: list[tuple[dict, dict]], result: tuple) -> None:
    _, full_same, full_decoy, eligible, same_all, decoy_all, same_paired, decoy_paired, singletons, discordant = result
    print(f"complete_same_call_vectors={full_same};complete_decoy_vectors={full_decoy};paired_complete_comparisons={eligible}")
    n_click_counts = Counter(a["n"] for a, _ in matches)
    print("matches_by_nClicks=" + ",".join(f"{n}:{n_click_counts[n]}" for n in sorted(n_click_counts)))
    print("no_decoy_singleton_nClicks=" + ",".join(map(str, singletons)))
    print(f"all_same_call_vector_ties={same_all}/{full_same};all_decoy_vector_ties={decoy_all}/{full_decoy}")
    print(f"paired_same_call_vector_ties={same_paired}/{eligible};paired_decoy_vector_ties={decoy_paired}/{eligible};paired_rate_difference={(same_paired-decoy_paired)/eligible if eligible else 'NA'}")
    print("discordant_derived_pair_indices=" + ",".join(map(str, discordant)))


def review(edges: list[tuple[dict, dict, Decimal]], matches: list[tuple[dict, dict]],
           offset: Decimal) -> None:
    start, end = min(a["line"] for a, _ in matches), max(a["line"] for a, _ in matches)
    print(f"review_frozen_sw091a_lines={start}..{end};offset_b_minus_a_ms={offset:.4f}")
    sentinels = sorted({r["line"] for pair in matches for r in pair if any(
        number(r["row"].get(f"IPI{k}", "")) == Decimal(65535) for k in range(1, r["n"] + 1))})
    print("review_sentinel_filtered_frozen_bout;source_lines=" + ",".join(map(str, sentinels)))
    print_scores(matches, evaluate(matches, True))

    later = [edge for edge in edges if 2659 <= edge[0]["line"] <= 2699]
    center, cluster = offset_for(later)
    print(f"review_late_candidate_edges={len(later)};offset_cluster_edges={cluster};"
          f"offset_b_minus_a_ms={center:.4f}")
    for width in (TOL, Decimal("4.000")):
        unique, ambiguous = pair_views(later, center, width)
        score = evaluate(unique, True)
        residuals = [right["start"] - left["start"] - offset for left, right in unique]
        print(f"review_late_width_ms={width};matches={len(unique)};decoys={score[0]};"
              f"ambiguous={ambiguous};shift_from_frozen_ms={min(residuals):.4f}..{max(residuals):.4f}")
        print_scores(unique, score)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True, type=Path)
    ap.add_argument("--review", action="store_true", help="independently recount the two post-score checks")
    args = ap.parse_args()
    rows, counts = load(args.retag)
    edges = all_edges(rows)
    offset, cluster_size = offset_for(edges)
    matches, ambiguous = pair_views(edges, offset)
    score = evaluate(matches)
    n_decoy = score[0]
    print(f"input_sha256={SHA}")
    print(f"scope=2015-04-01 (source Date=01-04-2015);tags={TAGS[0]},{TAGS[1]};valid_ici_rows={counts[TAGS[0]]},{counts[TAGS[1]]}")
    print(f"ici_candidate_edges={len(edges)};offset_cluster_edges={cluster_size};reciprocal_unique_matches={len(matches)}")
    print(f"ambiguous_rows_total={ambiguous};decoys={n_decoy}")
    print_scores(matches, score)
    if args.review:
        review(edges, matches, offset)


if __name__ == "__main__":
    main()
