"""Post-score S19 comparison suggested in PR #1996. No change to the plan."""
import json
import runpy
import sys
from fractions import Fraction
from heapq import nsmallest
from pathlib import Path
from statistics import mean, median


def representations(gaps):
    span = sum(gaps)
    shares = tuple(Fraction(x, span) for x in gaps)
    return gaps, shares[-1:], shares


def radius(query, library):
    distances = (sum(abs(x-y) for x, y in zip(query, row)) for row in library)
    return nsmallest((len(library)+19)//20, distances)[-1]


def compare(path):
    # Load the original grouping and eligibility rules even under python -I.
    frozen = runpy.run_path(str(Path(__file__).with_name("run.py")))
    groups, _ = frozen["read"](path)
    training = {a: [] for a in frozen["AREAS"]}
    tests = {}
    for (area, start), calls in groups.items():
        part = frozen["split"](area, start, len(calls))
        if part == "train":
            training[area].extend(representations(g) for _, _, g in calls)
        elif part == "test":
            tests[area, start] = [representations(g) for _, _, g in calls]

    library = {a: list(zip(*rows)) for a, rows in training.items()}
    counts = {}
    for (area, start), rows in tests.items():
        other = "CAR" if area == "BAL" else "BAL"
        # Count half-points to preserve ties exactly.
        totals = [0, 0, 0]
        for row in rows:
            for i, query in enumerate(row):
                own = radius(query, library[area][i])
                rival = radius(query, library[other][i])
                totals[i] += (own < rival) + (own <= rival)
        counts[area + "/" + start] = [len(rows), *totals]
    result = summary(counts)
    result["training_medians"] = {a: median(v[0] for v in lib[1])
                                  for a, lib in library.items()}
    return result


def summary(counts):
    def regional(area, omit=None):
        rows = [v for k, v in counts.items() if k.startswith(area) and k != omit]
        return [mean(Fraction(r[i], 2*r[0]) for r in rows) for i in (1, 2, 3)]

    def balanced(omit=None):
        return list(map(mean, zip(regional("BAL", omit), regional("CAR", omit))))

    ordered, last, all_three = balanced()
    omissions = {}
    for key in counts:
        raw, share, _ = balanced(key)
        omissions[key] = share - raw
    return dict(columns=["ordered", "last_share", "all_shares"],
                groups=counts, BAL=regional("BAL"), CAR=regional("CAR"),
                balanced=[ordered, last, all_three], omissions=omissions,
                last_minus_ordered=last-ordered, all_minus_last=all_three-last)


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1])), default=str, sort_keys=True))
