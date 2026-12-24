"""Recount the two-animals tempo step from the text of plan.md.

This program is a recount from the plan text alone. It shares no code with the
scorer. It uses the standard library only. It scores the arms ALL, OVERLAP and
SIZE for the 15 s window. It makes no bootstrap, no p-value and no control.

Usage: python3 -I check.py <path to dswp-2014-2016-retagged-maor-2025.csv>
"""

import csv
import hashlib
import io
import math
import sys
from dataclasses import dataclass
from statistics import fmean, median

SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WINDOW = 15.0  # Seconds.
MIN_CODAS = 10  # Scored codas that a day needs to count in an arm (note 3).
# The table holds decimal numbers. A value that meets a limit exactly in decimal
# must pass or fail by the plan text, not by binary rounding.
EPS = 1e-9


@dataclass
class Coda:
    """One kept row. Times and gaps are in seconds, pulse intervals in ms."""

    tag: str
    day: str
    exchange: tuple[str, ...]
    label: str
    t: float
    gaps: list[float]
    ipi: float  # Median pulse interval.
    spread: float  # Largest minus smallest pulse interval.
    z: float = 0.0


def number(text: str | None) -> float:
    """Return the number in a cell, or NaN if the cell holds no finite number."""
    try:
        value = float(text or "nan")
    except ValueError:
        return math.nan
    return value if math.isfinite(value) else math.nan


def close(a: list[float], b: list[float], limit: float) -> bool:
    """Tell if two codas have equal click count and every gap within the limit."""
    return len(a) == len(b) and all(abs(x - y) <= limit + EPS for x, y in zip(a, b))


def read_codas(path: str) -> tuple[list[Coda], int, int]:
    """Return the kept codas in file order, the rows read and the copies dropped."""
    with open(path, "rb") as handle:
        data = handle.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        hint = f"The plan names {SHA256}. Get the S19A file that the plan names."
        raise ValueError(f"'{path}' has SHA-256 {digest}. {hint}")
    codas: list[Coda] = []
    rows = copies = 0
    for row in csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")):
        rows += 1
        t, clicks = number(row["TsTo"]), number(row["nClicks"])
        tag, label, bout = (row[key].strip() for key in ("Tag", "Whale", "Bout"))
        # NaN fails every comparison. A gap that the table does not list (ICI41
        # and later) is NaN, thus it fails the 15 ms rule.
        if math.isnan(t) or not clicks >= 3 or clicks % 1 or label in ("", "NA"):
            continue
        gaps = [number(row.get(f"ICI{k}")) for k in range(1, int(clicks))]
        if not all(gap >= 0.015 - EPS for gap in gaps):
            continue
        day = tag[:-1]
        twins = [coda for coda in codas if coda.day == day and coda.tag != tag]
        if any(close(twin.gaps, gaps, 0.002) for twin in twins):
            copies += 1
            continue
        cells = [number(row.get(f"IPI{k}")) for k in range(1, 41)]
        pulses = [value for value in cells if value > 0]
        enough = len(pulses) >= 3  # Note 2: with fewer, the coda fails the limit.
        ipi = median(pulses) if enough else math.nan
        spread = max(pulses) - min(pulses) if enough else math.inf
        exchange = (tag, bout) if bout else (row["REC"].strip(),)  # Note 1.
        codas.append(Coda(tag, day, exchange, label, t, gaps, ipi, spread))
    return codas, rows, copies


def set_tempo(codas: list[Coda]) -> None:
    """Set z: ln(mean gap) minus the mean of ln(mean gap) over codas of one kind."""
    kinds: dict[tuple[bool, ...], list[Coda]] = {}
    for coda in codas:
        long_gap = 1.5 * median(coda.gaps) + EPS
        # The length of the tuple carries the click count.
        kinds.setdefault(tuple(g > long_gap for g in coda.gaps), []).append(coda)
    for members in kinds.values():
        centre = fmean(math.log(fmean(coda.gaps)) for coda in members)
        for coda in members:
            coda.z = math.log(fmean(coda.gaps)) - centre


def is_echo(a: Coda, b: Coda) -> bool:
    """Tell if two codas of one exchange are a possible echo or double entry."""
    return close(a.gaps, b.gaps, 0.005) and abs(a.t - b.t) <= 3.0 + EPS


def clicks_inside(a: Coda, b: Coda) -> int:
    """Count the clicks of a from the first to the last click of b, ends included."""
    first, last = b.t - EPS, b.t + sum(b.gaps) + EPS
    times = [a.t + sum(a.gaps[:k]) for k in range(len(a.gaps) + 1)]
    return sum(first <= time <= last for time in times)


def run_together(a: Coda, b: Coda) -> bool:
    """Tell if two codas run at the same time and are not a copy (arm OVERLAP)."""
    if close(a.gaps, b.gaps, 0.005):
        return False
    return clicks_inside(a, b) >= 2 and clicks_inside(b, a) >= 2


def sizes_differ(a: Coda, b: Coda) -> bool:
    """Tell if the pulse intervals of two codas certify two animals (arm SIZE)."""
    small, large = sorted((a.ipi, b.ipi))
    clean = a.spread <= 0.15 + EPS and b.spread <= 0.15 + EPS
    return clean and large - small >= 0.3 - EPS and small >= 0.6 * large - EPS


def score(exchange: list[Coda], arm: str) -> list[tuple[Coda, float, int]]:
    """Return every scored coda of one exchange with its step and near pairs."""
    certified = set()  # Pairs of labels with two codas that run together.
    for a in exchange if arm == "OVERLAP" else []:
        certified |= {(a.label, b.label) for b in exchange if run_together(a, b)}
    scored = []
    for i in exchange:
        steps, pairs = [], 0
        for w in sorted({coda.label for coda in exchange} - {i.label}):
            if arm == "OVERLAP" and (i.label, w) not in certified:
                continue
            near, far = [], []
            for j in exchange:
                if j.label != w or is_echo(i, j):
                    continue
                if arm == "SIZE" and not sizes_differ(i, j):
                    continue
                lag = i.t - j.t
                if abs(lag) > WINDOW + EPS:
                    far.append(abs(i.z - j.z))
                elif lag > 0:
                    near.append(abs(i.z - j.z))
            if near and far:
                steps.append(fmean(far) - fmean(near))
                pairs += len(near)
        if steps:
            scored.append((i, fmean(steps), pairs))
    return scored


def summary(days: dict[str, list[tuple[float, int]]]) -> str:
    """Format the days, scored codas, near pairs and day-equal step of some days."""
    codas = sum(len(day) for day in days.values())
    pairs = sum(near for day in days.values() for _, near in day)
    means = [fmean(step for step, _ in day) for day in days.values()]
    step = fmean(means) if means else math.nan
    return f"days {len(days):2d}  codas {codas:4d}  near pairs {pairs:5d}  step {step:+.5f}"


def main(path: str) -> None:
    """Print the recount of the three arms."""
    codas, rows, copies = read_codas(path)
    set_tempo(codas)
    exchanges: dict[tuple[str, ...], list[Coda]] = {}
    for coda in codas:
        exchanges.setdefault(coda.exchange, []).append(coda)
    groups = exchanges.values()
    echoes = sum(is_echo(a, b) for g in groups for a in g for b in g if a is not b)
    failed = rows - copies - len(codas)
    print(f"rows {rows}  failed the row rules {failed}  copies on two tags {copies}")
    days = len({coda.day for coda in codas})
    print(f"kept codas {len(codas)}  days {days}  exchanges {len(exchanges)}")
    print(f"echo pairs left out of every arm {echoes // 2}")
    for arm in ("ALL", "OVERLAP", "SIZE"):
        by_day: dict[str, list[tuple[float, int]]] = {}
        for group in groups:
            for coda, step, pairs in score(group, arm):
                by_day.setdefault(coda.day, []).append((step, pairs))
        counted = {d: v for d, v in by_day.items() if len(v) >= MIN_CODAS}
        print(f"\n{arm}, 15 s\n  {summary(counted)}  (days that count, note 3)")
        print(f"  {summary(by_day)}  (every day with a scored coda, does not decide)")
        for day in sorted(by_day):
            mark = "counts" if day in counted else "too small"
            print(f"    {day}  {summary({day: by_day[day]})[9:]}  {mark}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
