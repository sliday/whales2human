"""Post hoc, 23 December 2026. Are a few small dates supporting the excess?"""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from statistics import mean
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def challenge(rows):
    dates = defaultdict(list)
    for tag, scores in rows:
        dates[tag[:3]].append(int(scores[2]))
    blocks = defaultdict(list)
    large = defaultdict(list)
    for day, diffs in dates.items():
        group = {"091": "090", "100": "097"}.get(day, day)
        average = Fraction(sum(diffs), len(diffs))
        blocks[group].append(average)
        if len(diffs) >= 5:
            large[group].append(average)
    x = list(map(mean, blocks.values()))
    # Swap the whole group's labels together. Symmetry is a working null only.
    null = [sum(a*s for a, s in zip(x, perm)) for perm in product((-1, 1), repeat=len(x))]
    print("group sign reversals >= observed", sum(z >= sum(x) for z in null), "/", len(null))
    print("groups with dates of >=5 pairs", len(large), "excess", mean(map(mean, large.values())))
    print("all pairs pooled", Fraction(sum(int(x[2]) for _, x in rows), len(rows)))


if __name__ == "__main__":
    run.main(Path(sys.argv[1]), run.metric, challenge)
