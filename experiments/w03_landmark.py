"""Recount the W03 table at one recorder deadline. Python 3.8+, no packages."""
import csv
from decimal import Decimal
from hashlib import sha256
from math import comb, prod
from pathlib import Path
from typing import NamedTuple

DIGEST = "a4b923ec4ee080973ae5c0e55dabac08e8e355743cf19eaf730cdc713c3b6a93"
T = Decimal(250)


class Pair(NamedTuple):
    date: str
    name: str
    b_start: Decimal
    a_second: Decimal
    joint: bool


def read_table():
    text = Path(__file__).with_name("paired-starts.csv").read_text(encoding="ascii")
    if sha256(text.rstrip("\n").encode()).hexdigest() != DIGEST:
        raise ValueError("Unexpected W03 table. Check input revision before scoring.")
    for r in csv.DictReader(text.splitlines()):
        lag = Decimal(r["lag_ms"])
        yield Pair(r["date"], r["earlier"] + "/" + r["later"], lag,
                   lag - Decimal(r["margin_ms"]), r["both_split"] == "1")


def errors(rows):
    counts = [0] * 4
    for p in rows:
        a, b = p.a_second > T, p.b_start <= T
        for i, guess in enumerate((False, a, b, a and b)):
            counts[i] += guess != p.joint
    return counts


def placements(rows):
    return comb(len(rows), sum(p.joint for p in rows))


def main():
    pairs = list(read_table())
    waiting = [p for p in pairs if p.a_second > T]
    dates = sorted({p.date for p in pairs})
    groups = [[p for p in waiting if p.date == d] for d in dates]
    print("Errors [always no, A waiting, B started, both]", errors(pairs))
    print("Date | n | errors | errors without date | B started / A waiting")
    for d, group in zip(dates, groups):
        day = [p for p in pairs if p.date == d]
        rest = [p for p in pairs if p.date != d]
        print(d, len(day), errors(day), errors(rest),
              f"{sum(p.b_start <= T for p in group)}/{len(group)}")
    for p in pairs:
        if (p.a_second > T) != (p.b_start <= T):
            print("Disagreement", p.name, "A2", p.a_second, "B1", p.b_start,
                  "joint", int(p.joint))
    print("Joint placements among A waiting, pooled / by date:",
          placements(waiting), prod(map(placements, groups)))
    print("Dates with both B states while A waits:",
          sum(len({p.b_start <= T for p in g}) == 2 for g in groups))

    # Each positive requires B1 <= t < A2. A negative can veto part of this interval.
    low = max(p.b_start for p in pairs if p.joint)
    high = min(p.a_second for p in pairs if p.joint)
    if low >= high or any(max(low, p.b_start) < min(high, p.a_second)
                          for p in pairs if not p.joint):
        raise ValueError("Expected a single unbroken window for this pinned table.")
    print(f"All correct in [{low}, {high}) ms, width {high - low} ms")


if __name__ == "__main__":
    main()
