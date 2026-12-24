#!/usr/bin/env python3
"""Conditional S02 same-date near-collision audit (derived counts only)."""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
BAD_LABELS = {"", "na", "#n/a", "noise", "-noise"}
MIN_GAP = Decimal("0.015")
TOL = Decimal("0.002")
CENTISECOND = Decimal("0.01")


def parse_row(row: dict[str, str], line: int) -> tuple[tuple, tuple[str, list[Decimal]]] | str:
    date = (row.get("date") or "").strip()
    try:
        import datetime
        parsed_date = datetime.date.fromisoformat(date)
        if parsed_date.isoformat() != date:
            return "date"
    except ValueError:
        return "date"
    clan = (row.get("clan_name") or "").strip()
    form = (row.get("coda_type") or "").strip()
    if clan.lower() in BAD_LABELS or form.lower() in BAD_LABELS:
        return "labels"
    try:
        nc_d = Decimal((row.get("nclicks") or "").strip())
        if nc_d != nc_d.to_integral_value() or not 3 <= int(nc_d) <= 10:
            return "nclicks"
        nc = int(nc_d)
    except (InvalidOperation, ValueError):
        return "nclicks"
    gaps: list[Decimal] = []
    try:
        for i in range(1, nc):
            x = Decimal((row.get(f"ICI{i}") or "").strip())
            if not x.is_finite() or x < MIN_GAP:
                return "ici"
            gaps.append(x)
    except (InvalidOperation, ValueError):
        return "ici"
    duration = sum(gaps, Decimal(0))
    if not duration.is_finite():
        return "duration"
    duration_bin = int((duration / CENTISECOND).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    key = (clan, form, nc, duration_bin)
    return key, (date, gaps)


def load(path: Path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("input SHA-256 does not match pinned S02 v2")
    groups: dict[tuple, list[tuple[str, list[Decimal]]]] = defaultdict(list)
    excluded: Counter[str] = Counter()
    total = 0
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"clan_name", "coda_type", "date", "nclicks", "ICI1"}
        if not required <= fields:
            raise ValueError(f"missing required columns: {sorted(required - fields)}")
        for line, row in enumerate(reader, 2):
            total += 1
            parsed = parse_row(row, line)
            if isinstance(parsed, str):
                excluded[parsed] += 1
            else:
                key, value = parsed
                groups[key].append(value)
    groups = {k: v for k, v in groups.items()
              if len({d for d, _ in v}) >= 2 and any(n >= 2 for n in Counter(d for d, _ in v).values())}
    return groups, excluded, total


def prepare(groups):
    prepared = []
    for key in sorted(groups):
        values = groups[key]
        edges = []
        if values:
            dim = max(range(len(values[0][1])),
                      key=lambda p: max(v[p] for _, v in values) - min(v[p] for _, v in values))
            order = sorted(range(len(values)), key=lambda i: (values[i][1][dim], i))
            for at, i in enumerate(order):
                for nxt in range(at + 1, len(order)):
                    j = order[nxt]
                    if values[j][1][dim] - values[i][1][dim] > TOL:
                        break
                    if all(abs(a - b) <= TOL for a, b in zip(values[i][1], values[j][1])):
                        edges.append((min(i, j), max(i, j)))
            edges.sort()
        prepared.append((key, values, edges))
    return prepared


def score(prepared, omitted: str | None = None):
    denom = hits = 0
    date_counts: Counter[str] = Counter()
    eligible = []
    for key, all_values, all_edges in prepared:
        old_to_new = {}
        values = []
        for old, item in enumerate(all_values):
            if item[0] != omitted:
                old_to_new[old] = len(values)
                values.append(item)
        edges = [(old_to_new[i], old_to_new[j]) for i, j in all_edges
                 if i in old_to_new and j in old_to_new]
        dates = [d for d, _ in values]
        counts = Counter(dates)
        if len(counts) < 2 or not any(n >= 2 for n in counts.values()):
            continue
        denom += sum(n * (n - 1) // 2 for n in counts.values())
        for d, n in counts.items():
            if n >= 2:
                date_counts[d] += n * (n - 1) // 2
        hits += sum(values[i][0] == values[j][0] for i, j in edges)
        eligible.append((values, edges))
    return (hits / denom if denom else math.nan), hits, denom, date_counts, eligible


def null_rates(eligible, reps: int, seed: int):
    rng = random.Random(seed)
    fixed_denominator = sum(
        n * (n - 1) // 2
        for values, _ in eligible
        for n in Counter(d for d, _ in values).values()
    )
    active = [(values, edges) for values, edges in eligible if edges]
    out = []
    for _ in range(reps):
        numerator = 0
        for values, near_edges in active:
            labels = [d for d, _ in values]
            shuffled = labels.copy()
            rng.shuffle(shuffled)
            numerator += sum(shuffled[i] == shuffled[j] for i, j in near_edges)
        out.append(numerator / fixed_denominator if fixed_denominator else math.nan)
    return out


def exact_null_mean(eligible):
    expected_hits = denominator = 0.0
    for values, edges in eligible:
        counts = Counter(d for d, _ in values)
        n = len(values)
        denominator += sum(c * (c - 1) // 2 for c in counts.values())
        q = sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))
        expected_hits += len(edges) * q
    return expected_hits / denominator if denominator else math.nan


def run(path: Path, reps: int, seed: int):
    groups, excluded, total = load(path)
    prepared = prepare(groups)
    observed, hits, denom, date_counts, eligible = score(prepared)
    if not math.isfinite(observed):
        print(f"support insufficient rows={total} panels={len(groups)} pairs=0")
        return 2
    dates = sorted(date_counts)
    if len(dates) < 5:
        print(f"support insufficient dates={len(dates)} minimum=5 rows={total} panels={len(groups)}")
        return 2
    null = null_rates(eligible, reps, seed)
    mean = statistics.fmean(null)
    p = (1 + sum(x >= observed for x in null)) / (reps + 1)
    print(f"input_sha256 {SHA}")
    print(f"rows total={total} eligible_panels={len(groups)} qualifying_dates={len(dates)}")
    for reason in ("date", "labels", "nclicks", "ici", "duration"):
        print(f"excluded {reason}={excluded[reason]}")
    print(f"observed near_pairs={hits} eligible_pairs={denom} rate={observed:.12g}")
    print(f"null reps={reps} seed={seed} mean={mean:.12g} median={statistics.median(null):.12g} min={min(null):.12g} max={max(null):.12g}")
    print(f"null_exact_mean {exact_null_mean(eligible):.12g}")
    print(f"comparison excess={observed-mean:.12g} p_one_sided={p:.12g}")
    for d in dates:
        d_hits = 0
        for values, edges in eligible:
            d_hits += sum(values[i][0] == d and values[j][0] == d for i, j in edges)
        print(f"date {d} near_pairs={d_hits} eligible_pairs={date_counts[d]}")
    for d in dates:
        lo, lh, ld, _, le = score(prepared, d)
        lm = exact_null_mean(le)
        print(f"omit_date {d} near_pairs={lh} eligible_pairs={ld} rate={lo:.12g} null_mean={lm:.12g} excess={lo-lm:.12g}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--permutations", type=int, default=9999)
    ap.add_argument("--seed", type=int, default=5601)
    a = ap.parse_args()
    if a.permutations != 9999 or a.seed != 5601:
        ap.error("the frozen test requires --permutations 9999 --seed 5601")
    try:
        return run(a.input, a.permutations, a.seed)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
