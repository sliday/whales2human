"""Independent source-row recount of the frozen onset/end ordering audit."""
import csv
import hashlib
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

EXPECTED = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TOL = 0.0001
KINDS = {"overlap_pair", "reverse_overlap_pair"}
MONTH = {"01": 1, "1": 1, "jan": 1, "january": 1,
         "02": 2, "2": 2, "feb": 2, "february": 2,
         "03": 3, "3": 3, "mar": 3, "march": 3, "מרץ": 3,
         "04": 4, "4": 4, "apr": 4, "april": 4, "אפריל": 4,
         "05": 5, "5": 5, "may": 5, "מאי": 5,
         "06": 6, "6": 6, "jun": 6, "june": 6,
         "07": 7, "7": 7, "jul": 7, "july": 7,
         "08": 8, "8": 8, "aug": 8, "august": 8,
         "09": 9, "9": 9, "sep": 9, "sept": 9, "september": 9,
         "10": 10, "oct": 10, "october": 10,
         "11": 11, "nov": 11, "november": 11,
         "12": 12, "dec": 12, "december": 12}


def finite(s):
    try:
        n = float(s)
    except (TypeError, ValueError):
        return None
    if math.isfinite(n):
        return n
    return None


def day_key(text):
    parts = str(text or "").strip().lower().split("-")
    if len(parts) != 3:
        return None
    try:
        return date(int(parts[2]), MONTH[parts[1]], int(parts[0]))
    except (ValueError, KeyError):
        return None


def percentile(xs, p):
    x = sorted(xs)
    z = p * (len(x) - 1)
    lo = int(z)
    hi = min(lo + 1, len(x) - 1)
    return x[lo] + (x[hi] - x[lo]) * (z - lo)


def recount(filename):
    payload = Path(filename).read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    assert digest == EXPECTED, digest
    rows = list(csv.DictReader(payload.decode("utf-8-sig").splitlines()))
    excluded = Counter()
    seen = set()
    checked = 0
    records = []
    exact_start_tie = 0

    for pos in range(len(rows)):
        current = rows[pos]
        kind = str(current.get("pair_category") or "").strip()
        if kind not in KINDS:
            continue
        checked += 1
        pointer = finite(current.get(kind))
        if pointer is None or pointer != int(pointer):
            excluded["invalid_pointer"] += 1
            continue
        target_index = int(pointer)
        if target_index < 0 or target_index >= len(rows) or target_index == pos:
            excluded["out_of_range_or_self_pointer"] += 1
            continue
        identity = frozenset((pos, target_index))
        if identity in seen:
            excluded["duplicate_link"] += 1
            continue
        seen.add(identity)
        nxt = rows[target_index]
        if target_index != pos + 1:
            excluded["not_next_row"] += 1
            continue
        if not current.get("Tag", "").strip() or current.get("Tag") != nxt.get("Tag"):
            excluded["tag_mismatch"] += 1
            continue
        if not current.get("REC", "").strip() or current.get("REC") != nxt.get("REC"):
            excluded["rec_mismatch"] += 1
            continue
        if (current.get("Focal"), nxt.get("Focal")) not in (("0.0", "1.0"), ("1.0", "0.0")):
            excluded["role_conflict"] += 1
            continue
        a, b = finite(current.get("TsTo")), finite(nxt.get("TsTo"))
        da, db = finite(current.get("Duration")), finite(nxt.get("Duration"))
        if any(v is None for v in (a, b, da, db)):
            excluded["missing_or_nonfinite_time"] += 1
            continue
        if min(da, db) <= 0:
            excluded["nonpositive_duration"] += 1
            continue
        d1, d2 = day_key(current.get("Date")), day_key(nxt.get("Date"))
        if d1 is None or d1 != d2:
            excluded["malformed_or_mismatched_date"] += 1
            continue
        # Reparse original decimal text so boundary ties do not depend on binary floats.
        xa, xb = Decimal(current["TsTo"]), Decimal(nxt["TsTo"])
        xda, xdb = Decimal(current["Duration"]), Decimal(nxt["Duration"])
        xea, xeb = xa + xda, xb + xdb
        overlap = min(xea, xeb) - max(xa, xb)
        if overlap <= Decimal("0.0001"):
            excluded["labelled_but_not_strict_overlap"] += 1
            continue
        if abs(xa - xb) == Decimal("0.0001"):
            exact_start_tie += 1
        if abs(xa - xb) <= Decimal("0.0001"):
            excluded["start_tie"] += 1
            continue
        if abs(xea - xeb) <= Decimal("0.0001"):
            excluded["end_tie"] += 1
            continue
        # Opposite signs of start and end contrasts mean endpoint order reverses.
        reversal = (xa - xb) * (xea - xeb) < 0
        earlier_delta = (da - db) if a < b else (db - da)
        records.append((d1, current["Tag"], reversal, earlier_delta))

    cells = defaultdict(list)
    for day, tag, flip, delta in records:
        cells[(day, tag)].append((flip, delta))
    day_scores = defaultdict(list)
    for (day, tag), vals in cells.items():
        day_scores[day].append((tag, sum(int(v[0]) for v in vals), len(vals)))
    per_day = {d: statistics.mean(k / n for _, k, n in cells_) for d, cells_ in day_scores.items()}
    dates = sorted(per_day)
    estimate = statistics.mean(per_day.values()) if dates else float("nan")
    rng = random.Random(20261223)
    draws = [statistics.mean(per_day[rng.choice(dates)] for _ in dates) for _ in range(10_000)] if dates else []
    loo = [statistics.mean(v for d, v in per_day.items() if d != removed)
           for removed in dates if len(dates) > 1]
    flips = sum(int(r[2]) for r in records)
    clusters = len(cells)
    support = len(records) >= 100 and len(dates) >= 5 and clusters >= 10
    print(f"input_sha256={digest}")
    print(f"rows={len(rows)} candidate_links={checked} unique_link_records={len(seen)} eligible={len(records)}")
    print(f"exclusions={dict(sorted(excluded.items()))}")
    print(f"start_difference_exactly_0.0001={exact_start_tie}")
    print(f"dates={len(dates)} tag_date_clusters={clusters} support={'yes' if support else 'no'}")
    print(f"reversals={flips}/{len(records)} fraction={estimate:.8f}")
    print(f"strict_containment={flips} partial_overlap_same_order={len(records)-flips}")
    print(f"median_duration_delta_earlier_minus_later={statistics.median(r[3] for r in records):.8f}")
    if draws:
        print(f"date_bootstrap_95pct=[{percentile(draws,.025):.8f},{percentile(draws,.975):.8f}] draws=10000 seed=20261223")
    if loo:
        print(f"leave_one_date_out_range=[{min(loo):.8f},{max(loo):.8f}]")
    for day in dates:
        v = day_scores[day]
        print(f"date={day.isoformat()} tag_date_clusters={len(v)} reversals={sum(x for _,x,_ in v)}/{sum(x for _,_,x in v)} cluster_equal_fraction={per_day[day]:.8f}")


if __name__ == "__main__":
    recount(sys.argv[1])
