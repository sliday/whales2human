"""S01 host-gap entry exposure audit; see entry-exposure-plan.md."""
from __future__ import annotations

import argparse
import csv
import hashlib
import random
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_EVEN
from fractions import Fraction
from pathlib import Path

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
    "sw100b": "2015-04-10", "sw115b": "2016-04-24", "sw133a": "2016-05-12",
    "sw134a": "2016-05-13",
}
NS = Decimal(1_000_000_000)


def to_ns(value: str) -> int:
    return int((Decimal(value) * NS).to_integral_value(rounding=ROUND_HALF_EVEN))


@dataclass(frozen=True)
class Row:
    rec: str
    date: str
    role: int
    line: int
    times: tuple[int, ...]


@dataclass(frozen=True)
class Case:
    date: str
    rec: str
    role: int
    line: int
    gap_no: int
    left: int
    right: int
    x: int
    y: int
    residual: int
    other_lines: tuple[int, ...]


def load(path: Path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != PIN:
        raise ValueError(f"S01 checksum mismatch: {digest}")
    rows: list[Row] = []
    bad_rec: dict[str, set[str]] = defaultdict(set)
    bad_rows = 0
    source_rows = 0
    canonical_rows = 0
    with path.open(encoding="utf-8-sig", newline="") as inp:
        for line, raw in enumerate(csv.DictReader(inp), 2):
            source_rows += 1
            tag = raw["REC"][:6]
            if tag not in TAGS:
                continue
            canonical_rows += 1
            rec = raw["REC"]
            try:
                role = int(raw["Whale"])
                if role not in {1, 2, 3, 4, 5}:
                    raise ValueError("invalid role")
                count = int(raw["nClicks"])
                if count < 1:
                    raise ValueError("empty coda")
                gaps = [to_ns(raw[f"ICI{i}"]) for i in range(1, count)]
                if any(g <= 0 for g in gaps):
                    raise ValueError("nonpositive gap")
                start = to_ns(raw["TsTo"])
            except (KeyError, ValueError, ArithmeticError) as exc:
                why = "role" if "role" in str(exc) or not raw["Whale"].strip() else "timing"
                bad_rec[rec].add(why)
                bad_rows += 1
                continue
            clock = [start]
            for gap in gaps:
                clock.append(clock[-1] + gap)
            rows.append(Row(rec, TAGS[tag], role, line, tuple(clock)))

    rec_rows: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        rec_rows[row.rec].append(row)
    for rec, group in rec_rows.items():
        if any(r.role not in {1, 2, 3, 4, 5} for r in group):
            bad_rec[rec].add("role")
    rows = [r for r in rows if r.rec not in bad_rec]
    return digest, rows, bad_rec, bad_rows, source_rows, canonical_rows


def build(rows: list[Row]):
    by_rec: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        by_rec[row.rec].append(row)
    cases: list[Case] = []
    strata: dict[tuple[str, int], list[Case]] = defaultdict(list)
    other_trains: dict[tuple[str, int], list[int]] = {}
    t0_t: dict[str, tuple[int, int]] = {}
    missing_followup: dict[str, list[tuple[str, int, int]]] = defaultdict(list)
    for rec, group in sorted(by_rec.items()):
        all_times = [t for r in group for t in r.times]
        t0, t1 = min(all_times), max(all_times)
        t0_t[rec] = (t0, t1 - t0)
        for role in sorted({r.role for r in group}):
            other_trains[(rec, role)] = [t for r in group if r.role != role for t in r.times]
        for row in sorted(group, key=lambda r: r.line):
            if len(row.times) >= 2:
                missing_followup[row.date].append((rec, row.role, row.line))
            for j in range(len(row.times) - 2):
                left, middle, right = row.times[j:j + 3]
                x, y = middle - left, right - middle
                if x <= 0 or y <= 0:
                    continue
                hit_lines: set[int] = set()
                for other in group:
                    if other.role == row.role:
                        continue
                    if any(left < t < middle for t in other.times):
                        hit_lines.add(other.line)
                case = Case(row.date, rec, row.role, row.line, j + 1, left,
                            middle, x, y, y - x, tuple(sorted(hit_lines)))
                cases.append(case)
                strata[(rec, row.role)].append(case)
    return cases, strata, other_trains, t0_t, missing_followup


def contrast(cases: list[Case], event: dict[tuple[str, int], set[tuple[int, int]]], dates=None):
    by_day: dict[str, list[Case]] = defaultdict(list)
    for case in cases:
        by_day[case.date].append(case)
    date_diffs: dict[str, Fraction] = {}
    date_counts: dict[str, tuple[int, int]] = {}
    for date, group in sorted(by_day.items()):
        yes, no = [], []
        for case in group:
            if (case.line, case.gap_no) in event[(case.rec, case.role)]:
                yes.append(case.residual)
            else:
                no.append(case.residual)
        date_counts[date] = (len(yes), len(no))
        if yes and no:
            date_diffs[date] = Fraction(sum(yes), len(yes)) - Fraction(sum(no), len(no))
    if dates is not None:
        vals = [date_diffs.get(d, Fraction(0)) for d in dates]
    else:
        vals = list(date_diffs.values())
    return (sum(vals, Fraction(0)) / len(vals) if vals else Fraction(0), date_diffs, date_counts)


def classify(strata, trains, t0_t, shift: dict[tuple[str, int], int] | None = None):
    event: dict[tuple[str, int], set[tuple[int, int]]] = defaultdict(set)
    for key in sorted(strata):
        rec, role = key
        t0, span = t0_t[rec]
        offset = 0 if shift is None else shift.get(key, 0)
        if shift is None:
            base = sorted(trains[key])
        else:
            base = sorted((t - t0) % span for t in trains[key]) if span else []
        split = bisect_right(base, span - offset - 1) if span else 0
        for case in strata[key]:
            if shift is None:
                i = bisect_right(base, case.left)
                if i < len(base) and base[i] < case.right:
                    event[key].add((case.line, case.gap_no))
                continue
            left, right = case.left - t0, case.right - t0
            # Check the unwrapped segment and the segment that crosses T
            # without rebuilding and sorting the whole shifted click train.
            no_wrap_lo = left - offset
            no_wrap_hi = min(span - offset, right - offset)
            no_wrap_i = (bisect_right(base, no_wrap_lo) if no_wrap_lo >= 0
                         else bisect_left(base, 0))
            no_wrap_j = min(split, bisect_left(base, no_wrap_hi))
            wraps = no_wrap_i < no_wrap_j
            if not wraps and split < len(base):
                wrap_lo = max(span - offset, left - offset + span)
                wrap_hi = min(span, right - offset + span)
                wrap_i = max(split, bisect_right(base, wrap_lo))
                wrap_j = bisect_left(base, wrap_hi)
                wraps = wrap_i < wrap_j
            if wraps:
                event[key].add((case.line, case.gap_no))
    return event


def fmt_ms(value: Fraction) -> str:
    return f"{float(value / 1_000_000):.6f}"


def run(path: Path, shifts: int, seed: int, details: bool):
    digest, rows, bad_rec, bad_rows, source_rows, canonical_rows = load(path)
    cases, strata, trains, t0_t, missing_followup = build(rows)
    observed_events = classify(strata, trains, t0_t)
    observed, by_date, counts = contrast(cases, observed_events)
    eligible_dates = sorted(by_date)
    rng = random.Random(seed)
    null: list[Fraction] = []
    dev_dates = [d for d in eligible_dates if d < "2015-04-01"]
    later_dates = [d for d in eligible_dates if d >= "2015-04-01"]
    panel_cases = {"development": [c for c in cases if c.date in dev_dates],
                   "later": [c for c in cases if c.date in later_dates]}
    panel_observed = {name: contrast(subset, observed_events)[0]
                      for name, subset in panel_cases.items()}
    panel_null = {name: [] for name in panel_cases}
    panel_missing_dates = {name: 0 for name in panel_cases}
    null_missing_dates = 0
    affected_shifts = 0
    for _ in range(shifts):
        offsets = {}
        for key in sorted(strata):
            rec, _role = key
            _start, span = t0_t[rec]
            if span >= 2:
                offsets[key] = rng.randrange(1, span)
            else:
                offsets[key] = 0
        state = classify(strata, trains, t0_t, offsets)
        value, shifted_dates, _ = contrast(cases, state)
        null.append(value)
        null_missing_dates += len(eligible_dates) - len(shifted_dates)
        affected_shifts += int(len(shifted_dates) < len(eligible_dates))
        for name, subset in panel_cases.items():
            pvalue, pdates, _ = contrast(subset, state)
            panel_null[name].append(pvalue)
            panel_missing_dates[name] += len((dev_dates if name == "development" else later_dates)) - len(pdates)
    ordered = sorted(null)
    ge = sum(x >= observed for x in null)
    p = Fraction(1 + ge, 1 + shifts)
    q50 = ordered[(50 * shifts + 99) // 100 - 1]
    q95 = ordered[(95 * shifts + 99) // 100 - 1]
    print(f"input_sha256 {digest}")
    print(f"source_rows {source_rows} canonical_view_rows {canonical_rows} retained_rows {len(rows)} "
          f"excluded_REC {len(bad_rec)} excluded_bad_rows {bad_rows}")
    for rec, why in sorted(bad_rec.items()):
        print("EXCLUDED_REC", rec, "+".join(sorted(why)))
    print("excluded_noncanonical_tag_rows", source_rows - canonical_rows)
    print(f"scored_gaps {len(cases)} dates {len(by_date)} eligible_dates {len(eligible_dates)}")
    print("date entry_n no_entry_n residual_difference_ms")
    for date in sorted(counts):
        a, b = counts[date]
        print(date, a, b, fmt_ms(by_date.get(date, Fraction(0))))
    print("missing_followup_host_gaps", sum(len(v) for v in missing_followup.values()))
    for date in sorted(missing_followup):
        print("MISSING", date, len(missing_followup[date]))
    print("observed_equal_date_difference_ms", fmt_ms(observed))
    print("null_replicates", shifts, "median_ms", fmt_ms(q50), "p95_ms", fmt_ms(q95),
          "upper_p", f"{float(p):.6f}", "ge", ge,
          "missing_date_draws", null_missing_dates, "affected_shifts", affected_shifts)
    print("excess_over_null_median_ms", fmt_ms(observed - q50),
          "null_p95_excess_ms", fmt_ms(q95 - q50),
          "raw_positive_gate_excess_required_ms", fmt_ms(-q50))
    for name in ("development", "later"):
        vals = panel_null[name]
        ordered_panel = sorted(vals)
        med = ordered_panel[(50 * shifts + 99) // 100 - 1]
        p95 = ordered_panel[(95 * shifts + 99) // 100 - 1]
        ge_panel = sum(v >= panel_observed[name] for v in vals)
        print("PANEL", name, "dates", len(dev_dates if name == "development" else later_dates),
              "O_ms", fmt_ms(panel_observed[name]), "M_ms", fmt_ms(med),
              "E_ms", fmt_ms(panel_observed[name] - med), "p95_ms", fmt_ms(p95),
              "upper_p", f"{(1 + ge_panel) / (1 + shifts):.6f}", "ge", ge_panel,
              "missing_date_draws", panel_missing_dates[name])
    if len(eligible_dates) < 4:
        verdict = "INCONCLUSIVE: fewer than four estimable dates"
    elif observed <= 0:
        verdict = "NO POSITIVE OBSERVED RESIDUAL CONTRAST"
    elif p < Fraction(1, 20):
        verdict = "POSITIVE EXCESS BEYOND THE FIXED SELECTION NULL"
    else:
        verdict = "POSITIVE CONTRAST COMPATIBLE WITH THE FIXED SELECTION NULL"
    print("verdict", verdict)
    print("leave_one_date_out_ms")
    for omit in eligible_dates:
        keep = [d for d in eligible_dates if d != omit]
        value = sum((by_date[d] for d in keep), Fraction(0)) / len(keep) if keep else Fraction(0)
        print(omit, fmt_ms(value))
    if details:
        print("case detail: date REC B_line gap_index x_ns y_ns residual_ns entry A_lines")
        for case in cases:
            yes = (case.line, case.gap_no) in observed_events[(case.rec, case.role)]
            print("CASE", case.date, case.rec, case.line, case.gap_no, case.x, case.y,
                  case.residual, int(yes), ",".join(map(str, case.other_lines)) or "-")
        print("null details: replicate statistic_ns")
        for i, value in enumerate(null, 1):
            print("NULL", i, value.numerator, value.denominator)
    return observed, by_date, counts, null, p, verdict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", required=True, type=Path)
    ap.add_argument("--shifts", type=int, default=9999)
    ap.add_argument("--seed", type=int, default=26122304)
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    run(args.s01, args.shifts, args.seed, args.details)


if __name__ == "__main__":
    main()
