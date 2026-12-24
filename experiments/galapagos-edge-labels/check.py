import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from pathlib import Path


def verify(input_path):
    digest = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
    if sha256(input_path.read_bytes()).hexdigest() != digest:
        raise SystemExit("Unexpected S03 input")
    with input_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        rows = [dict(zip(header, values)) for values in reader]

    identified = []
    for row in rows:
        try:
            day = date.fromisoformat(row["date"].strip())
            number = int(row["codanum"])
        except ValueError:
            continue
        if day.year == 2023 and number >= 0:
            identified.append((day, number, row))

    multiplicity = Counter((day, number) for day, number, _ in identified)
    days = defaultdict(list)
    flips = Counter()
    audit = Counter()
    for day, number, row in identified:
        codes = row["autovpkcodastr"].strip().lower()
        if multiplicity[day, number] != 1 or len(codes) < 3 or set(codes) - set("ai"):
            continue
        measured = set()
        malformed = False
        for index in range(1, 26):
            item = row[f"ICI{index}"].strip()
            if item:
                try:
                    decimal = Decimal(item)
                    if not decimal.is_finite() or decimal <= 0:
                        malformed = True
                except InvalidOperation:
                    malformed = True
                measured.add(index)
        if malformed or measured != set(range(1, len(codes))):
            continue

        letters = set(codes)
        mixed = len(letters) == 2
        expected = "?" if mixed else codes[0]
        audit[mixed, row["autovbycoda"].strip().lower() == expected] += 1
        if not mixed:
            continue
        uniform = [
            len(set(codes[:index] + codes[index + 1:])) == 1
            for index in range(len(codes))
        ]
        if sum(uniform) != 1:
            continue
        flips["first"] += uniform[0]
        flips["last"] += uniform[-1]
        flips["interior"] += sum(uniform[1:-1])
        days[day].append((
            Fraction(uniform[0] + uniform[-1], 2),
            Fraction(sum(uniform[1:-1]), len(codes) - 2),
        ))

    estimates = [
        [sum(column) / len(group) for column in zip(*group)]
        for group in days.values()
    ]
    edge, interior = [sum(column) / len(estimates) for column in zip(*estimates)]
    count = sum(map(len, days.values()))
    assert sum(flips.values()) == count
    assert (count, len(days)) == (169, 23)
    assert flips == {"first": 59, "last": 46, "interior": 64}
    assert audit == {(False, True): 372, (True, True): 313}
    assert f"{float(edge):.9f}" == "0.332991735"
    assert f"{float(interior):.9f}" == "0.127613566"
    assert f"{float(edge - interior):.9f}" == "0.205378169"
    print(f"literal deletions: {count} calls on {len(days)} dates, {dict(flips)}")
    print(f"endpoint={float(edge):.9f} interior={float(interior):.9f} "
          f"difference={float(edge - interior):+.9f}")
    print(f"archive agreement (mixed, agrees): {dict(sorted(audit.items()))}")


def main():
    parser = argparse.ArgumentParser(description="Independent literal-deletion recount")
    parser.add_argument("--input", required=True, type=Path)
    verify(parser.parse_args().input)


if __name__ == "__main__":
    main()
