"""Collect the RESULT lines of the thirty checks and apply the Holm correction (thirty-plan.md).

  python3 -I decide.py OUT    OUT holds <id>.txt, the --score output of each test

An abstaining or missing test counts as p = 1. Rule 3 (direction on more than half the
dates, each date's own p at most .5) is read from each test's date table for any test
that passes rules 1 and 2. The printed direction of most tests counts dates by the sign of
their value, not by their own p, so it is shown only as printed.
"""
import re
import sys
from pathlib import Path

IDS = [f"{k}{i}" for k in "ABCDE" for i in range(1, 7)]
LINE = re.compile(r"RESULT (\w+) p=(\S+) lodo_max=(\S+) direction=(\S+) units=(\S+) abstain=(\w+)")


def num(x):
    try:
        return float(x)
    except ValueError:
        return float("nan")


def holm(p, alpha=.05):
    """Indices that survive Holm's step-down procedure."""
    keep = set()
    for rank, i in enumerate(sorted(range(len(p)), key=lambda i: p[i])):
        if p[i] > alpha / (len(p) - rank):
            break
        keep.add(i)
    return keep


def main(out):
    rows = []
    for i in IDS:
        f = Path(out, f"{i.lower()}.txt")
        m = LINE.findall(f.read_text()) if f.exists() else []
        if not m:
            rows.append((i, 1.0, "NA", "NA", "NA", "missing"))
            continue
        _, p, lodo, way, units, abstain = m[-1]
        p = 1.0 if abstain == "yes" or not num(p) == num(p) else num(p)
        rows.append((i, p, lodo, way, units, "abstain" if abstain == "yes" else ""))
    kept = holm([r[1] for r in rows])
    print("| Test | p | Holm | lodo_max | direction as printed | units | note |\n| --- | ---: | --- | ---: | ---: | ---: | --- |")
    for k, (i, p, lodo, way, units, note) in enumerate(rows):
        both = k in kept and num(lodo) <= .05
        print(f"| {i} | {p:.4g} | {'passes' if k in kept else 'no'} | {lodo} | {way} | {units} | "
              f"{note}{' check direction' if both else ''} |")
    return rows, kept


def selftest():
    assert holm([.001, .03, .9]) == {0}
    assert holm([.001, .002, .9], alpha=.05) == {0, 1}
    assert holm([.5] * 30) == set()


if __name__ == "__main__":
    selftest()
    main(sys.argv[1])
