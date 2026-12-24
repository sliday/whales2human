"""Independent row-reader and arithmetic check for entry_exposure.py."""
import argparse
import csv
import hashlib
import random
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATE = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
    "sw100b": "2015-04-10", "sw115b": "2016-04-24", "sw133a": "2016-05-12",
    "sw134a": "2016-05-13",
}


def nearest_even_ns(text):
    q = Fraction(Decimal(text)) * 1_000_000_000
    a, b = divmod(q.numerator, q.denominator)
    twice = b * 2
    if twice < q.denominator:
        return a
    if twice > q.denominator:
        return a + 1
    return a if a % 2 == 0 else a + 1


def read_rows(path):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != PIN:
        raise ValueError("input checksum mismatch")
    rows, bad = [], set()
    source_rows = 0
    canonical_rows = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        col = {name: i for i, name in enumerate(header)}
        for lineno, cells in enumerate(reader, 2):
            source_rows += 1
            rec = cells[col["REC"]]
            tag = rec[:6]
            if tag not in DATE:
                continue
            canonical_rows += 1
            try:
                role = int(cells[col["Whale"]])
                n = int(cells[col["nClicks"]])
                if role not in (1, 2, 3, 4, 5) or n < 1:
                    raise ValueError
                now = nearest_even_ns(cells[col["TsTo"]])
                clicks = [now]
                for i in range(1, n):
                    gap = nearest_even_ns(cells[col[f"ICI{i}"]])
                    if gap <= 0:
                        raise ValueError
                    now += gap
                    clicks.append(now)
            except (ValueError, KeyError, IndexError):
                bad.add(rec)
                continue
            rows.append((rec, DATE[tag], role, lineno, clicks))
    return (hashlib.sha256(content).hexdigest(), [r for r in rows if r[0] not in bad],
            bad, source_rows, canonical_rows)


def reconstruct(rows):
    recs = defaultdict(list)
    for row in rows:
        recs[row[0]].append(row)
    cases = []
    other = {}
    windows = {}
    strata = defaultdict(list)
    for rec in sorted(recs):
        group = recs[rec]
        all_clicks = [t for _, _, _, _, seq in group for t in seq]
        start, stop = min(all_clicks), max(all_clicks)
        windows[rec] = (start, stop - start)
        roles = sorted(set(row[2] for row in group))
        for role in roles:
            other[(rec, role)] = [t for rr, _, r, _, seq in group if r != role for t in seq]
        for rr, day, role, line, seq in group:
            for k in range(len(seq) - 2):
                a, b, c = seq[k], seq[k + 1], seq[k + 2]
                if b <= a or c <= b:
                    continue
                case = (day, rr, role, line, k + 1, a, b, b-a, c-b, (c-b)-(b-a))
                cases.append(case)
                strata[(rr, role)].append(case)
    return cases, strata, other, windows


def flags(strata, other, windows, offsets=None):
    yes = defaultdict(set)
    for key in sorted(strata):
        rec, role = key
        start, span = windows[rec]
        if offsets is None:
            seq = sorted(other[key])
            for row in strata[key]:
                _, _, _, line, gapno, left, right, *_ = row
                at = bisect_right(seq, left)
                if at < len(seq) and seq[at] < right:
                    yes[key].add((line, gapno))
            continue
        d = offsets[key]
        base = sorted((t - start) % span for t in other[key]) if span else []
        split = bisect_right(base, span - d - 1) if span else 0
        for row in strata[key]:
            _, _, _, line, gapno, left, right, *_ = row
            lo, hi = left - start, right - start
            no_lo = lo - d
            no_hi = min(span - d, hi - d)
            begin = bisect_right(base, no_lo) if no_lo >= 0 else bisect_left(base, 0)
            end = min(split, bisect_left(base, no_hi))
            found = begin < end
            if not found and split < len(base):
                wrap_lo = max(span - d, lo - d + span)
                wrap_hi = min(span, hi - d + span)
                begin = max(split, bisect_right(base, wrap_lo))
                end = bisect_left(base, wrap_hi)
                found = begin < end
            if found:
                yes[key].add((line, gapno))
    return yes


def score(cases, mark, fixed_dates=None):
    per = defaultdict(lambda: [[], []])
    for row in cases:
        day, rec, role, line, gapno, *_rest, resid = row
        per[day][int((line, gapno) in mark[(rec, role)])].append(resid)
    by = {}
    for day in per:
        clear, ev = per[day]
        if ev and clear:
            by[day] = Fraction(sum(ev), len(ev)) - Fraction(sum(clear), len(clear))
    days = sorted(by) if fixed_dates is None else fixed_dates
    value = sum((by.get(d, Fraction(0)) for d in days), Fraction(0)) / len(days) if days else Fraction(0)
    return value, by, per


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", required=True, type=Path)
    ap.add_argument("--shifts", type=int, default=9999)
    ap.add_argument("--seed", type=int, default=26122304)
    args = ap.parse_args()
    digest, rows, bad, source_rows, canonical_rows = read_rows(args.s01)
    cases, strata, other, windows = reconstruct(rows)
    retained_recs = defaultdict(list)
    for row in rows:
        retained_recs[row[0]].append(row)
    missing = defaultdict(int)
    for rec, group in retained_recs.items():
        for row in group:
            if len(row[4]) >= 2:
                missing[row[1]] += 1
    yes = flags(strata, other, windows)
    observed, by, per = score(cases, yes)
    eligible = sorted(by)
    dev_dates = [d for d in eligible if d < "2015-04-01"]
    later_dates = [d for d in eligible if d >= "2015-04-01"]
    panels = {"development": [r for r in cases if r[0] in dev_dates],
              "later": [r for r in cases if r[0] in later_dates]}
    panel_observed = {name: score(subset, yes)[0] for name, subset in panels.items()}
    panel_null = {name: [] for name in panels}
    panel_missing = {name: 0 for name in panels}
    missing_dates = 0
    incomplete_draws = 0
    rng = random.Random(args.seed)
    null = []
    for _ in range(args.shifts):
        offset = {}
        for key in sorted(strata):
            span = windows[key[0]][1]
            offset[key] = rng.randrange(1, span) if span >= 2 else 0
        shifted = flags(strata, other, windows, offset)
        val, shifted_by, _ = score(cases, shifted)
        null.append(val)
        missing_dates += len(eligible) - len(shifted_by)
        if set(eligible).difference(shifted_by):
            incomplete_draws += 1
        for name, subset in panels.items():
            panel_value, panel_by, _ = score(subset, shifted)
            panel_null[name].append(panel_value)
            panel_missing[name] += len(dev_dates if name == "development" else later_dates) - len(panel_by)
    exceed = sum(v >= observed for v in null)
    q = sorted(null)
    i50 = (50 * len(q) + 99) // 100 - 1
    i95 = (95 * len(q) + 99) // 100 - 1
    print("input_sha256", digest)
    print("source_rows", source_rows, "canonical_view_rows", canonical_rows,
          "retained_rows", len(rows), "excluded_REC", len(bad), "cases", len(cases),
          "estimable_dates", len(eligible))
    print("excluded_noncanonical_tag_rows", source_rows - canonical_rows)
    print("excluded_REC_ids", *sorted(bad))
    print("observed_equal_date_ms", f"{float(observed / 1_000_000):.6f}")
    print("null_median_ms", f"{float(q[i50] / 1_000_000):.6f}",
          "null_p95_ms", f"{float(q[i95] / 1_000_000):.6f}",
          "upper_p", f"{(1 + exceed) / (1 + args.shifts):.6f}", "ge", exceed,
          "missing_date_draws", missing_dates, "affected_shifts", incomplete_draws)
    print("excess_over_null_median_ms", f"{float((observed-q[i50])/1_000_000):.6f}",
          "null_p95_excess_ms", f"{float((q[i95]-q[i50])/1_000_000):.6f}",
          "raw_positive_gate_excess_required_ms", f"{float(-q[i50]/1_000_000):.6f}")
    for name in ("development", "later"):
        vals=sorted(panel_null[name]); med=vals[(50*args.shifts+99)//100-1]; p95=vals[(95*args.shifts+99)//100-1]
        ge_panel=sum(x>=panel_observed[name] for x in panel_null[name])
        print("PANEL",name,"dates",len(dev_dates if name=="development" else later_dates),
              "O_ms",f"{float(panel_observed[name]/1_000_000):.6f}",
              "M_ms",f"{float(med/1_000_000):.6f}","E_ms",f"{float((panel_observed[name]-med)/1_000_000):.6f}",
              "p95_ms",f"{float(p95/1_000_000):.6f}","upper_p",f"{(1+ge_panel)/(1+args.shifts):.6f}",
              "ge",ge_panel,"missing_date_draws",panel_missing[name])
    print("DATE date entry_n no_entry_n residual_difference_ms")
    for day in sorted(per):
        non, yesn = per[day]
        print("DATE", day, len(yesn), len(non),
              f"{float(by.get(day, Fraction(0)) / 1_000_000):.6f}")
    print("missing_followup_host_gaps", sum(missing.values()))
    for day in sorted(missing):
        print("MISSING", day, missing[day])


if __name__ == "__main__":
    main()
