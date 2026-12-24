"""Bound how one added endpoint mark per coda changes W01 advance scores."""

import argparse
import csv
import hashlib
import io
import json
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TABLE = "experiments/runs/2026-12-20-w01-advance-warning/by-date.csv"
F03 = "theories/failed/one-click-left.md"
DIGESTS = {
    TABLE: "2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f",
    F03: "5b64bb9fdbfd062982bc6d1e984cbb4c6a270381d4634b1e890ad2b31e9641c5",
}


@dataclass(frozen=True)
class Day:
    date: str
    eligible: int
    advance: int
    terminal: int
    early: int
    abstain: int


def read_pinned(path):
    data = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != DIGESTS[path]:
        raise ValueError(f"Changed input: {path}")
    return data.decode("utf-8")


def read_archives():
    archives = defaultdict(list)
    for row in csv.DictReader(io.StringIO(read_pinned(TABLE))):
        if row["source"] not in {"S01", "S02"}:
            continue
        date = row["date"]
        counts = [int(row[key]) for key in ("eligible", "advance", "terminal", "early", "abstain")]
        if min(counts) < 0 or counts[0] <= 0 or counts[0] != sum(counts[1:]):
            raise ValueError(f"Invalid categories: {date}")
        archives[row["source"]].append(Day(date, *counts))

    f03 = read_pinned(F03)
    two_left = {}
    for source, label in (("S01", "Dominica development"), ("S02", "Main Pacific")):
        days = archives[source]
        expected_dates = 5 if source == "S01" else 56
        if len(days) != expected_dates or len({day.date for day in days}) != len(days):
            raise ValueError(f"Unexpected dates for {source}")
        line = next(row for row in f03.splitlines() if row.startswith(f"| [{label}]"))
        zero, one, two, early = map(int, line.strip("|").split("|")[1:])
        categories = [sum(getattr(day, key) for day in days) for key in ("terminal", "advance", "early")]
        if categories != [zero, one + two, early]:
            raise ValueError(f"F03 and advance-warning table disagree: {source}")
        two_left[source] = two
    return archives, two_left


def panel(days, two_left, omitted):
    retained = [day for day in days if day.date not in omitted]
    weights = {
        day.date: Fraction(1, len(retained) * day.eligible) if day.date not in omitted else Fraction(0)
        for day in days
    }
    advances = sorted(weights[day.date] for day in days for _ in range(day.advance))
    terminals = sorted(weights[day.date] for day in days for _ in range(day.terminal))
    return {
        "eligible": sum(day.eligible for day in retained),
        "advance": sum(advances),
        "terminal": terminals,
        "two_min": advances[:two_left],
        "two_max": advances[-two_left:],
    }


def prefix(weights):
    return [Fraction(0)] + list(accumulate(sorted((w for w in weights if w), reverse=True)))


def threshold(gap, weights):
    return next((count for count, gain in enumerate(prefix(weights)) if gain >= gap), None)


def frontier(gap, left, right):
    """Pacific repairs needed for each available budget of Dominica repairs."""
    pacific = prefix(right)
    return [
        next((count for count, saved in enumerate(pacific) if gain + saved >= gap), None)
        for gain in prefix(left)
    ]


def probability(gap, gain):
    if gain <= 0:
        return None
    ratio = gap / gain
    return ratio if ratio <= 1 else None


def score(archives, two_left, omitted):
    dom, pac = (panel(archives[source], two_left[source], omitted) for source in ("S01", "S02"))
    gap = dom["advance"] - pac["advance"]
    if gap <= 0:
        raise ValueError("Expected a positive original gap.")
    targeted = {}
    independent = {}
    for label, dom_two, pac_two in (
        ("favorable", dom["two_max"], pac["two_min"]),
        ("least_favorable", dom["two_min"], pac["two_max"]),
    ):
        dom_saved = sum(dom_two)
        pac_saved = sum(pac["terminal"])
        targeted[label] = {
            "remaining": [gap - dom_saved, gap - pac_saved, gap - dom_saved - pac_saved],
            "minimum": [
                threshold(gap, dom_two),
                threshold(gap, pac["terminal"]),
                threshold(gap, dom_two + pac["terminal"]),
            ],
            "frontier": frontier(gap, dom_two, pac["terminal"]),
        }

        # For separate rates, zero lies on dom_gain*p_dom + pac_gain*p_pac = gap.
        dom_gain = dom_saved - sum(dom["terminal"])
        pac_gain = pac_saved - sum(pac_two)
        independent[label] = {
            "gain_per_rate": [dom_gain, pac_gain],
            "minimum_rate": [
                probability(gap, dom_gain),
                probability(gap, pac_gain),
                probability(gap, dom_gain + pac_gain),
            ],
            "minimum_any_expected_gap": gap - max(0, dom_gain) - max(0, pac_gain),
        }
    return {
        "omitted": sorted(omitted),
        "eligible": [dom["eligible"], pac["eligible"]],
        "advance_rate": [dom["advance"], pac["advance"]],
        "gap": gap,
        "targeted": targeted,
        "independent": independent,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true", help="include all date deletions and category support")
    arguments = parser.parse_args()
    archives, two_left = read_archives()
    busiest = [
        min(days, key=lambda day: (-day.eligible, day.date)).date for days in archives.values()
    ]
    omissions = [set(), *({date} for date in busiest), set(busiest)]
    detail = {day.date: score(archives, two_left, {day.date}) for days in archives.values() for day in days}
    endpoints = ("favorable", "least_favorable")
    metrics = ("Dominica", "Pacific", "pooled")
    deletion_ranges = {}
    deletion_rate_ranges = {}
    for label in endpoints:
        deletion_ranges[label] = {}
        deletion_rate_ranges[label] = {}
        for index, metric in enumerate(metrics):
            counts = [result["targeted"][label]["minimum"][index] for result in detail.values()]
            finite = [count for count in counts if count is not None]
            deletion_ranges[label][metric] = {
                "minimum_range": [min(finite), max(finite)] if finite else None,
                "infeasible_dates": counts.count(None),
            }

            rates = [
                result["independent"][label]["minimum_rate"][index] for result in detail.values()
            ]
            feasible = [rate for rate in rates if rate is not None]
            rate_metric = "common" if metric == "pooled" else metric
            deletion_rate_ranges[label][rate_metric] = {
                "minimum_range": [min(feasible), max(feasible)] if feasible else None,
                "infeasible_dates": rates.count(None),
            }

    output = {
        "panels": [score(archives, two_left, omitted) for omitted in omissions],
        "deletion_gap_range": [min(result["gap"] for result in detail.values()), max(result["gap"] for result in detail.values())],
        "deletion_targeted_summary": deletion_ranges,
        "deletion_independent_summary": deletion_rate_ranges,
    }
    if arguments.details:
        output["single_date_deletions"] = detail
        output["date_support"] = {key: [day.__dict__ for day in days] for key, days in archives.items()}
    print(json.dumps(output, indent=2, default=str))


if __name__ == "__main__":
    main()
