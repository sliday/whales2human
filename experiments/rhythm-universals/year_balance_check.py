"""Independent exact recount of the frozen S02 year-block audit."""

import csv
import hashlib
import itertools
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
LENGTHS = (5, 6, 7, 8)
EXPECTED = {
    5: (0.665365, 0.397659, 21, None),
    6: (0.715104, 0.576424, 21, None),
    7: (0.623150, 0.508564, 20, None),
    8: (0.705726, 0.619466, 20, 18),
}


def exact_date(value):
    if len(value) != 10:
        return False
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d") == value
    except ValueError:
        return False


def load(path):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == PIN
    groups = {"strict": defaultdict(lambda: [0, 0]),
              "fractional": defaultdict(lambda: [Fraction(0), 0])}
    clan_size = Counter()
    missing_clan = 0
    candidate_rows = 0
    classes = Counter()
    tied = Counter()
    mismatches = 0
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            try:
                n = int(row["nclicks"])
            except (ValueError, TypeError):
                continue
            if n not in LENGTHS:
                continue
            candidate_rows += 1
            clan = (row.get("clan_name") or "").strip()
            if not clan or clan == "#N/A":
                missing_clan += 1
                continue
            gaps = []
            try:
                for j in range(1, n):
                    gap = Decimal(row[f"ICI{j}"])
                    if not gap.is_finite() or gap <= 0:
                        raise ValueError
                    gaps.append(gap)
            except (InvalidOperation, ValueError):
                continue
            date_text = (row.get("date") or "").strip()
            if len(date_text) == 4 and date_text.isdigit():
                classes["year-only"] += 1
                continue
            if not exact_date(date_text):
                classes["other-incomplete-or-invalid"] += 1
                continue
            classes["full"] += 1
            year = date_text[:4]
            given_year = (row.get("year") or "").strip()
            if given_year and given_year != year:
                mismatches += 1
            date_key = (row.get("loc") or "") + date_text
            top = max(gaps)
            positions = [i for i, gap in enumerate(gaps) if gap == top]
            strict_hit = int(positions == [n - 2])
            fraction_hit = Fraction(1, len(positions)) if n - 2 in positions else Fraction(0)
            key = (n, clan, year, date_key)
            groups["strict"][key][0] += strict_hit
            groups["strict"][key][1] += 1
            groups["fractional"][key][0] += fraction_hit
            groups["fractional"][key][1] += 1
            clan_size[(n, clan)] += 1
            if len(positions) > 1:
                tied[n] += 1
    return groups, clan_size, missing_clan, candidate_rows, classes, tied, mismatches


def calculate(groups, clan_size, n, mode):
    by_clan_year_date = {}
    annual_counts = Counter()
    for (size, clan, year, date), (hits, count) in groups[mode].items():
        if size == n and clan_size[(size, clan)] >= 20:
            by_clan_year_date[(clan, year, date)] = Fraction(hits, count) if mode == "strict" else hits / count
            annual_counts[year] += count
    reference_clans = defaultdict(list)
    annual_clans = defaultdict(lambda: defaultdict(list))
    for (clan, year, date), rate in by_clan_year_date.items():
        reference_clans[clan].append(rate)
        annual_clans[year][clan].append(rate)
    reference = sum(sum(rates) / len(rates) for rates in reference_clans.values()) / len(reference_clans)
    chance = Fraction(1, n - 1)
    annual = {}
    for year, clans in annual_clans.items():
        rates = [sum(days) / len(days) for days in clans.values()]
        annual[year] = sum(rates) / len(rates) - chance
    balanced = sum(annual.values()) / len(annual)
    low_pair = min((annual[y1] + annual[y2], y1, y2)
                   for y1, y2 in itertools.combinations(sorted(annual), 2))

    # For each retained size, the ascending prefix is the exact minimum sum
    # over all subsets of that size, independently of the scorer's deletion loop.
    ascending = sorted(annual.values())
    min_drops = None
    for keep in range(len(ascending), 1, -1):
        if sum(ascending[:keep]) <= 0:
            min_drops = len(ascending) - keep
            break
    loo = [(sum(v for y, v in annual.items() if y != removed) / (len(annual) - 1))
           for removed in annual if len(annual) > 1]
    return reference, balanced, annual, min_drops, (min(loo), max(loo)), low_pair, annual_counts


def main(path):
    groups, clan_size, missing_clan, candidate_rows, classes, tied, mismatches = load(path)
    print(f"input candidates={candidate_rows}, missing clan={missing_clan}, date classes={dict(classes)}, year mismatches={mismatches}")
    for n in LENGTHS:
        primary = calculate(groups, clan_size, n, "strict")
        fractional = calculate(groups, clan_size, n, "fractional")
        ref, balanced, annual, drop, loo, low_pair, annual_counts = primary
        ties = tied[n]
        print(f"{n}: unique={float(ref):.6f}, year={float(balanced):+.6f}, years={len(annual)}, "
              f"drop={drop}, leave-one-out=[{float(loo[0]):+.6f},{float(loo[1]):+.6f}], "
              f"ties={ties}, fractional-year={float(fractional[1]):+.6f}, "
              f"lowest-pair={low_pair[1]}+{low_pair[2]}:{float(low_pair[0]/2):+.6f} "
              f"n={annual_counts[low_pair[1]]}+{annual_counts[low_pair[2]]}")
        want_ref, want_balanced, want_years, want_drop = EXPECTED[n]
        assert abs(float(ref) - want_ref) < 0.0000005
        assert abs(float(balanced) - want_balanced) < 0.0000005
        assert len(annual) == want_years and drop == want_drop
    assert missing_clan == 346 and mismatches == 0
    print("Independent exact source-row and adversarial-subset check passed.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -I experiments/rhythm-universals/year_balance_check.py S02.csv")
    main(sys.argv[1])
