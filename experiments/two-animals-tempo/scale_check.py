"""Recount the second question of plan.md: the short and long tempo step by lag.

This recount is written from the plan text alone. Rows, tempo, echoes and the
overlap test come from check.py, the earlier recount of the first part. It scores
the arms OVERLAP and ALL and gives point values and counts only: no bootstrap, no
rotation p-value and no made worlds.

Usage: python3 -I scale_check.py <path to dswp-2014-2016-retagged-maor-2025.csv>
"""

import sys
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops it.

from check import EPS, MIN_CODAS, Coda, is_echo, read_codas, run_together, set_tempo

NEAR = 15.0  # Seconds, the upper end of the near band.
MIDDLE = 45.0  # Seconds, the upper end of the middle band.


def score(exchange: list[Coda], arm: str) -> list[tuple[Coda, list[float]]]:
    """Return every scored coda of one exchange with its D of the three bands."""
    certified = {
        (a.label, b.label) for a in exchange for b in exchange if run_together(a, b)
    }
    scored = []
    for i in exchange:
        units = []
        for w in sorted({coda.label for coda in exchange} - {i.label}):
            if arm == "OVERLAP" and (i.label, w) not in certified:
                continue
            bands: tuple[list[float], ...] = ([], [], [])
            for j in exchange:
                if j.label != w or is_echo(i, j):
                    continue
                lag = abs(i.t - j.t)
                band = (lag > NEAR + EPS) + (lag > MIDDLE + EPS)
                bands[band].append(abs(i.z - j.z))
            if all(bands):
                units.append([fmean(values) for values in bands])
        if units:  # Average over the other labels within the coda.
            scored.append((i, [fmean(column) for column in zip(*units)]))
    return scored


def report(arm: str, exchanges: list[list[Coda]]) -> None:
    """Print the counts, the date-equal steps, every date and the D values."""
    by_day: dict[str, list[list[float]]] = {}
    for group in exchanges:
        for coda, distances in score(group, arm):
            by_day.setdefault(coda.day, []).append(distances)
    means = {
        day: [fmean(column) for column in zip(*rows)] for day, rows in by_day.items()
    }
    counted = [day for day in by_day if len(by_day[day]) >= MIN_CODAS]
    codas = sum(len(by_day[day]) for day in counted)
    near, middle, far = (fmean(c) for c in zip(*(means[day] for day in counted)))
    print(f"\n{arm}")
    print(f"  dates that count {len(counted)}  scored codas on them {codas}")
    print(f"  short step {middle - near:+.5f}  long step {far - middle:+.5f}")
    print(f"  D(near) {near:.5f}  D(middle) {middle:.5f}  D(far) {far:.5f}")
    for day in sorted(by_day):
        d_near, d_middle, d_far = means[day]
        mark = "counts" if day in counted else "too small"
        print(
            f"    {day}  codas {len(by_day[day]):4d}"
            f"  short {d_middle - d_near:+.5f}  long {d_far - d_middle:+.5f}  {mark}"
        )


def main(path: str) -> None:
    """Print the recount of the arms OVERLAP and ALL."""
    codas, rows, copies = read_codas(path)
    set_tempo(codas)
    exchanges: dict[tuple[str, ...], list[Coda]] = {}
    for coda in codas:
        exchanges.setdefault(coda.exchange, []).append(coda)
    print(f"rows {rows}  kept codas {len(codas)}  copies on two tags {copies}")
    for arm in ("OVERLAP", "ALL"):
        report(arm, list(exchanges.values()))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
