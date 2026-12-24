"""Descriptive onset-versus-completion order audit for linked S19A overlaps."""
import argparse
import csv
import hashlib
import math
import random
import statistics
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EPS = 0.0001
SEED = 20261223
DRAWS = 10_000
CATEGORIES = ("overlap_pair", "reverse_overlap_pair")
MONTHS = {
    "1": 1, "01": 1, "jan": 1, "january": 1,
    "2": 2, "02": 2, "feb": 2, "february": 2,
    "3": 3, "03": 3, "mar": 3, "march": 3, "מרץ": 3,
    "4": 4, "04": 4, "apr": 4, "april": 4, "אפריל": 4,
    "5": 5, "05": 5, "may": 5, "מאי": 5,
    "6": 6, "06": 6, "jun": 6, "june": 6,
    "7": 7, "07": 7, "jul": 7, "july": 7,
    "8": 8, "08": 8, "aug": 8, "august": 8,
    "9": 9, "09": 9, "sep": 9, "sept": 9, "september": 9,
    "10": 10, "oct": 10, "october": 10,
    "11": 11, "nov": 11, "november": 11,
    "12": 12, "dec": 12, "december": 12,
}


def number(value):
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def parse_date(value):
    bits = str(value or "").strip().lower().split("-")
    if len(bits) != 3:
        return None
    try:
        day, year = int(bits[0]), int(bits[2])
        month = MONTHS[bits[1]]
        return date(year, month, day)
    except (ValueError, KeyError):
        return None


def quantile(values, probability):
    ordered = sorted(values)
    q = probability * (len(ordered) - 1)
    lo = math.floor(q)
    hi = math.ceil(q)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (q - lo)


def run(path):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256:
        raise ValueError(f"unexpected input SHA-256: {digest}")
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    excluded = Counter()
    candidates = 0
    seen = set()
    pairs = []
    for i, row in enumerate(rows):
        kind = (row.get("pair_category") or "").strip()
        if kind not in CATEGORIES:
            continue
        candidates += 1
        jv = number(row.get(kind))
        if jv is None or not jv.is_integer():
            excluded["invalid_pointer"] += 1
            continue
        j = int(jv)
        if j < 0 or j >= len(rows) or j == i:
            excluded["out_of_range_or_self_pointer"] += 1
            continue
        key = (min(i, j), max(i, j))
        if key in seen:
            excluded["duplicate_link"] += 1
            continue
        seen.add(key)
        if j != i + 1:
            excluded["not_next_row"] += 1
            continue
        other = rows[j]
        if not row.get("Tag", "").strip() or row.get("Tag") != other.get("Tag"):
            excluded["tag_mismatch"] += 1
            continue
        if not row.get("REC", "").strip() or row.get("REC") != other.get("REC"):
            excluded["rec_mismatch"] += 1
            continue
        if {row.get("Focal"), other.get("Focal")} != {"0.0", "1.0"}:
            excluded["role_conflict"] += 1
            continue
        start_a, start_b = number(row.get("TsTo")), number(other.get("TsTo"))
        dur_a, dur_b = number(row.get("Duration")), number(other.get("Duration"))
        if None in (start_a, start_b, dur_a, dur_b):
            excluded["missing_or_nonfinite_time"] += 1
            continue
        if dur_a <= 0 or dur_b <= 0:
            excluded["nonpositive_duration"] += 1
            continue
        day = parse_date(row.get("Date"))
        if day is None or day != parse_date(other.get("Date")):
            excluded["malformed_or_mismatched_date"] += 1
            continue
        end_a, end_b = start_a + dur_a, start_b + dur_b
        overlap = min(end_a, end_b) - max(start_a, start_b)
        if overlap <= EPS:
            excluded["labelled_but_not_strict_overlap"] += 1
            continue
        if abs(start_a - start_b) <= EPS:
            excluded["start_tie"] += 1
            continue
        if abs(end_a - end_b) <= EPS:
            excluded["end_tie"] += 1
            continue
        earlier, later = (row, other) if start_a < start_b else (other, row)
        later_by_end = row if end_a > end_b else other
        later_by_start = later
        reversal = later_by_start is not later_by_end
        pairs.append({
            "date": day,
            "tag": row["Tag"],
            "category": kind,
            "reversal": reversal,
            "duration_delta": dur_a - dur_b if earlier is row else dur_b - dur_a,
        })

    by_cluster = defaultdict(list)
    for pair in pairs:
        by_cluster[(pair["date"], pair["tag"])].append(pair)
    by_date = defaultdict(list)
    for (day, tag), values in by_cluster.items():
        by_date[day].append((tag, sum(v["reversal"] for v in values), len(values)))
    date_fraction = {
        day: statistics.mean(hit / n for _, hit, n in clusters)
        for day, clusters in by_date.items()
    }
    estimate = statistics.mean(date_fraction.values()) if date_fraction else float("nan")
    date_keys = sorted(date_fraction)
    rng = random.Random(SEED)
    boot = []
    if date_keys:
        for _ in range(DRAWS):
            sampled = [rng.choice(date_keys) for _ in date_keys]
            boot.append(statistics.mean(date_fraction[d] for d in sampled))
    loo = [statistics.mean(v for d, v in date_fraction.items() if d != drop)
           for drop in date_keys if len(date_keys) > 1]
    contained = sum(p["reversal"] for p in pairs)
    partial = len(pairs) - contained
    support = len(pairs) >= 100 and len(date_keys) >= 5 and len(by_cluster) >= 10
    print(f"input_sha256={digest}")
    print(f"rows={len(rows)} candidate_links={candidates} unique_link_records={len(seen)} eligible={len(pairs)}")
    print(f"exclusions={dict(sorted(excluded.items()))}")
    print(f"dates={len(date_keys)} tag_date_clusters={len(by_cluster)} support={'yes' if support else 'no'}")
    print(f"reversals={contained}/{len(pairs)} fraction={estimate:.8f}")
    print(f"strict_containment={contained} partial_overlap_same_order={partial}")
    median_delta = statistics.median(p["duration_delta"] for p in pairs) if pairs else float("nan")
    print(f"median_duration_delta_earlier_minus_later={median_delta:.8f}")
    if boot:
        print(f"date_bootstrap_95pct=[{quantile(boot, .025):.8f},{quantile(boot, .975):.8f}] draws={DRAWS} seed={SEED}")
    if loo:
        print(f"leave_one_date_out_range=[{min(loo):.8f},{max(loo):.8f}]")
    for day in date_keys:
        c = by_date[day]
        hits = sum(x for _, x, _ in c)
        n = sum(x for _, _, x in c)
        print(f"date={day.isoformat()} tag_date_clusters={len(c)} reversals={hits}/{n} cluster_equal_fraction={date_fraction[day]:.8f}")
    print("interpretation=descriptive endpoint-order sensitivity; reversals are interval containment, not response evidence")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv")
    args = parser.parse_args()
    run(args.csv)


if __name__ == "__main__":
    main()
