"""T-1533 first-word prevalence-only counterfactual; see its frozen plan."""
import argparse
import csv
import os
from collections import Counter

import numpy as np

import content_data as cd
import content_test as ct

GROUPS = ("q4ec", "q6nc", "q1nc", "q3nc", "q8ec", "q2ec", "q5nc", "q6ec")
SEED = 20261222
PREVALENCE_SEED = 20261223
TURNS, BLOCK, LABELS = 99, 8, 10
FROZEN = "no copy, no habit"


def setup(map_root, s19a):
    corpus = cd.people(map_root, 4)
    build, confirm = cd.halves(list(corpus))
    if tuple(confirm) != GROUPS:
        raise SystemExit(f"Map Task confirm groups changed: {tuple(confirm)!r}")
    # Rebuild the exact T-1533 S19A date/recording pair-count shape.
    table, _ = cd.s19a(s19a)
    sizes, tags = Counter(), {}
    for (tag, _), (a, b) in table.items():
        a, b = sorted(a, key=lambda r: r[1]), sorted(b, key=lambda r: r[1])
        sizes[tag] += len(ct.cues(a, b)) + len(ct.cues(b, a))
    for tag in sorted(sizes):
        day = tag[:5]
        if day not in tags or sizes[tag] > sizes[tags[day]]:
            tags[day] = tag
    dates = sorted({tag[:5] for tag in tags.values()})
    recs = []
    for (tag, _), (a, b) in sorted(table.items()):
        a, b = sorted(a, key=lambda r: r[1]), sorted(b, key=lambda r: r[1])
        if tag in tags.values() and (ct.cues(a, b) or ct.cues(b, a)):
            recs.append((dates.index(tag[:5]), a, b))
    shape = ct.shape_of(recs)
    if len(shape) != 14 or sum(map(sum, shape)) != 897:
        raise SystemExit(f"S19A shape changed: {len(shape)} dates, {sum(map(sum, shape))} pairs")
    return corpus, confirm, shape


def draws(corpus, groups, shape, strangers=False):
    for i in range(200):
        rng = np.random.default_rng([SEED, i])
        recs = ct.sample(corpus, groups, shape, rng, strangers=strangers)
        p, n, _ = ct.test(recs, rng, TURNS, LABELS, BLOCK)
        yield i, recs, n, p[FROZEN] <= 0.05


def permute_sides(recs, rng):
    out = []
    for d, a, b in recs:
        a, b = list(a), list(b)
        for side in (a, b):
            ix = rng.permutation(len(side))
            labels = [side[j][2] for j in ix]
            side[:] = [(r[0], r[1], label) for r, label in zip(side, labels)]
        out.append((d, a, b))
    return out


def baseline(args):
    corpus, groups, shape = setup(args.map_root, args.s19a)
    rows = []
    for strangers in (False, True):
        hits, ns = 0, []
        for i, _, n, hit in draws(corpus, groups, shape, strangers):
            hits += hit
            ns.append(n)
        label = "strangers" if strangers else "speaking"
        rows.append((label, 200, min(ns), max(ns), hits, hits / 200))
        print(f"{label}: {hits}/200 ({hits / 200:.3f}), pairs {min(ns)}..{max(ns)}", flush=True)
    if rows[0][4] / 200 < 0.80 or rows[1][4] / 200 > 0.10:
        raise SystemExit("STOP GATE FAILED; no prevalence counterfactual computed")
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("setting", "draws", "min_pairs", "max_pairs", "hits", "rate"))
        w.writerows(rows)


def prevalence(args):
    corpus, groups, shape = setup(args.map_root, args.s19a)
    base, n, strangers = 0, [], 0
    samples = []
    for i, recs, size, hit in draws(corpus, groups, shape, False):
        samples.append(recs)
        base += hit
        n.append(size)
    for i, _, _, hit in draws(corpus, groups, shape, True):
        strangers += hit
    print(f"baseline speaking {base}/200; strangers {strangers}/200", flush=True)
    if base / 200 < 0.80 or strangers / 200 > 0.10:
        raise SystemExit("STOP GATE FAILED; no prevalence counterfactual computed")
    hits = 0
    total = 200 * 99
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(("setting", "samples", "permutations_per_sample", "pseudo_samples", "hits", "rate",
                    "min_pairs", "max_pairs", "seed"))
        for i, recs in enumerate(samples):
            for j in range(99):
                rng = np.random.default_rng([PREVALENCE_SEED, i, j])
                pseudo = permute_sides(recs, rng)
                p, _, _ = ct.test(pseudo, rng, TURNS, LABELS, BLOCK)
                hits += p[FROZEN] <= 0.05
        w.writerow(("prevalence_only_speaking", 200, 99, total, hits, hits / total,
                    min(n), max(n), PREVALENCE_SEED))
    print(f"prevalence-only speaking: {hits}/{total} ({hits / total:.6f}), pairs {min(n)}..{max(n)}", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("baseline", "prevalence"))
    p.add_argument("--map-root", required=True)
    p.add_argument("--s19a", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    if not os.path.isdir(a.map_root) or not os.path.isfile(a.s19a):
        raise SystemExit("missing input")
    (baseline if a.mode == "baseline" else prevalence)(a)


if __name__ == "__main__":
    main()
