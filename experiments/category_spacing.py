"""What can selecting different disjoint decision clocks change?"""
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product
from math import prod
from pathlib import Path
import json
import runpy
import sys

history = runpy.run_path(str(Path(__file__).with_name("category_age.py")))


def vectors(points, gap, width):
    """Prefix dynamic program. A selected point may follow times < t-gap."""
    times = []
    sets = [{(0,) * width}]
    for t, j in sorted(points):
        before = bisect_left(times, t - gap)
        added = {v[:j] + (v[j]+1,) + v[j+1:] for v in sets[before]}
        sets.append(sets[-1] | added)
        times.append(t)
    return sets[-1]


def options(rows, fields, gap):
    # Pure groups can be left out altogether. Nothing is forced into the sample.
    cells = defaultdict(set)
    for r in rows:
        key = tuple(r[k] for k in fields)
        cells[key].add(r["label"])
    keys = sorted(k for k in cells if len(cells[k]) == 2)
    if not keys:
        return {()}
    points = []
    for r in rows:
        k = tuple(r[x] for x in fields)
        if k in keys:
            points.append((r["t"], 2*keys.index(k) + int(r["label"] == "i")))
    states = set()
    for v in vectors(points, gap, 2*len(keys)):
        # Keep category order. Sort blocks and omit uninformative strata.
        states.add(tuple(sorted((a, i) for a, i in zip(v[::2], v[1::2]) if a*i)))
    return states


def possible(rows, fields, gap):
    devices = defaultdict(list)
    for r in rows:
        devices[r["tags"][1]].append(r)
    return [options(v, fields, gap) for v in devices.values()]


def pairing(states):
    return sum(max(sum(min(a, i) for a, i in blocks) for blocks in choices)
               for choices in states)


def deletions(rows, fields):
    for which in ("direction", "date", "stratum"):
        by = defaultdict(list)
        for r in rows:
            key = dict(direction=r["tags"], date=r["tags"][0][:3],
                       stratum=tuple(r[k] for k in fields))[which]
            by[key].append(r)
        counts = []
        for key in by:
            kept = [v for k, z in by.items() if k != key for v in z]
            counts.append(pairing(possible(kept, fields, 34)))
        yield which, sorted(counts)


def run(root):
    calls = history["frame"](root)
    for fields in (["tags"], ["tags", "rhythm"], ["tags", "rhythm", "age"]):
        for gap in (34, 20, 10, 4):
            states = possible(calls, fields, gap)
            answer = dict(fields=fields, gap=gap, pairs=pairing(states),
                          combinations=prod(map(len, states)))
            if gap == 34:
                answer["omit"] = dict(deletions(calls, fields))
                answer["panels"] = sorted({tuple(sorted(x for s in choices for x in s))
                                            for choices in product(*states)})
            print(json.dumps(answer), flush=True)


def test():
    points = [(0, 0), (1, 1), (34, 0), (35, 0), (45, 1), (45, 0), (80, 1)]
    for gap in (0, 4, 20, 34, 35, 44):
        exact = set()
        for bits in product((False, True), repeat=len(points)):
            selected = [x for x, bit in zip(points, bits) if bit]
            if all(y[0]-x[0] > gap for x, y in zip(selected, selected[1:])):
                counts = Counter(j for t, j in selected)
                exact.add((counts[0], counts[1]))
        assert vectors(points, gap, 2) == exact
    print("All subsets agree, including ties and exact cutoffs")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Require assertions and --test or a data folder")
    if sys.argv[1] == "--test":
        test()
    else:
        run(Path(sys.argv[1]))
