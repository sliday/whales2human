"""Verify the capped shuffle with an independent row calculation and new draws."""
import argparse
from collections import Counter, defaultdict
import math
from pathlib import Path
import random
from runpy import run_path
from statistics import fmean, median


DRAWS = 1000
LABEL_SEED = 20270102
TYPE_SEED = 20270103


def distances(rows):
    by_type = defaultdict(list)
    for row in rows:
        by_type[row["n"], row["type"]].append(row["gaps"])
    loc = {kind: tuple(math.log(median(column)) for column in zip(*gaps))
           for kind, gaps in by_type.items()}
    return {(n, a, b): math.dist(v, w) / math.sqrt(n - 1)
            for (n, a), v in loc.items() for (m, b), w in loc.items() if n == m and a != b}


def tally(keys, labels, clan_totals):
    counts = Counter()
    days = defaultdict(set)
    for (n, kind, day), clan in zip(keys, labels):
        record = clan, n, kind
        counts[record] += 1
        days[record].add(day)
    result = defaultdict(list)
    for (clan, n, kind), count in counts.items():
        if count >= 10 and len(days[clan, n, kind]) >= 3 and 200 * count >= clan_totals[clan]:
            result[clan, n].append((kind, count))
    return result


def score(selection, metric):
    values = [math.log(min(metric[n, kind, other] for other in types if other != kind))
              for (_, n), types in selection.items() if len(types) >= 2 for kind in types]
    if not values:
        raise ValueError("draw has no nearest-neighbour terms")
    return fmean(values), sum(map(len, selection.values())), len(values)


def main(path):
    separate = run_path(str(Path(__file__).with_name("area_year_check.py")))
    rows = separate["load"](path)
    _, _, reference, real, _, _, _ = separate["observed_reference"](rows)
    caps = {(c, n): used for c, n, used, _, _ in reference}
    metric = distances(rows)
    block_rows = defaultdict(list)
    keys = []
    original = []
    for i, row in enumerate(rows):
        block_rows[row["loc"], row["year"], row["n"]].append(i)
        keys.append((row["n"], row["type"], row["date"]))
        original.append(row["clan"])
    original_totals = Counter(original)
    observed_types = tally(keys, original, original_totals)
    assert all(len(observed_types[cell]) == count for cell, count in caps.items())
    observed = score({cell: [kind for kind, _ in values] for cell, values in observed_types.items()}, metric)
    assert abs(observed[0] - real) < 1e-12
    assert (len(rows), len(block_rows), observed[1]) == (22793, 293, 194)
    blocks = [(idx, [original[i] for i in idx]) for _, idx in sorted(block_rows.items())]
    label_rng = random.Random(LABEL_SEED)
    type_rng = random.Random(TYPE_SEED)
    scores = defaultdict(list)
    shortage = []
    for _ in range(DRAWS):
        labels = original.copy()
        for indices, original_labels in blocks:
            permuted = label_rng.sample(original_labels, len(original_labels))
            for index, clan in zip(indices, permuted):
                labels[index] = clan
        pool = tally(keys, labels, original_totals)
        shortage.append(sum(len(pool[cell]) < count for cell, count in caps.items()))
        frequency, uniform = {}, {}
        for cell, count in sorted(caps.items()):
            values = pool[cell]
            frequency[cell] = [kind for kind, _ in sorted(values, key=lambda item: (-item[1], item[0]))[:count]]
            names = sorted(kind for kind, _ in values)
            uniform[cell] = type_rng.sample(names, min(count, len(names)))
        for name, selection in (("uniform_cap", uniform), ("frequency_cap", frequency)):
            assert all(len(types) == min(caps[cell], len(pool[cell])) for cell, types in selection.items())
            scores[name].append(score(selection, metric))
    print(f"observed_score {observed[0]:.12f}; used_types {observed[1]}; nearest_terms {observed[2]}; "
          f"draws {DRAWS}; seeds {LABEL_SEED}, {TYPE_SEED}; exact_cap_draws {shortage.count(0)}")
    for name, output in scores.items():
        values, selected, terms = zip(*output)
        centre = fmean(values)
        extremes = sum(abs(x - centre) >= abs(real - centre) for x in values)
        print(f"{name} null_mean {centre:.12f}; ratio {math.exp(real-centre):.8f}; "
              f"p_two_sided {(1+extremes)/(DRAWS+1):.8f}; tail {extremes}/{DRAWS}; "
              f"mean_selected {fmean(selected):.3f}; mean_nearest_terms {fmean(terms):.3f}; "
              f"mean_under_cap_cells {fmean(shortage):.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    main(parser.parse_args().input)
