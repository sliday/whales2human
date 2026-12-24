"""Paired stress test for T-1533. See content-loss-plan.md. Requires NumPy."""
import argparse
import csv
import math
import multiprocessing as mp
from collections import Counter

import numpy as np

import content_test as ct
import content_test_review as review

ARMS = ("Random", "Other", "Files", "Both", "Short", "Targets", "Matched")


def links(records, keep):
    """Target -> (cue, lag), with stable indices across deletions, and surviving files."""
    pairs, files, offset = {}, [], 0
    for r, (_, a, b) in enumerate(records):
        sides = []
        for calls in (a, b):
            ids = [i for i in range(offset, offset + len(calls)) if keep[i]]
            sides.append((ids, [calls[i - offset] for i in ids]))
            offset += len(calls)
        before = len(pairs)
        for (own, x), (other, y) in (sides, sides[::-1]):
            for k, j, _ in ct.cues(x, y):
                pairs[own[k]] = (other[j], x[k][0] - y[j][1])
        if len(pairs) > before:
            files.append(r)
    return pairs, files


def masks(records, pairs, keys, order):
    """All alternatives spend the exact random budget. No types enter here."""
    budget = int((keys < .11).sum())
    lengths = [len(a) + len(b) for _, a, b in records]
    file = np.repeat(np.arange(len(records)), lengths)
    other = np.concatenate([np.repeat([False, True], [len(a), len(b)]) for _, a, b in records])
    if other.sum() < budget:
        raise ValueError("not enough nonwearer calls")
    rank = keys.argsort(kind="stable")
    all_ids, others = rank, rank[other[rank]]

    def clustered(ids):
        counts = np.bincount(file[ids], minlength=len(order))
        target = round(.67 * budget)
        stop = max(math.ceil(len(order) / 10), np.searchsorted(counts[order].cumsum(), target) + 1)
        inside = np.isin(file[ids], order[:stop])
        take = max(target, budget - int((~inside).sum()))
        return np.r_[ids[inside][:take], ids[~inside][:budget - take]], stop

    lag = np.full(len(keys), np.inf)
    for k, (_, seconds) in pairs.items():
        lag[k] = seconds
    short = rank[lag[rank].argsort(kind="stable")][:budget]

    # Post hoc. Preserve eligibility, then also the file and side mix of Short.
    eligible = rank[np.isfinite(lag[rank])]
    fallback = short[len(eligible):]
    targets = np.r_[eligible[:budget], fallback]
    group = 2 * file + other
    quota = Counter(group[short[:len(eligible)]])
    matched = list(fallback)
    for k in eligible:
        if quota[group[k]]:
            matched.append(k)
            quota[group[k]] -= 1
    if Counter(group[matched]) != Counter(group[short]):
        raise ValueError("file and side quotas changed")
    for ids, prefix in ((all_ids[:budget], 0), (others[:budget], 0), clustered(all_ids),
                        clustered(others), (short, 0), (targets, 0), (matched, 0)):
        keep = np.ones(len(keys), bool)
        keep[ids] = False
        if (~keep).sum() != budget:
            raise ValueError("unmatched deletion budget")
        yield keep, int(other[~keep].sum()), prefix


def subset(records, keep, files):
    rows, result = iter(keep), []
    for r, (d, a, b) in enumerate(records):
        x = [v for v in a if next(rows)]
        y = [v for v in b if next(rows)]
        if r in files:
            result.append((d, x, y))
    return result


def score(records, i):
    """Only the frozen component of ct.scores, with the parent's turns and tie rule."""
    if not records:
        return 100
    e = ct.Events(records)
    copy = (np.eye(e.k) - e.q) / np.sqrt(e.q)

    def statistic(shift):
        z = ct.table(e, e.cue(shift))[1]
        return (ct.without(z, copy, e.habit) ** 2).sum()

    observed = statistic(np.zeros(len(e.size), int))
    rng = np.random.default_rng([20261223, i])
    return 1 + sum(statistic(e.shift(rng)) >= observed - 1e-12 for _ in range(99))


def draw(job):
    leave_out, i = job
    rng = np.random.default_rng([20261222, i])
    base = ct.unpaired(ct.DATA[leave_out], rng)
    planted = review.in_order(base, .125, rng)
    keys = rng.random(sum(len(a) + len(b) for _, a, b in base))
    order = rng.permutation(len(base))
    old, _ = links(base, np.ones(len(keys), bool))
    result = []
    for keep, other, prefix in masks(base, old, keys, order):
        after, files = links(base, keep)
        same = sum(old[k][0] == after[k][0] for k in old.keys() & after.keys())
        new = len(after.keys() - old.keys())
        yes, no = (subset(t, keep, files) for t in (planted, base))
        result.append((len(keys), int((~keep).sum()), other, len(old), len(after), same,
                       len(after) - same - new, new, len(old.keys() - after.keys()),
                       len(base), prefix, score(yes, i), score(no, i)))
    return result


def init(folder):
    records = ct.whales(folder, "S19A")
    groups, days = review.joined(folder, "S19A")
    largest = next(groups[d] for d in groups if days[d] == "2015-03-02")
    ct.DATA[False] = ct.DATA["S19A"] = records
    ct.DATA[True] = [r for r in records if groups[r[0]] != largest]
    ct.answers = review.incomplete  # reproduce review.missing via ct.one, including on Windows


def replay(i):
    p, n, _ = ct.one((dict(who="S19A", plant=("answers", .125, .11)), i))
    return n, p[ct.FROZEN] <= .05


def wilson(p, n):
    v = 1.96 ** 2 / n
    mid, half = p + v / 2, math.sqrt(v * (p * (1 - p) + v / 4))
    return 100 * (mid - half) / (1 + v), 100 * (mid + half) / (1 + v)


def report(rows):
    n = len(rows)
    print("arm      calls   drop  other before  after   same change    new   lost  files prefix  (means)")
    for name, arm in zip(ARMS, rows.transpose(1, 0, 2)):
        print(f"{name:7}", " ".join(f"{v:6.1f}" for v in arm[:, :-2].mean(axis=0)))
    print(f"arm     hits/{n}   gain/loss vs Random    delta pp (95% MC)     null hits (95% Wilson %)")
    hits = (rows[:, :, -2] <= 5).astype(int)

    def contrast(d):
        change, half = 100 * d.mean(), 196 * d.std(ddof=1) / math.sqrt(n)
        return f"{sum(d > 0):3}/{sum(d < 0):3}       {change:+6.2f} [{change-half:+6.2f},{change+half:+6.2f}]"

    for j, name in enumerate(ARMS):
        null = int((rows[:, j, -1] <= 5).sum())
        low, high = wilson(null / n, n)
        print(f"{name:7} {hits[:, j].sum():4} ({100*hits[:, j].mean():5.1f}%)"
              f"   {contrast(hits[:, j] - hits[:, 0])}"
              f"    {null:3} ({100*null/n:4.1f}%) [{low:.2f},{high:.2f}]")
    for control in ("Targets", "Matched"):
        print("Post hoc Short minus", control, contrast(hits[:, ARMS.index("Short")] - hits[:, ARMS.index(control)]))
    for diff in (-1, 1):
        at = np.flatnonzero(hits[:, 3] - hits[:, 0] == diff)
        if len(at):
            i = at[0]
            print(f"First Both minus Random {diff:+}: draw {10000+i}, p x 100 in arm order", *rows[i, :, -2])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--csv", help="optional per-draw counts and p values, no source rows")
    args = p.parse_args()
    init(args.data)
    recs = ct.DATA[False]
    counts = Counter()
    for d, a, b in recs:
        counts[d] += len(ct.cues(a, b)) + len(ct.cues(b, a))
    groups, days = review.joined(args.data, "S19A")
    for d in groups:
        print(days[d], "encounter", groups[d] + 1, "pairs", counts[d])
    p, n, _ = ct.test(recs, np.random.default_rng(20261222), 1999)
    print("S19A recordings, calls, pairs, p", len(recs), sum(len(a)+len(b) for _, a, b in recs), n, p[ct.FROZEN])
    with mp.get_context("spawn").Pool(args.workers, init, [args.data]) as pool:
        pairs, found = zip(*pool.map(replay, range(200)))
        print("T-1533 review, mean pairs and hits/200", np.mean(pairs), sum(found), flush=True)
        if (n, p[ct.FROZEN], round(np.mean(pairs)), sum(found)) != (897, .222, 721, 192):
            raise ValueError("check T-1533 replay before interpreting the audit")
        results = []
        for omit, size in [(False, 1000), (True, 400)]:
            rows = np.array(pool.map(draw, [(omit, 10000+i) for i in range(size)], chunksize=4))
            print("\nWithout 2015-03-02" if omit else "\nAll dates")
            report(rows)
            results.append(rows)
    if args.csv:
        with open(args.csv, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(("omit_march2 draw arm calls drop other before after same changed new lost "
                             "files prefix plant_p100 null_p100").split())
            for omit, rows in enumerate(results):
                for i, arms in enumerate(rows, 10000):
                    for name, row in zip(ARMS, arms):
                        writer.writerow((omit, i, name, *row))


if __name__ == "__main__":
    main()
