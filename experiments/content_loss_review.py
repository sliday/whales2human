"""Post-review window audit and reduced-pool Monte Carlo check. See content-loss-plan.md."""
import argparse
import math
import multiprocessing as mp
from unittest.mock import patch

import numpy as np

import content_loss as loss
import content_test as ct
import content_test_review as review

CONTRASTS = (("Other", "Random"), ("Short", "Targets"), ("Both", "Random"))


def count(a, b):
    return len(ct.cues(a, b)) + len(ct.cues(b, a))


def windows(job):
    """Observe the parent's actual choices without changing the RNG stream."""
    omit, i = job
    choose = ct.window
    sizes = []

    def observe(a, b, n, rng):
        kept = choose(a, b, n, rng)
        sizes.append((n, count(*(kept or (a, b)))))
        return kept

    with patch.object(ct, "window", observe):
        base = ct.unpaired(ct.DATA[omit], np.random.default_rng([20261222, i]))
    want, got = np.array(sizes).T
    if sum(got > 0) != len(base):
        raise ValueError("unexpected recording exclusion")
    return (len(base), sum(len(a) + len(b) for _, a, b in base), got.sum(),
            len(got), sum(got < want), sum(got > want),
            np.maximum(want - got, 0).sum(), np.maximum(got - want, 0).sum())


def reduced(i):
    rng = np.random.default_rng([20261222, i])
    base = ct.unpaired(ct.DATA[True], rng)
    planted = review.in_order(base, .125, rng)
    keys = rng.random(sum(len(a) + len(b) for _, a, b in base))
    old, _ = loss.links(base, np.ones(len(keys), bool))
    masks = loss.masks(base, old, keys, rng.permutation(len(base)))
    hits = {}
    for name, (keep, _, _) in zip(loss.ARMS, masks):
        if name in ("Files", "Matched"):
            continue
        _, files = loss.links(base, keep)
        hits[name] = int(loss.score(loss.subset(planted, keep, files), i) <= 5)
    return [hits[a] - hits[b] for a, b in CONTRASTS]


def summary(values):
    for (a, b), d in zip(CONTRASTS, values.T):
        diff = 100 * d.mean()
        half = 196 * d.std(ddof=1) / math.sqrt(len(d))
        print(f"{a} - {b}: {sum(d > 0)} gains, {sum(d < 0)} losses, "
              f"{diff:+.3f} pp [{diff-half:+.3f}, {diff+half:+.3f}]")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    loss.init(args.data)
    e = ct.Events(ct.DATA[False])
    z = ct.table(e, e.cue(np.zeros(len(e.size), int)))[1]
    copy = (np.eye(e.k) - e.q) / np.sqrt(e.q)
    joint = ct.without(z, copy, e.habit)
    separate = ct.without(ct.without(z, copy), e.habit)
    print(f"Score, Gram-Schmidt {(joint**2).sum():.6f}, separate {(separate**2).sum():.6f}")
    with mp.get_context("spawn").Pool(args.workers, loss.init, [args.data]) as pool:
        for omit, size in ((False, 1000), (True, 400)):
            jobs = [(omit, 10000 + j) for j in range(size)]
            rows = np.array(pool.map(windows, jobs, chunksize=8))
            files, calls, pairs, total, short, over, deficit, excess = rows.T
            source = ct.DATA[omit]
            requested = sum(count(a, b) for _, a, b in source)
            if not np.all(pairs == requested - deficit + excess):
                raise ValueError("pair counts do not reconcile")
            print("Without 2015-03-02" if omit else "All dates")
            print(f"Draw 10000: {files[0]} files, {calls[0]} calls, {pairs[0]} pairs before loss")
            print(f"{size} draws, {len(source)} records, {requested} requested pairs per draw")
            print(f"{total.sum()} windows, {short.sum()} short, {over.sum()} above request")
            print(f"Total missing pairs {deficit.sum()}, surplus {excess.sum()}")
            print(f"Pairs per draw {pairs.mean():.4f}, MC SE {pairs.std(ddof=1)/math.sqrt(size):.4f}", flush=True)

        print("Without 2015-03-02, fresh seeds. Block differences in pp")
        print("first index, Other - Random, Short - Targets, Both - Random")
        blocks = []
        for start in range(20000, 24000, 400):
            block = np.array(pool.map(reduced, range(start, start + 400), chunksize=4))
            print(start, *(f"{v:+.2f}" for v in 100 * block.mean(axis=0)), flush=True)
            blocks.append(block)
        print("Pooled, 4000 draws. Paired 95% Monte Carlo intervals")
        summary(np.vstack(blocks))


if __name__ == "__main__":
    main()
