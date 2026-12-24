"""Post-score sensitivity of area/year shuffles to the number of used types."""
import argparse
from collections import defaultdict
import math
from pathlib import Path
from runpy import run_path

import numpy as np


DRAWS = 2000
LABEL_SEED = 20261230
TYPE_SEED = 20261231
CLICK_SEED = 20270101


def counts_and_eligible(labels, kinds, dated, date_to_kind, nclan, ntype):
    ndate = len(date_to_kind)
    counts = np.bincount(labels * ntype + kinds, minlength=nclan * ntype).reshape(nclan, ntype)
    presence = np.bincount(labels * ndate + dated, minlength=nclan * ndate).reshape(nclan, ndate) > 0
    dates = np.array([np.bincount(date_to_kind[p], minlength=ntype) for p in presence])
    return counts, (counts >= 10) & (dates >= 3) & (counts >= .005 * counts.sum(1)[:, None])


def score(selected, log_distances, nclan):
    sums = np.zeros(nclan)
    terms = np.zeros(nclan, dtype=int)
    used = np.zeros(nclan, dtype=int)
    cells = 0
    for (c, n), indices in selected.items():
        used[c] += len(indices)
        if len(indices) >= 2:
            distances = log_distances[n]
            sums[c] += distances[np.ix_(indices, indices)].min(axis=1).sum()
            terms[c] += len(indices)
            cells += 1
    return sums, terms, used, cells


def cells(mask, type_indices):
    return {(c, n): np.flatnonzero(mask[c, ids])
            for c in range(len(mask)) for n, ids in type_indices.items()}


def cap(candidates, counts, type_indices, targets, rng):
    capped = {}
    for (c, n), values in candidates.items():
        k = targets[c, n]
        if len(values) > k:
            if rng is None:
                frequencies = counts[c, type_indices[n][values]]
                values = values[np.lexsort((values, -frequencies))[:k]]
            else:
                values = rng.choice(values, k, replace=False)
        capped[c, n] = np.sort(values)
    return capped


def summarise(name, runs, observed, clans, caps=None, shortages=None):
    scores, counts, used, cells = (np.asarray(values) for values in zip(*runs))
    obs_sum, obs_terms, _, _ = observed
    if np.any(counts.sum(1) == 0):
        raise ValueError("draw has no nearest-neighbour terms")
    vals = scores.sum(1) / counts.sum(1)
    real = obs_sum.sum() / obs_terms.sum()
    centre = vals.mean()
    ratio = math.exp(real - centre)
    tail = np.count_nonzero(np.abs(vals - centre) >= abs(real - centre))
    band = np.exp(np.quantile(vals - centre, [.025, .975]))
    def describe(x):
        return f"{x.mean():.3f} [{x.min()},{x.max()}]"
    print(f"{name} null_mean {centre:.12f} ratio {ratio:.8f} band [{band[0]:.8f},{band[1]:.8f}] "
          f"p_two_sided {(1 + tail) / (1 + len(vals)):.8f} tail {tail}/{len(vals)}")
    print(f"  selected_types {describe(used.sum(1))}; nearest_terms {describe(counts.sum(1))}; "
          f"estimable_cells {describe(cells)}")
    print("  types_by_clan " + "; ".join(f"{clan} {describe(used[:, i])}" for i, clan in enumerate(clans)))
    if caps is not None:
        print(f"  under_cap_cells {describe(shortages)}; exact_cap_draws {np.count_nonzero(shortages == 0)}; "
              f"mean_type_deficit {caps - used.sum(1).mean():.3f}")
    omission = []
    for i, clan in enumerate(clans):
        remaining = np.arange(len(clans)) != i
        actual = obs_sum[remaining].sum() / obs_terms[remaining].sum()
        comparison = scores[:, remaining].sum(1) / counts[:, remaining].sum(1)
        omission.append(f"{clan} {math.exp(actual - comparison.mean()):.8f}")
    print("  omit_clan " + "; ".join(omission))


def main(path):
    primary = run_path(str(Path(__file__).with_name("area_year.py")))
    rows = primary["read"](path)
    clans, labels, kinds, dated, date_to_kind, blocks, type_keys, distances, indices = primary["make_data"](rows)
    matrices = {}
    for n, (_, values) in distances.items():
        matrix = values.copy()
        np.fill_diagonal(matrix, np.inf)
        matrices[n] = np.log(matrix)
    inputs = kinds, dated, date_to_kind, len(clans), len(type_keys)
    counts, eligible = counts_and_eligible(labels, *inputs)
    base = cells(eligible, indices)
    caps = {cell: len(types) for cell, types in base.items()}
    observed = score(base, matrices, len(clans))
    frozen = primary["score"](labels, kinds, dated, date_to_kind, clans, type_keys, distances, indices)
    for actual, expected in zip(observed[:3], frozen[:3]):
        np.testing.assert_allclose(actual, expected, atol=1e-12, rtol=0)
    print(f"calls {len(rows)} blocks {len(blocks)} observed {observed[0].sum() / observed[1].sum():.12f} "
          f"used_types {observed[2].sum()} nearest_terms {observed[1].sum()} estimable_cells {observed[3]}")
    print("observed_types_by_clan " + "; ".join(f"{clan} {n}" for clan, n in zip(clans, observed[2])))
    print(f"draws {DRAWS} seeds area_year {LABEL_SEED} uniform_types {TYPE_SEED} click_only {CLICK_SEED}")
    click_blocks = [np.asarray([i for i, row in enumerate(rows) if row[5] == n]) for n in range(3, 11)]
    rng = np.random.default_rng(LABEL_SEED)
    type_rng = np.random.default_rng(TYPE_SEED)
    click_rng = np.random.default_rng(CLICK_SEED)
    runs = defaultdict(list)
    shortages = []
    for _ in range(DRAWS):
        for name, block_set, gen in (("area_year_uncapped", blocks, rng),
                                     ("click_only_uncapped", click_blocks, click_rng)):
            shuffled = labels.copy()
            for ix in block_set:
                shuffled[ix] = gen.permutation(labels[ix])
            counts, eligible = counts_and_eligible(shuffled, *inputs)
            candidates = cells(eligible, indices)
            runs[name].append(score(candidates, matrices, len(clans)))
            if name == "area_year_uncapped":
                shortages.append(sum(len(candidates[cell]) < limit for cell, limit in caps.items()))
                for cap_name, chooser in (("uniform_cap", type_rng), ("frequency_cap", None)):
                    selected = cap(candidates, counts, indices, caps, chooser)
                    runs[cap_name].append(score(selected, matrices, len(clans)))
    for name, values in runs.items():
        limited = name.endswith("_cap")
        summarise(name, values, observed, clans, sum(caps.values()) if limited else None,
                  np.asarray(shortages) if limited else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    main(parser.parse_args().input)
