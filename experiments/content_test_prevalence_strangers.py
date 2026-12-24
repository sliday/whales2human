"""Post-review prevalence diagnostic for the pinned #1989 stranger draws."""
import argparse
import csv

import numpy as np

import content_test as ct
import content_test_prevalence as cp


def frozen_test(recs, rng):
    """The frozen score only, batched over the original set of block offsets."""
    events = ct.Events(recs, cp.LABELS, cp.BLOCK)
    offsets = np.zeros((cp.TURNS + 1, len(events.size)), dtype=int)
    offsets[1:] = (rng.random(offsets[1:].shape) * events.size).astype(int)
    starts = events.start[events.b]
    cues = events.lab[starts + (events.j - starts + offsets[:, events.b]) % events.size[events.b]]

    k = events.k
    bins = (cues + k * np.arange(len(offsets))[:, None]).ravel()
    counts = np.bincount(bins, minlength=len(offsets) * k)
    summed = np.column_stack([
        np.bincount(bins, weights=np.tile(residual, len(offsets)), minlength=len(counts))
        for residual in events.R.T
    ])
    scale = np.sqrt(np.outer(counts / events.n + 1 / events.n, events.q) * events.n)
    copy = (np.eye(k) - events.q) / np.sqrt(events.q)
    left = ct.without(summed / scale, np.tile(copy, (len(offsets), 1)),
                      np.tile(events.habit, (len(offsets), 1)))
    scores = (left.reshape(len(offsets), k, k) ** 2).sum(axis=(1, 2))
    return (1 + np.count_nonzero(scores[1:] >= scores[0] - 1e-12)) / len(offsets), events.n


def run(args):
    corpus, groups, shape = cp.setup(args.map_root, args.s19a)
    samples = []
    for strangers, expected in ((False, 194), (True, 6)):
        hits = 0
        for i in range(200):
            rng = np.random.default_rng([cp.SEED, i])
            recs = ct.sample(corpus, groups, shape, rng, strangers=strangers)
            p, n = frozen_test(recs, rng)
            if n != 897:
                raise SystemExit(f"draw {i}: {n} pairs, expected 897")
            hits += p <= .05
            if strangers:
                samples.append(recs)
        print(f"baseline {'strangers' if strangers else 'speaking'}: {hits}/200", flush=True)
        if hits != expected:
            raise SystemExit("baseline differs from the pinned #1989 replay")

    hits = 0
    for i, recs in enumerate(samples):
        for j in range(99):
            rng = np.random.default_rng([cp.PREVALENCE_SEED, i, j])
            p, n = frozen_test(cp.permute_sides(recs, rng), rng)
            if n != 897:
                raise SystemExit(f"pseudo-sample {i}, {j}: {n} pairs, expected 897")
            hits += p <= .05
    total = len(samples) * 99
    with open(args.out, "x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(("setting", "samples", "permutations_per_sample", "pseudo_samples", "hits", "rate",
                         "min_pairs", "max_pairs", "seed"))
        writer.writerow(("prevalence_only_strangers", len(samples), 99, total, hits, hits / total,
                         897, 897, cp.PREVALENCE_SEED))
    print(f"prevalence-only strangers: {hits}/{total} ({hits / total:.3%})", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map-root", required=True)
    parser.add_argument("--s19a", required=True)
    parser.add_argument("--out", required=True)
    run(parser.parse_args())
