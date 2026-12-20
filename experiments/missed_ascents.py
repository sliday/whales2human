"""T01. How many missed fast ascents could change the primary comparison?"""
import csv
from collections import Counter
from itertools import combinations_with_replacement, product
from math import lcm
from pathlib import Path


def main():
    with Path(__file__).with_name("visibility-events.csv").open(newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["group"] == "primary"]
    sizes = Counter(r["date"] for r in rows)
    if not sizes or any(int(r["fast_up"]) for r in rows):
        raise ValueError("Expected the primary comparison with no fast ascents")
    # Each missed ascent reduces its date's rate by 1/n. Use integer weights for ties.
    scale = lcm(*sizes.values())
    weight = {date: scale // n for date, n in sizes.items()}
    denominator = scale * len(sizes)
    observed = sum(weight[r["date"]] * int(r["fast_down"]) for r in rows)
    print(f"Observed equal-date difference: {100*observed/denominator:.3f} points")

    # The smallest dates have the largest effect per missed ascent.
    ordered = sorted((r["date"] for r in rows), key=weight.get, reverse=True)
    effect = observed
    for k, date in enumerate(ordered, 1):
        previous = effect
        effect -= weight[date]
        if 10 * previous >= denominator > 10 * effect or previous > 0 >= effect:
            print(f"{k} missed: minimum {100*effect/denominator:.3f} points",
                  dict(Counter(ordered[:k])))
        if effect <= 0:
            break

    # The worst allocation for the sign test can differ from the worst mean.
    down = Counter(r["date"] for r in rows if int(r["fast_down"]))
    trials = 2 ** len(sizes)
    for k in range(1, len(rows) + 1):
        tails = {}
        for dates in combinations_with_replacement(sizes, k):
            missed = Counter(dates)
            if any(missed[d] > sizes[d] for d in missed):
                continue
            effects = [(down[d] - missed[d]) * weight[d] for d in sizes]
            actual = sum(effects)
            tails[dates] = sum(sum(s*x for s, x in zip(signs, effects)) >= actual
                               for signs in product((-1, 1), repeat=len(effects)))
        worst = max(tails, key=tails.get)
        print(f"{k} missed: tail {min(tails.values())}/{trials} to {tails[worst]}/{trials}",
              "maximum at", dict(Counter(worst)))
        failures = [dates for dates, tail in tails.items() if tail * 20 > trials]
        if failures:
            print(f"Above 0.05 in {len(failures)} of {len(tails)} date allocations:", failures)
            break


if __name__ == "__main__":
    main()
