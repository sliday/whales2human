"""Recount date shares and check the registered tipping point independently."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction as Q
import hashlib
from itertools import accumulate
import json
from pathlib import Path
from random import Random
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def check_version(path, expected):
    with path.open("rb") as data:
        actual = hashlib.file_digest(data, "sha256").hexdigest()
    assert actual == expected, path.name


def recount(modern, historical):
    check_version(modern, "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d")
    check_version(historical, "503c982ccb7ee25097d26415f39f8c3d7edb9f255d3a73b0a2308d2b3b7d2709")
    short, total = Counter(), Counter()
    with modern.open(encoding="utf-8-sig", newline="") as data:
        reader = csv.reader(data)
        header = next(reader)
        first = header.index("ICI1")
        date_column = header.index("date")
        assert header[first:first + 25] == [f"ICI{k}" for k in range(1, 26)]
        for row in reader:
            day = date.fromisoformat(row[date_column])
            final = max((k for k, value in enumerate(row[first:first + 25], 1)
                         if Q(value or "0")), default=0)
            if final:
                total[day] += 1
                if final <= 4:
                    short[day] += 1
    modern_counts = [(short[day], total[day]) for day in sorted(total)]
    history_counts = []
    blocks = defaultdict(list)
    with historical.open(encoding="utf-8-sig", newline="") as data:
        for row in sorted(csv.DictReader(data), key=lambda row: row["date"]):
            count = sum(map(int, (row["n2"], row["n3"], row["n4"], row["n5"])))
            n = int(row["n"])
            history_counts.append((count, n))
            blocks[row["date"][:4]].append(Q(count, n))
    return modern_counts, history_counts, list(blocks.values())


def extremes(shares, factor):
    """A vertex has floor(D/(R+1)) saturated weights and one fractional weight."""
    ordered = sorted(shares)
    d = len(ordered)
    full, partial = divmod(d / (factor + 1), 1)
    totals = sum(ordered)
    prefix = [Q(0), *accumulate(ordered)]
    start = totals / (d * factor)
    extra = (factor - 1 / factor) / d
    low = start + extra * (prefix[full] + partial * ordered[full])
    high = start + extra * (totals - prefix[d - full] + partial * ordered[d - full - 1])
    return low, high


def gap(modern, historical, factor):
    return extremes(modern, factor)[0] - extremes(historical, factor)[1]


def verify_bracket(modern, historical, result):
    bracket = result["bracket"]
    if bracket is None:
        limit = min(modern) - max(historical)
        assert gap(modern, historical, Q(1)) > 0 and limit >= 0
        assert result["limit"] == ("zero" if limit == 0 else "positive")
        return
    lower, upper = map(Q, bracket)
    if lower == upper:
        assert lower == 1 and gap(modern, historical, Q(1)) <= 0
    else:
        assert 1 <= lower < upper and upper - lower <= Q(1, 10**6)
        assert gap(modern, historical, lower) > 0 >= gap(modern, historical, upper)


def check_deletions(panels, result):
    gaps = [gap(modern, historical, Q(2)) for modern, historical in panels]
    assert result["count"] == len(gaps)
    assert list(map(Q, result["twofold_gap_range"])) == [min(gaps), max(gaps)]
    assert result["crosses_by_twofold"] == sum(value <= 0 for value in gaps)
    limits = [min(modern) - max(historical) for modern, historical in panels
              if gap(modern, historical, Q(1)) > 0]
    assert result["infinite"] == {"zero": limits.count(0),
                                  "positive": sum(value > 0 for value in limits)}
    interval = result["finite_tipping_range_outer"]
    if interval is None:
        assert len(panels) == sum(result["infinite"].values())
        return
    lo, hi = map(Q, interval)
    finite = [(modern, historical) for modern, historical in panels
              if gap(modern, historical, Q(1)) <= 0 or min(modern) < max(historical)]
    assert lo >= 1 and hi >= lo
    assert all(gap(a, b, lo) > 0 for a, b in finite) or lo == 1
    assert all(gap(a, b, hi) <= 0 for a, b in finite)
    assert any(gap(a, b, lo + Q(1, 10**6)) <= 0 for a, b in finite)
    assert hi == 1 or any(gap(a, b, hi - Q(1, 10**6)) > 0 for a, b in finite)


def check_bootstrap(modern, blocks, actual):
    rng = Random(201)
    samples = ([], [])
    for _ in range(2000):
        a = [modern[rng.randrange(len(modern))] for _ in modern]
        b = [share for _ in blocks for share in blocks[rng.randrange(len(blocks))]]
        for factor, bucket in enumerate(samples, 1):
            bucket.append(gap(a, b, Q(factor)))
    for report, values in zip(actual, samples):
        values.sort()
        assert list(map(Q, report)) == [values[50], values[1950]]


def sums(rows):
    return [sum(col) for col in zip(*rows)] + [len(rows)]


def verify(modern_counts, history_counts, blocks, result):
    later = [Q(k, n) for k, n in modern_counts]
    earlier = [val for block in blocks for val in block]
    modern_totals, historical_totals = sums(modern_counts), sums(history_counts)
    assert modern_totals == result["modern_short_total_dates"] == [480, 687, 23]
    assert historical_totals == result["historical_short_total_dates"]
    assert historical_totals[1:] == [10598, 103]
    pooled_a = Q(*modern_totals[:2])
    pooled_b = Q(*historical_totals[:2])
    assert list(map(Q, result["pooled_shares_and_gap"])) == [pooled_a, pooled_b, pooled_a - pooled_b]
    for factor, key in [(1, "equal_date_shares_and_gap"), (2, "twofold_extremes_and_gap")]:
        a, b = extremes(later, Q(factor))[0], extremes(earlier, Q(factor))[1]
        assert list(map(Q, result[key])) == [a, b, a - b]
    assert result["twofold_can_erase"] == (gap(later, earlier, Q(2)) <= 0)
    verify_bracket(later, earlier, result["tipping"])
    verify_bracket(later, [Q(5008, 10959)], result["fixed_full_pool_tipping"])
    verify_bracket(later, [Q(677, 1000)], result["fixed_highest_clan_tipping"])
    loads = sorted(n for _, n in modern_counts)
    baseline = loads[0] * sum(later)
    # Build sorted loads by adding each load increment to the appropriate tail.
    tail_sums = [Q(0), *accumulate(sorted(later, reverse=True))]
    head_sums = [Q(0), *accumulate(sorted(later))]
    load_bounds = [(baseline + sum((loads[i] - loads[i - 1]) * sums[len(loads) - i]
                                   for i in range(1, len(loads)))) / sum(loads)
                   for sums in (head_sums, tail_sums)]
    assert list(map(Q, result["modern_load_permutation_range"])) == load_bounds
    check_deletions([(later[:i] + later[i + 1:], earlier) for i in range(len(later))],
                    result["drop_modern_date"])
    check_deletions([(later, [p for j, block in enumerate(blocks) if j != i for p in block])
                     for i in range(len(blocks))], result["drop_historical_year"])
    check_bootstrap(later, blocks, result["equal_and_twofold_bootstrap_intervals"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--galapagos", type=Path, required=True)
    parser.add_argument("--historical", type=Path,
                        default=HERE / "galapagos-ocean" / "data" / "codas.csv")
    args = parser.parse_args()
    result = json.loads(subprocess.check_output([
        sys.executable, "-I", "-X", "utf8", str(HERE / "galapagos_date_weight.py"),
        "--galapagos", str(args.galapagos), "--historical", str(args.historical),
    ], text=True, encoding="utf-8"))
    verify(*recount(args.galapagos, args.historical), result)
    print("OK: independent date recount, bounds, deletions and resampling agree")


if __name__ == "__main__":
    main()
