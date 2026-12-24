"""Score reciprocal spectral gaps on the pinned S03 export."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from functools import lru_cache
import hashlib
from io import StringIO
import json
from math import log
from pathlib import Path
from random import Random
from statistics import mean


HASH = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
GRID = 10**12
ABSENT = {"", "NA", "NaN"}


@dataclass(frozen=True)
class Coda:
    line: int
    date: str
    codes: str
    gaps: tuple


def read(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASH:
        raise ValueError("S03 SHA-256 does not match the plan")
    rows = csv.DictReader(StringIO(data.decode("utf-8-sig"), newline=""))
    keys, codas, exclusions = set(), [], {}
    for row in rows:
        line = rows.line_num
        date, coda_id = (row[field].strip() for field in ("date", "codanum"))
        if datetime.strptime(date, "%Y%m%d").strftime("%Y%m%d") != date or not coda_id:
            raise ValueError(f"Invalid key at CSV line {line}")
        if (date, coda_id) in keys:
            raise ValueError(f"Duplicate key at CSV line {line}")
        keys.add((date, coda_id))
        codes = row["autovpkcodastr"].strip()
        if not 4 <= len(codes) <= 9 or set(codes) - {"a", "i"}:
            exclusions[line] = "code length or alphabet"
            continue
        slots = [row[f"ICI{i}"].strip() for i in range(1, 26)]
        n = len(codes) - 1
        try:
            gaps = tuple(Decimal(slot) for slot in slots[:n])
        except InvalidOperation:
            gaps = ()
        if (len(gaps) != n or any(not g.is_finite() or g < Decimal(".015") for g in gaps)
                or any(slot not in ABSENT for slot in slots[n:])):
            exclusions[line] = "gap coverage"
            continue
        codas.append(Coda(line, date, codes, gaps))
    counts = Counter((c.date, c.gaps, c.codes) for c in codas)
    unique = []
    for coda in codas:
        if counts[coda.date, coda.gaps, coda.codes] == 1:
            unique.append(coda)
        else:
            exclusions[coda.line] = "repeated annotation"
    return unique, exclusions


def centered(gaps):
    gaps = [log(float(gap)) for gap in gaps]
    level = mean(gaps)
    return [gap - level for gap in gaps]


def direction_gap(codes, gaps):
    forward, back = [], []
    for x, y, gap in zip(codes, codes[1:], gaps):
        if x != y:
            (forward if x == "a" else back).append(gap)
    return mean(forward) - mean(back)


def score(codas, exclusions):
    uniform = defaultdict(lambda: defaultdict(list))
    for coda in codas:
        if len(set(coda.codes)) == 1:
            uniform[len(coda.codes), coda.codes[0]][coda.date].append(centered(coda.gaps))

    @lru_cache(maxsize=None)
    def slot_reference(date, n, endpoint):
        donors = [v for d, v in uniform[n, endpoint].items() if d != date]
        if len(donors) < 3 or sum(map(len, donors)) < 5:
            return None
        donor_means = [[mean(column) for column in zip(*day)] for day in donors]
        return tuple(mean(column) for column in zip(*donor_means))

    scores = defaultdict(list)
    details = {}
    for coda in codas:
        codes = coda.codes
        if len(set(codes)) == 1:
            exclusions[coda.line] = "uniform donor pool"
            continue
        if codes[0] != codes[-1]:
            exclusions[coda.line] = "unequal endpoints"
            continue
        donor = slot_reference(coda.date, len(codes), codes[0])
        if donor is None:
            exclusions[coda.line] = "insufficient slot reference"
            continue
        gaps = centered(coda.gaps)
        residual = [gap - usual for gap, usual in zip(gaps, donor)]
        raw = direction_gap(codes, gaps)
        observed = direction_gap(codes, residual)
        reversed_score = direction_gap(codes[::-1], residual)
        contrast = round(Decimal(str((observed - reversed_score) / 2)) * GRID)
        informative = codes != codes[::-1]
        scores[coda.date].append((raw, observed, reversed_score, contrast, informative, codes[0]))
        details[coda.line] = contrast
    return scores, details


def sign_reference(values):
    def sums(block):
        totals = [0]
        for value in block:
            totals = [total + value for total in totals] + [total - value for total in totals]
        return totals

    half = len(values) // 2
    left = sums(values[:half])
    right = sorted(sums(values[half:]))
    observed = sum(values)
    return sum(len(right) - bisect_left(right, observed - subtotal) for subtotal in left)


def aggregate(scores, details, exclusions):
    dates = sorted(scores)
    by_date = {}
    for date in dates:
        rows = scores[date]
        raw, observed, reversed_scores, contrast, informative, _ = zip(*rows)
        by_date[date] = {
            "codas": len(rows), "nonpalindromic": sum(informative),
            "positive": sum(v > 0 for v in contrast), "tie": sum(v == 0 for v in contrast),
            "raw": mean(raw), "observed": mean(observed), "reversed": mean(reversed_scores),
            "C": Fraction(sum(contrast), len(contrast)),
        }

    result = {
        "excluded": dict(sorted(Counter(exclusions.values()).items())),
        "codas": len(details), "dates": len(dates),
        "nonpalindromic": sum(day["nonpalindromic"] for day in by_date.values()),
        "nonpalindromic_dates": sum(day["nonpalindromic"] > 0 for day in by_date.values()),
        "scored_line_sha256": hashlib.sha256(
            ",".join(str(line) for line in sorted(details)).encode("ascii")
        ).hexdigest(),
    }
    if not dates:
        result["decision"] = "coverage stop"
        return result

    daily_values = [by_date[date]["C"] for date in dates]
    rng = Random(692)
    draws = sorted(mean(rng.choice(daily_values) for _ in dates) for _ in range(10000))
    total = sum(daily_values)
    omissions = [(total - value) / (len(dates) - 1) / GRID
                 for value in daily_values] if len(dates) > 1 else []
    result.update({
        name: round(mean(day[name] for day in by_date.values()), 9)
        for name in ("raw", "observed", "reversed")
    })
    c_mean = mean(daily_values) / GRID
    tail = sign_reference([round(value) for value in daily_values])
    worlds = 2**len(dates)
    result.update(
        C=round(float(c_mean), 9), sign_tail=tail, sign_total=worlds,
        date_interval=[round(float(draws[i] / GRID), 9) for i in (249, 9749)],
        omission_range=[round(float(value), 9) for value in (min(omissions), max(omissions))]
        if omissions else [],
        largest_date=max(dates, key=lambda day: by_date[day]["codas"]),
        positive=sum(day["positive"] for day in by_date.values()),
        tie=sum(day["tie"] for day in by_date.values()),
    )
    result["by_date"] = {}
    for date, day in by_date.items():
        result["by_date"][date] = dict(day, **{
            name: round(float(day[name] / GRID if name == "C" else day[name]), 9)
            for name in ("raw", "observed", "reversed", "C")
        })
    result["by_endpoint"] = {}
    for endpoint in ("a", "i"):
        stratum = [[row[3] for row in scores[date] if row[5] == endpoint] for date in dates]
        stratum = [day for day in stratum if day]
        if stratum:
            result["by_endpoint"][endpoint] = {
                "codas": sum(map(len, stratum)), "dates": len(stratum),
                "C": round(mean(mean(day) for day in stratum) / GRID, 9),
            }
    supported = (result["codas"] >= 60 and len(dates) >= 12
                 and result["nonpalindromic"] >= 40 and result["nonpalindromic_dates"] >= 10)
    positive = (c_mean >= log(1.05) and tail * 20 <= worlds
                and mean(day["observed"] for day in by_date.values()) > 0
                and omissions and min(omissions) > 0)
    result["decision"] = ("exploratory support" if positive else "unsupported") if supported else "coverage stop"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true", help="include local CSV row locators")
    args = parser.parse_args()
    codas, exclusions = read(args.csv)
    scores, details = score(codas, exclusions)
    result = aggregate(scores, details, exclusions)
    if args.details:
        result["excluded_lines"] = exclusions
        result["nonpositive_lines"] = [
            line for line, contrast in details.items() if contrast <= 0
        ]
        result["tie_lines"] = [line for line, contrast in details.items() if contrast == 0]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
