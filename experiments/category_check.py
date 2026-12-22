"""Directly enumerate hypothetical answers for the small matched experiment.

Only category counts and schedule information are used. No response data.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import json
import runpy
import sys

spacing = runpy.run_path(str(Path(__file__).with_name("category_spacing.py")))
history = spacing["history"]
FIELDS = ["tags", "rhythm", "age"]


def profile(rows):
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["tags"][0][:3]].append(r)
    for day in ("119", "078", "090", "091"):
        v = by_day[day]
        w = [r for r in v if r["spaced"]]
        print(day, len(v), sum(x["label"] == "i" for x in v),
              history["design"](v, FIELDS[:2])["pairs"],
              history["design"](v, FIELDS)["pairs"], len(w),
              history["design"](w, FIELDS)["pairs"],
              spacing["pairing"](spacing["possible"](v, FIELDS, 34)))


def histogram(panel):
    # Enumerate binary strings on named slots. Only a and i counts matter.
    labels = [(j, category) for j, (a, i) in enumerate(panel)
              for category in ([0]*a + [1]*i)]
    grouped = defaultdict(Counter)
    for bits in product((0, 1), repeat=len(labels)):
        totals = [0]*len(panel)
        hits = 0
        for y, (j, category) in zip(bits, labels):
            totals[j] += y
            hits += y*category
        grouped[tuple(totals)][hits] += 1
    return grouped


def top(counts, r):
    weights = sorted((r**k for k, c in counts.items() for _ in range(c)), reverse=True)
    full, part = divmod(len(weights), 20)
    return Fraction(20*sum(weights[:full]) + part*weights[full], 20*sum(weights))


def check(rows):
    states = spacing["possible"](rows, FIELDS, 34)
    panels = sorted({tuple(sorted(x for s in choice for x in s))
                     for choice in product(*states)})
    n = cases = 0
    best = {}
    for panel in panels:
        for totals, counts in histogram(panel).items():
            n += sum(counts.values())
            cases += 1
            for r in (2, 3, 5):
                power = top(counts, r)
                if r not in best or power > best[r][0]:
                    best[r] = (power, panel, totals)
    assert (len(panels), cases, n) == (87, 1741, 92373)
    assert best[3] == (Fraction(1647, 5980), ((2, 1), (4, 6)), (1, 6))
    print(json.dumps(dict(designs=len(panels), totals=cases, assignments=n,
                          age_counts=[sum(x['age'] == j for x in rows) for j in range(5)],
                          power={k:str(v[0]) for k,v in best.items()})))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Require assertions and a data folder")
    rows = history["frame"](Path(sys.argv[1]))
    profile(rows)
    check(rows)
