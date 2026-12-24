"""Usage: python3 -I experiments/near_join_size.py TAGS_CSV

How many calls would settle near-join-plan.md's first question? Bouts from the tags of S19A stand in for a recording of a
social group: as they are, with every second one shifted, and with all shifted, which leaves only the shared bouts.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import near_join as nj

PAUSE, LEAST, RUNS = 60.0, 10, 1000  # s that end a bout, calls in a bout, samples


def bouts(path):
    """Start times and callers (wearer or not) of every bout with both."""
    tags = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["Focal"] in ("0.0", "1.0"):
                tags.setdefault((r["Tag"], r["Date"]), []).append((float(r["TsTo"]), float(r["Focal"])))
    out = []
    for v in tags.values():
        t, who = np.array(sorted(v)).T
        for part in np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > PAUSE) + 1):
            if len(part) >= LEAST and 0 < who[part].sum() < len(part):
                out.append((t[part], who[part]))
    return out


def sample(some, number, calls, flat, rng):
    """Pair lags and their bout from `number` random bouts of at most calls/number calls each."""
    most, lag, block, total = math.ceil(calls / number), [], [], 0
    for k, i in enumerate(rng.permutation(len(some))[:number]):
        t, who = some[i]
        a = rng.integers(max(1, len(t) - most + 1))
        t, who = t[a : a + most], who[a : a + most]
        if rng.random() < flat:
            t = t + who * rng.uniform(10, 30) * rng.choice([-1, 1])
        x = np.abs(np.subtract.outer(t[who == 1], t[who == 0])).ravel()
        lag.append(x[x < nj.REACH])
        block.append(np.full(len(lag[-1]), k))
        total += len(t)
    return np.concatenate(lag), np.concatenate(block), total


def main():
    some, rng = bouts(sys.argv[1]), np.random.default_rng(3)
    print(len(some), "bouts, median", np.median([len(t) for t, _ in some]), "calls")
    for number, calls in ((12, 444), (5, 444), (5, 150)):
        for flat, name in ((0, "as on the tags"), (0.5, "every second bout shifted"), (1, "all shifted")):
            got = []
            for _ in range(RUNS):
                lag, block, total = sample(some, number, calls, flat, rng)
                r = nj.ratio(lag, block)
                got.append((r[0], *nj.span(r), total))
            c, low, high, total = np.array(got).T
            print(
                f"{number} bouts, {np.median(total):.0f} calls, {name}: ratio {np.median(c):.2f},",
                f"above 1 in {np.mean(low > 1):.0%}, below {nj.TAGS[1]} in {np.mean(high < nj.TAGS[1]):.0%}",
            )


if __name__ == "__main__":
    main()
