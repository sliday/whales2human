"""Post hoc S19A sensitivity after seeing the results. No change to the decisions.

Within date, tag and Unit, independently permute each form's recording
medians among all REC where that form occurs. Reuse the assignment throughout
each draw, in both panels and all omissions. The null requires exchangeable
recording medians within a form even when cell sizes and precision differ.
"""
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import lcm
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import TAGS, load

DRAWS = 9999
SEED = 1882
WEIGHTS = ("date", "recording", "pair", "comparison")


def design(visits):
    """One slot per measured median, including cells outside the scoring pairs."""
    blocks, slots, panels = [], {}, [{}, {}]
    start = 0
    for visit, files in sorted(visits.items()):
        by_form = defaultdict(dict)
        for rec, kinds in sorted(files.items()):
            for form, spans in kinds.items():
                by_form[form][rec] = median(spans)
        for form, group in sorted(by_form.items()):
            # Dict order within each form is sorted REC, fixed before shuffling.
            blocks.append(tuple(group.values()))
            for rec in group:
                slots[visit, rec, form] = start
                start += 1
        for a, b in combinations(sorted(files), 2):
            shared = sorted(files[a].keys() & files[b].keys())
            for x, y in combinations(shared, 2):
                ix = tuple(slots[visit, f, k] for k in (x, y) for f in (a, b))
                panels[0].setdefault((visit, a, b), []).append(ix)
                if x[1] != y[1]:
                    panels[1].setdefault((visit, a, b), []).append(ix)
    return blocks, panels


def prepare(panel):
    """Scale each column to integers so that equality counts in the upper tail."""
    pairs = Counter(v[0] for v, a, b in panel)
    degree = Counter((v, f) for v, a, b in panel for f in (a, b))
    rows = []
    for (v, a, b), cases in panel.items():
        n = len(cases)
        per_rec = Q(1, degree[v, a]) + Q(1, degree[v, b])
        # Sum over the two incident recordings for the recording-weighted column.
        coeff = (Q(1, n*pairs[v[0]]), per_rec/n, Q(1, n), Q(1))
        rows.append((v[0], cases, coeff))
    scale = lcm(*(x.denominator for _, _, w in rows for x in w))
    table = defaultdict(list)
    for day, cases, coeff in rows:
        table[day].append((cases, tuple(int(x*scale) for x in coeff)))
    sizes = {d: (1, sum(v[0] == d for v, f in degree), pairs[d],
                 sum(len(cases) for cases, _ in parts)) for d, parts in table.items()}
    # Each elemental agreement below has two points, a tie one.
    return table, sizes, 2*scale


def evaluate(table, values):
    by_day = {}
    for day, parts in table.items():
        totals = [0]*4
        for cases, weights in parts:
            points = 0
            for a, b, c, d in cases:
                x = (values[a] > values[b]) - (values[a] < values[b])
                y = (values[c] > values[d]) - (values[c] < values[d])
                points += 1+x*y
            for i, w in enumerate(weights):
                totals[i] += points*w
        by_day[day] = totals
    return by_day


def combine(rows, keep):
    return tuple(map(sum, zip(*(rows[d] for d in keep))))


def main(root):
    visits, dates = load(root, "later")
    if set(TAGS.values()) != dates:
        raise ValueError("Unexpected S19A date inventory")
    blocks, panels = design(visits)
    print("shuffled blocks", sum(len(b) > 1 for b in blocks),
          "singletons", sum(len(b) == 1 for b in blocks))
    plans = [prepare(panel) for panel in panels]
    sizes = plans[0][1]
    dense = sorted(sizes, key=lambda d: (-sizes[d][3], d))[:2]
    exclusions = {"full": set(), "dense": set(dense),
                  "tags": {TAGS["sw103a"], TAGS["sw133b"]}}
    print("post hoc, draws", DRAWS, "seed", SEED)
    for key, omit in exclusions.items():
        print(key, "drop", *(str(d) for d in sorted(omit)))
    print("order", *WEIGHTS)
    original = [x for b in blocks for x in b]
    limits, exceed = {}, {}
    for group, (table, size, scale) in enumerate(plans):
        scores = evaluate(table, original)
        print("different counts" if group else "all forms")
        for name, omit in exclusions.items():
            keep = sorted(table.keys()-omit)
            counts = combine(size, keep)
            obs = combine(scores, keep)
            rates = [x/(n*scale) for x, n in zip(obs, counts)]
            deletion_min = [min((x-scores[d][i])/((n-size[d][i])*scale) for d in keep)
                            for i, (x, n) in enumerate(zip(obs, counts))]
            print(name, "denominators", *counts)
            print(name, "observed", *(f"{x:.9f}" for x in rates))
            print(name, "remove one more date, minima", *(f"{x:.9f}" for x in deletion_min))
            limits[group, name] = keep, obs
            exceed[group, name] = [0]*4

    rng = random.Random(SEED)
    for _ in range(DRAWS):
        values = []
        for block in blocks:
            shuffled = list(block)
            rng.shuffle(shuffled)
            values.extend(shuffled)
        for group, (table, _, _) in enumerate(plans):
            scores = evaluate(table, values)
            for name in exclusions:
                keep, obs = limits[group, name]
                draw = combine(scores, keep)
                for i in range(4):
                    exceed[group, name][i] += draw[i] >= obs[i]
    for (group, name), hits in exceed.items():
        print("different" if group else "all", name, "at least observed", *hits,
              "one-sided p", *(f"{(x+1)/(DRAWS+1):.4f}" for x in hits))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
