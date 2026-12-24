"""Frozen W04 reproduction on historical Caribbean IDcall annotations."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

SHA256 = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
OPENING_MIN = Decimal("0.220")
GAP3_MIN = Decimal("0.015")
GAP3_MAX = Decimal("0.160")
PEER_FACTOR = Decimal("1.15")


@dataclass(frozen=True)
class Coda:
    row: int
    date: str
    year: int
    group: str
    codanum: str
    nclicks: int
    gaps: tuple[Decimal, ...]
    sharp: bool

    @property
    def reached7(self):
        return int(self.nclicks >= 7)

    @property
    def key(self):
        return f"{self.date}:{self.group}:{self.codanum}"


@dataclass(frozen=True)
class Case:
    sharp: Coda
    peers: tuple[Coda, ...]
    expected: Fraction


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("IDcall CSV differs from the pinned OSF version 2")
    counts = Counter()
    codas = []
    seen = {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), 2):
            if row["recloc"] != "CAR" or int(row["year"]) > 1995:
                continue
            counts["archive_rows"] += 1
            key = row["date"], row["grpvar"], row["codanum"]
            signature = row["nclicks"], tuple(row[f"ICI{i}"] for i in range(1, 31))
            if key in seen:
                if seen[key] != signature:
                    raise ValueError(f"Conflicting duplicate archive key: {key}")
                counts["identical_duplicates"] += 1
                continue
            seen[key] = signature
            try:
                nclicks = int(row["nclicks"])
                gaps = tuple(Decimal(row[f"ICI{i}"] or "0") for i in range(1, 31))
            except Exception:
                counts["malformed"] += 1
                continue
            if nclicks < 4:
                counts["fewer_than_four_clicks"] += 1
                continue
            internal = gaps[:nclicks - 1]
            if (not all(gap > 0 and gap.is_finite() for gap in internal)
                    or sum(gap != 0 for gap in gaps) != nclicks - 1):
                counts["invalid_intervals"] += 1
                continue
            counts["valid_calls"] += 1
            first, second, third = internal[:3]
            if not (first >= OPENING_MIN and second >= OPENING_MIN
                    and GAP3_MIN <= third < GAP3_MAX):
                continue
            sharp = 3 * third < (first + second) / 2
            counts["sharp" if sharp else "mild"] += 1
            codas.append(Coda(
                row=row_number,
                date=row["date"],
                year=int(row["year"]),
                group=row["grpvar"],
                codanum=row["codanum"],
                nclicks=nclicks,
                gaps=internal,
                sharp=sharp,
            ))
    return codas, counts


def match(codas, same_group=False):
    sharp = sorted((coda for coda in codas if coda.sharp), key=lambda coda: coda.row)
    mild = [coda for coda in codas if not coda.sharp]
    cases = []
    for case in sharp:
        options = []
        for peer in mild:
            if peer.date != case.date or (same_group and peer.group != case.group):
                continue
            if any(max(a, b) / min(a, b) > PEER_FACTOR
                   for a, b in zip(case.gaps[:2], peer.gaps[:2])):
                continue
            distance = sum(math.log(float(a / b)) ** 2
                           for a, b in zip(case.gaps[:2], peer.gaps[:2]))
            options.append((distance, peer.row, peer))
        peers = tuple(item[-1] for item in sorted(options)[:3])
        expected = Fraction(sum(peer.reached7 for peer in peers), len(peers)) if peers else Fraction(0)
        cases.append(Case(case, peers, expected))
    return cases


def summarize(cases):
    matched = [case for case in cases if case.peers]
    observed = sum(case.sharp.reached7 for case in matched)
    expected = sum((case.expected for case in matched), Fraction(0))
    difference = Fraction(observed) - expected
    dates = defaultdict(lambda: [0, Fraction(0)])
    for case in matched:
        dates[case.sharp.date][0] += case.sharp.reached7
        dates[case.sharp.date][1] += case.expected
    differences = {date: values[0] - values[1] for date, values in dates.items()}
    if len(matched) < 10 or len(dates) < 4:
        verdict = "underpowered"
    elif difference <= 1 or Fraction(observed) <= Fraction(5, 4) * expected:
        verdict = "failed"
    else:
        largest = min(differences, key=lambda date: (-differences[date], date))
        remaining = difference - differences[largest]
        positive = sum(value > 0 for value in differences.values())
        negative = sum(value < 0 for value in differences.values())
        reproduces = (observed >= 2 * expected and difference >= 3
                      and remaining > 0 and positive > negative)
        verdict = "reproduces" if reproduces else "inconclusive"
    return matched, observed, expected, difference, dates, differences, verdict


def bootstrap_interval(differences):
    dates = sorted(differences)
    if not dates:
        return Fraction(0), Fraction(0)
    rng = random.Random(20261220)
    draws = []
    for _ in range(10000):
        sampled = [dates[rng.randrange(len(dates))] for _ in dates]
        draws.append(sum((differences[date] for date in sampled), Fraction(0)))
    draws.sort()
    return draws[249], draws[9749]


def write_csv(path, cases):
    fields = ["source_row", "date", "year", "grpvar", "codanum", "gap1", "gap2", "gap3",
              "nclicks", "reached7", "peer_rows", "peer_outcomes", "expected_numerator",
              "expected_denominator"]
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for case in cases:
            row = {
                "source_row": case.sharp.row,
                "date": case.sharp.date,
                "year": case.sharp.year,
                "grpvar": case.sharp.group,
                "codanum": case.sharp.codanum,
                "gap1": case.sharp.gaps[0],
                "gap2": case.sharp.gaps[1],
                "gap3": case.sharp.gaps[2],
                "nclicks": case.sharp.nclicks,
                "reached7": case.sharp.reached7,
                "peer_rows": ";".join(str(peer.row) for peer in case.peers),
                "peer_outcomes": ";".join(str(peer.reached7) for peer in case.peers),
                "expected_numerator": case.expected.numerator,
                "expected_denominator": case.expected.denominator,
            }
            writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_input", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--group", action="store_true", help="Require mild peers to share grpvar")
    args = parser.parse_args()
    codas, counts = load(args.csv_input)
    cases = match(codas, same_group=args.group)
    matched, observed, expected, difference, dates, differences, verdict = summarize(cases)
    low, high = bootstrap_interval(differences)
    print(f"Archive: {counts['archive_rows']} rows; valid={counts['valid_calls']}; "
          f"sharp={counts['sharp']}; mild={counts['mild']}; exclusions={dict(counts)}")
    print(f"Matched sharp: {len(matched)}/{len(cases)} on {len(dates)} dates; abstained={len(cases)-len(matched)}")
    label = "Same-grpvar sensitivity" if args.group else "Primary"
    print(f"{label}: {observed}/{len(matched)} vs {float(expected):.4f} expected; "
          f"O-E={float(difference):+.4f}; verdict={verdict}")
    print(f"Whole-date bootstrap 95% descriptive interval: [{float(low):+.4f}, {float(high):+.4f}]")
    for date in sorted(dates):
        observed_date, expected_date = dates[date]
        remaining = difference - differences[date]
        print(f"  {date}: {observed_date} vs {float(expected_date):.4f}; "
              f"difference={float(differences[date]):+.4f}; leave-out={float(remaining):+.4f}; "
              f"groups={sorted({c.sharp.group for c in matched if c.sharp.date == date})}")
    sharp = [coda for coda in codas if coda.sharp]
    mild = [coda for coda in codas if not coda.sharp]
    print(f"Raw seven-click: sharp={sum(c.reached7 for c in sharp)}/{len(sharp)}; "
          f"mild={sum(c.reached7 for c in mild)}/{len(mild)}")
    years = defaultdict(lambda: [0, 0, 0, 0])
    for coda in codas:
        values = years[coda.year]
        index = 0 if coda.sharp else 2
        values[index] += coda.reached7
        values[index + 1] += 1
    for year in sorted(years):
        sharp_hit, sharp_n, mild_hit, mild_n = years[year]
        print(f"  {year}: sharp={sharp_hit}/{sharp_n}; mild={mild_hit}/{mild_n}")
    if args.details:
        for case in cases:
            print(f"CASE {case.sharp.row}; {case.sharp.key}; n={case.sharp.nclicks}; "
                  f"hit={case.sharp.reached7}; expected={case.expected}; "
                  f"peers={[(peer.row, peer.reached7) for peer in case.peers]}")
    if args.csv:
        write_csv(args.csv, cases)


if __name__ == "__main__":
    main()
