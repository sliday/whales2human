"""Reproduce W01 on retagged Dominica annotations using the launch opening rule."""
import argparse
import csv
import hashlib
import importlib.util
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("launch_closing", Path(__file__).with_name("closing.py"))
LAUNCH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LAUNCH)
DATES = LAUNCH.DATES
opening = LAUNCH.opening

SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Call:
    row: int
    date: str
    tag: str
    gaps: tuple[float, ...]
    pace: float


@dataclass(frozen=True)
class Forecast:
    call: Call
    k: int
    remaining: int
    hit: bool
    controls: tuple[tuple[Call, int], ...]
    expected: Fraction


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Retagged CSV differs from the pinned Assayag et al. release")
    counts = Counter()
    groups = defaultdict(list)
    seen = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            if tag not in DATES or int(row["nClicks"]) < 9:
                continue
            counts["rows_ge9"] += 1
            nclicks = int(row["nClicks"])
            if any(row.get(f"ICI{i}") in (None, "") for i in range(1, nclicks)):
                counts["missing_ici_column"] += 1
                continue
            gaps = [float(row[f"ICI{i}"]) for i in range(1, nclicks)]
            if any(gap <= 0 for gap in gaps):
                counts["nonpositive_internal_gap"] += 1
                continue
            date = DATES[tag]
            previous = seen[date, len(gaps)]
            if any(tag != other and max(abs(a - b) for a, b in zip(gaps, old)) < .002
                   for other, old in previous):
                counts["duplicate_views"] += 1
                continue
            previous.append((tag, gaps))
            if opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
                continue
            gaps = [round(gap, 7) for gap in gaps]
            pace = opening(gaps)
            if pace is None:
                continue
            counts["eligible"] += 1
            groups[date].append(Call(row_number, date, tag, tuple(gaps), pace))
    return groups, counts


def forecasts(groups, counts):
    result = []
    for date in sorted(groups):
        for call in groups[date]:
            k = next((i + 1 for i in range(7, len(call.gaps)) if call.gaps[i] >= .100), None)
            if k is None:
                counts["no_forecast"] += 1
                continue
            counts["forecasts"] += 1
            remaining = len(call.gaps) - k
            elapsed = sum(call.gaps[:k])
            options = []
            for control in groups[date]:
                if len(control.gaps) < k or max(control.gaps[7:k]) >= .100:
                    continue
                dt = abs(sum(control.gaps[:k]) - elapsed)
                dp = abs(control.pace - call.pace)
                if dt <= .100 and dp <= .010:
                    options.append((dt + 4 * dp, control, len(control.gaps) - k))
            nearest = sorted(options, key=lambda option: option[0])[:3]
            controls = tuple((control, left) for _, control, left in nearest)
            expected = Fraction(sum(left <= 2 for _, left in controls), len(controls)) if controls else Fraction(0)
            if controls:
                counts["matched"] += 1
            else:
                counts["abstained_no_control"] += 1
            result.append(Forecast(call, k, remaining, remaining <= 2, controls, expected))
    return result


def summarize(rows):
    matched = [row for row in rows if row.controls]
    observed = sum(row.hit for row in matched)
    expected = sum((row.expected for row in matched), Fraction(0))
    difference = Fraction(observed) - expected
    dates = defaultdict(lambda: [0, 0, Fraction(0)])
    for row in matched:
        values = dates[row.call.date]
        values[0] += 1
        values[1] += row.hit
        values[2] += row.expected
    differences = {date: values[1] - values[2] for date, values in dates.items()}
    advantage = difference / len(matched) if matched else Fraction(0)
    if len(matched) < 30 or len(dates) < 4:
        verdict = "underpowered"
    elif difference <= 0 or advantage <= 0:
        verdict = "failed"
    else:
        reproduces = (difference >= 5 and advantage >= Fraction(1, 10)
                      and sum(value > 0 for value in differences.values()) >
                      sum(value < 0 for value in differences.values())
                      and all(difference - value > 0 for value in differences.values()))
        verdict = "reproduces" if reproduces else "inconclusive"
    if differences:
        names = sorted(differences)
        values = [differences[name] for name in names]
        tail = sum(sum(sign * value for sign, value in zip(signs, values)) >= difference
                   for signs in product((-1, 1), repeat=len(values)))
        sign_flip = Fraction(tail, 2 ** len(values))
    else:
        sign_flip = Fraction(1)
    return matched, observed, expected, difference, advantage, dates, differences, verdict, sign_flip


def bootstrap(differences):
    names = sorted(differences)
    if not names:
        return Fraction(0), Fraction(0)
    rng = random.Random(20261220)
    draws = []
    for _ in range(10000):
        sampled = [names[rng.randrange(len(names))] for _ in names]
        draws.append(sum((differences[name] for name in sampled), Fraction(0)))
    draws.sort()
    return draws[249], draws[9749]


def write_csv(path, rows):
    fields = ["source_row", "date", "tag", "k", "remaining", "hit", "control_rows",
              "control_remaining", "expected_numerator", "expected_denominator"]
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "source_row": row.call.row,
                "date": row.call.date,
                "tag": row.call.tag,
                "k": row.k,
                "remaining": row.remaining,
                "hit": int(row.hit),
                "control_rows": ";".join(str(control.row) for control, _ in row.controls),
                "control_remaining": ";".join(str(left) for _, left in row.controls),
                "expected_numerator": row.expected.numerator,
                "expected_denominator": row.expected.denominator,
            })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_input", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    groups, counts = load(args.csv_input)
    rows = forecasts(groups, counts)
    matched, observed, expected, difference, advantage, dates, differences, verdict, sign_flip = summarize(rows)
    low, high = bootstrap(differences)
    remaining = Counter(min(3, row.remaining) for row in rows)
    print(f"Retagged: {counts['eligible']} eligible; {counts['no_forecast']} no forecast; "
          f"{sum(row.hit for row in rows)}/{len(rows)} within two on {len(groups)} dates")
    print(f"Remaining clicks [0,1,2,3+]: {[remaining[i] for i in range(4)]}; exclusions={dict(counts)}")
    print(f"Matched: {observed}/{len(matched)} vs {float(expected):.4f} expected; "
          f"O-E={float(difference):+.4f}; advantage={float(advantage):+.4f}; "
          f"sign-flip p={float(sign_flip):.6f}; verdict={verdict}")
    print(f"Whole-date bootstrap 95% descriptive interval: [{float(low):+.4f}, {float(high):+.4f}]")
    date_observed = []
    date_expected = []
    for date in sorted(dates):
        n, hits, reference = dates[date]
        date_observed.append(Fraction(hits, n))
        date_expected.append(reference / n)
        print(f"  {date}: {hits}/{n} vs {float(reference):.4f}; "
              f"difference={float(differences[date]):+.4f}; "
              f"leave-out={float(difference-differences[date]):+.4f}")
    if dates:
        print(f"Equal-date fractions: observed={float(sum(date_observed)/len(dates)):.4f}; "
              f"expected={float(sum(date_expected)/len(dates)):.4f}")
    if args.details:
        for row in rows:
            print(f"CASE {row.call.row}; {row.call.date}; {row.call.tag}; k={row.k}; "
                  f"remaining={row.remaining}; hit={int(row.hit)}; expected={row.expected}; "
                  f"controls={[(control.row, left) for control, left in row.controls]}")
    if args.csv:
        write_csv(args.csv, rows)


if __name__ == "__main__":
    main()
