"""Post-review sensitivity of T-201 date reweighting to the historical roster."""

import argparse
from collections import Counter
from datetime import date
from fractions import Fraction as Q
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
PACIFIC_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def historical_rosters(rows):
    all_short, all_total = Counter(), Counter()
    eligible_short, eligible_total = Counter(), Counter()
    frozen_short, frozen_total = Counter(), Counter()
    for row in rows:
        if row["loc"] != "GAL":
            continue
        day = date.fromisoformat(row["date"])
        last_marked_gap = max((i for i in range(1, 31) if float(row[f"ICI{i}"] or 0)),
                              default=0)
        if not last_marked_gap:
            continue
        short = last_marked_gap <= 4
        all_short[day] += short
        all_total[day] += 1
        if day.year < 1982 or day.year != int(row["year"]):
            continue
        eligible_short[day] += short
        eligible_total[day] += 1
        if row["clan_name"] != "#N/A":
            frozen_short[day] += short
            frozen_total[day] += 1
    return [{day: (shorts[day], n) for day, n in totals.items()}
            for shorts, totals in [(frozen_short, frozen_total), (eligible_short, eligible_total),
                                   (all_short, all_total)]]


def ordered_bound(shares, factor, highest):
    """Fill floor(D/(R+1)) weights to capacity and at most one partially."""
    ordered = sorted(shares, reverse=highest)
    n = len(ordered)
    k, fraction = divmod(n / (factor + 1), 1)
    return ((sum(ordered) / factor
             + (factor - 1 / factor) * (sum(ordered[:k]) + fraction * ordered[k])) / n)


def report(modern, roster):
    history = [Q(k, n) for k, n in roster.values()]

    def gap(factor):
        return ordered_bound(modern, factor, False) - ordered_bound(history, factor, True)

    low, high = Q(1), Q(2)
    if gap(low) <= 0:
        bracket = [1.0, 1.0]
    elif min(modern) >= max(history):
        bracket = None
    else:
        while gap(high) > 0:
            low, high = high, 2 * high
        while high - low > Q(1, 10**6):
            mid = (low + high) / 2
            if gap(mid) > 0:
                low = mid
            else:
                high = mid
        bracket = [float(low), float(high)]
    return {
        "short_total_dates": [sum(k for k, _ in roster.values()),
                              sum(n for _, n in roster.values()), len(roster)],
        "equal_date_gap_points": float(100 * gap(Q(1))),
        "historical_upper_twofold_percent": float(100 * ordered_bound(history, Q(2), True)),
        "twofold_gap_points": float(100 * gap(Q(2))),
        "tipping_bracket": bracket,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--galapagos", type=Path, required=True)
    parser.add_argument("--pacific", type=Path, required=True)
    args = parser.parse_args()
    frozen = runpy.run_path(str(HERE / "galapagos_date_weight.py"))
    rows = frozen["read_rows"](args.pacific, PACIFIC_SHA)
    baseline, restored, full = historical_rosters(rows)
    if baseline != frozen["historical_counts"](frozen["HISTORICAL"]):
        raise ValueError("Raw-input reconstruction of frozen date counts differs")
    modern = [Q(k, n) for k, n in frozen["modern_counts"](args.galapagos).values()]
    panels = {
        "frozen_GAL_SST": report(modern, baseline),
        "restore_unknown_clan": report(modern, restored),
        "full_201_archive": report(modern, full),
        "restore_unknown_clan_without_singletons": report(modern, {d: c for d, c in restored.items() if c[1] > 1}),
        "full_201_archive_without_singletons": report(modern, {d: c for d, c in full.items() if c[1] > 1}),
    }
    if panels["full_201_archive"]["short_total_dates"] != [5008, 10959, 123]:
        raise ValueError("Unexpected #201 historical support")
    if panels["restore_unknown_clan"]["short_total_dates"] != [4988, 10904, 121]:
        raise ValueError("Unexpected historical support after restoring unknown clans")
    print(json.dumps({
        "panels": panels,
        "modern_lower_twofold_percent": float(100 * ordered_bound(modern, Q(2), False)),
        "full_archive_singleton_dates": sorted(d.isoformat() for d, (_, n) in full.items() if n == 1),
        "full_archive_short_singletons": sum(k for k, n in full.values() if n == 1),
    }, indent=2))


if __name__ == "__main__":
    main()
