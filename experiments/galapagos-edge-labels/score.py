import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from random import Random
from statistics import mean

DIGEST = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"


@dataclass(frozen=True)
class Coda:
    day: date
    number: int
    codes: str
    gaps: tuple[Decimal, ...]
    minority: str
    index: int

    @property
    def size(self):
        return len(self.codes)


def read_calls(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("S03 input hash does not match the registered release")

    exclusions = Counter()
    candidates = []
    with path.open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            try:
                day = date.fromisoformat(row["date"].strip())
                number = int(row["codanum"])
            except ValueError:
                exclusions["date or ID"] += 1
                continue
            if day.year != 2023 or number < 0:
                exclusions["date or ID"] += 1
                continue
            candidates.append((day, number, row))

    keys = Counter((day, number) for day, number, _ in candidates)
    audit = Counter()
    calls = []
    for day, number, row in candidates:
        if keys[day, number] > 1:
            exclusions["duplicate key"] += 1
            continue
        codes = row["autovpkcodastr"].strip().lower()
        if len(codes) < 3 or set(codes) - {"a", "i"}:
            exclusions["code"] += 1
            continue
        fields = [row[f"ICI{i}"].strip() for i in range(1, 26)]
        expected = len(codes) - 1
        if expected > 25 or not all(fields[:expected]) or any(fields[expected:]):
            exclusions["gaps"] += 1
            continue
        try:
            gaps = tuple(Decimal(value) for value in fields[:expected])
        except InvalidOperation:
            exclusions["gaps"] += 1
            continue
        if not all(gap.is_finite() and gap > 0 for gap in gaps):
            exclusions["gaps"] += 1
            continue

        mixed = len(set(codes)) == 2
        status = "mixed" if mixed else "uniform"
        reconstructed = "?" if mixed else codes[0]
        agrees = row["autovbycoda"].strip().lower() == reconstructed
        audit[status, agrees] += 1
        if not mixed or min(codes.count("a"), codes.count("i")) != 1:
            exclusions["no singleton minority"] += 1
            continue
        minority = min("ai", key=codes.count)
        calls.append(Coda(day, number, codes, gaps, minority, codes.index(minority)))
    return sorted(calls, key=lambda call: (call.day, call.number)), exclusions, audit


def day_groups(calls):
    return [list(group) for _, group in groupby(calls, key=lambda call: call.day)]


def risks(size, index):
    if index in (0, size - 1):
        return 0.5, 0.0
    return 0.0, 1 / (size - 2)


def summarize(groups):
    rows = []
    for group in groups:
        edge, interior = map(mean, zip(*(risks(call.size, call.index) for call in group)))
        first = mean(call.index == 0 for call in group)
        last = mean(call.index == call.size - 1 for call in group)
        rows.append((edge, interior, edge - interior, first, last))
    return rows


def resample(day_differences):
    rng = Random(8621)
    count = len(day_differences)
    replicates = sorted(
        mean(day_differences[rng.randrange(count)] for _ in range(count))
        for _ in range(10_000)
    )
    return replicates[249], replicates[9749]


def conditional_tail(groups, observed):
    rng = Random(8622)
    trials = 9_999
    cutoff = observed - 1e-12
    prepared = [[(call.size, 1 / (call.size - 2)) for call in group] for group in groups]
    tail = 0
    for _ in range(trials):
        trial = sum(
            sum(
                0.5 if rng.randrange(size) in (0, size - 1) else -interior
                for size, interior in group
            ) / len(group)
            for group in prepared
        ) / len(prepared)
        tail += trial >= cutoff
    return tail, (1 + tail) / (trials + 1)


def collapse_copies(calls):
    retained = {}
    for call in calls:
        retained.setdefault((call.day, call.codes, call.gaps), call)
    return list(retained.values())


def write_cases(path, calls):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("date", "codanum", "size", "minority_code", "click_index", "position"))
        for call in calls:
            position = "interior"
            if call.index == 0:
                position = "first"
            elif call.index == call.size - 1:
                position = "last"
            writer.writerow((call.day, call.number, call.size, call.minority, call.index + 1, position))


def main():
    parser = argparse.ArgumentParser(description="Endpoint sensitivity of S03 spectral codes")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--private-cases", type=Path, help="Optional local-only case ledger")
    args = parser.parse_args()
    if args.private_cases and args.private_cases.resolve() == args.input.resolve():
        parser.error("Case ledger must be separate from the pinned input")
    calls, exclusions, audit = read_calls(args.input)
    groups = day_groups(calls)
    print("exclusions:", dict(exclusions))
    print("audit (status, agrees):", dict(sorted(audit.items())))
    print(f"support: {len(calls)} calls, {len(groups)} dates")
    if args.private_cases:
        write_cases(args.private_cases, calls)
    if not groups:
        print("verdict: insufficient support")
        return

    day_rows = summarize(groups)
    edge, interior, difference, first, last = map(mean, zip(*day_rows))
    print(f"endpoint={edge:.9f} interior={interior:.9f} difference={difference:+.9f}")
    print(f"first-only={first:.9f} last-only={last:.9f}")
    counts = Counter("first" if c.index == 0 else "last" if c.index == c.size - 1 else "interior"
                     for c in calls)
    print("minority positions:", dict(sorted(counts.items())))
    print("date,n,endpoint,interior,difference")
    for group, (day_edge, day_interior, day_difference, _, _) in zip(groups, day_rows):
        print(f"{group[0].day},{len(group)},{day_edge:.9f},{day_interior:.9f},{day_difference:+.9f}")
    for code in "ai":
        subset = [call for call in calls if call.minority == code]
        if subset:
            rows = summarize(day_groups(subset))
            print(f"minority {code}: {len(subset)} calls, {len(rows)} dates, "
                  f"difference={mean(row[2] for row in rows):+.9f}")
    collapsed = collapse_copies(calls)
    collapsed_rows = summarize(day_groups(collapsed))
    print(f"unique vectors: {len(collapsed)} calls, "
          f"difference={mean(row[2] for row in collapsed_rows):+.9f}")
    if len(calls) < 100 or len(groups) < 15:
        print("verdict: insufficient support")
        return

    day_differences = [row[2] for row in day_rows]
    lower, upper = resample(day_differences)
    omissions = [mean(day_differences[:i] + day_differences[i + 1:])
                 for i in range(len(day_differences))]
    print(f"bootstrap=[{lower:+.9f}, {upper:+.9f}] "
          f"date omissions=[{min(omissions):+.9f}, {max(omissions):+.9f}]")
    tail, reference = conditional_tail(groups, difference)
    print(f"conditional reference: {tail}/9999 at least observed, p={reference:.4f}")
    if difference >= 0.10 and lower > 0 and min(omissions) > 0:
        verdict = "material endpoint excess"
    elif upper < 0.10:
        verdict = "material endpoint excess ruled out"
    else:
        verdict = "inconclusive"
    print(f"verdict: {verdict}")


if __name__ == "__main__":
    main()
