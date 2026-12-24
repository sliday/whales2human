"""Replay T-429's 3 ms seeds with and without the original listener veto."""

import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
sys.dont_write_bytecode = True

import numpy as np


DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
LAGS = np.arange(-2.0, 5.0)


def load_neighbor(filename):
    path = Path(__file__).resolve().parent.parent / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_clicks(path, original):
    tags = {tag for pair in original.EXACT for tag in pair}
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    if digest != DIGEST:
        raise ValueError(f"S429C SHA-256 mismatch: {digest}")
    clicks = original.read(path, tags)
    return original.known({
        tag: original.usual(times[np.isfinite(times)])
        for tag, times in clicks.items()
    })


def removed_per_lag(removed, sent, shift):
    times, _, eligible = sent
    counts = []
    for lag in LAGS:
        index = np.searchsorted(times, removed - shift - lag, side="right") - 1
        elapsed = removed - shift - lag - times[index]
        counts.append(np.count_nonzero((index > 0) & eligible[index] & (elapsed < 1.5)))
    return counts


def calculate(path):
    original = load_neighbor("next_click.py")
    source, clicks = load_clicks(path, original)
    clicks = {tag: clicks[tag] for pair in source for tag in pair}
    pairs, streams = original.setup(source, clicks, exact=True)
    veto = {
        tag: original.beside(times, streams[tag][4])
        for tag, times in clicks.items()
    }
    references, mean, sd = original.null(
        lambda d, shift: original.timing(
            streams[pairs[d][0]][0], streams[pairs[d][1]][3], pairs[d][2] + shift, LAGS
        ),
        pairs,
    )
    if not np.all(np.isfinite(sd) & (sd > 0)):
        raise ValueError(f"Invalid reference SD: {sd}")
    reference_scores = (references - mean[:, None]) / sd[:, None]

    trials = np.empty((2, len(pairs), 40))
    unfiltered_counts = np.zeros(len(pairs), dtype=int)
    removed_counts = np.zeros((len(pairs), len(LAGS)), dtype=int)
    for seed in range(40):
        rng = np.random.default_rng([100, seed, 3])
        for d, (listener, partner, offset) in enumerate(pairs):
            shifted = offset + rng.choice([-1, 1]) * rng.uniform(130, 1100)
            sent = streams[partner][3]
            synthetic = original.plant(
                clicks[listener], sent, shifted, .003, rng.uniform(0, 6.28), rng
            )
            anchors, changes = original.listener(synthetic)
            original_index = np.searchsorted(synthetic, anchors)
            keep = ~veto[listener][original_index]
            unfiltered_counts[d] += len(anchors)
            removed_counts[d] += removed_per_lag(anchors[~keep], sent, shifted)
            for arm, heard in enumerate(((anchors, changes), (anchors[keep], changes[keep]))):
                raw = original.timing(heard, sent, shifted, LAGS)
                trials[arm, d, seed] = (raw - mean[d]) / sd[d]
    return original, pairs, reference_scores, trials, unfiltered_counts, removed_counts


def decisions(original, pairs, reference, trials):
    dates = sorted({pair[0][:8] for pair in pairs})
    pools = [{}, *({"leave": day} for day in dates), {"only": original.NEW}]
    reference_pool = np.array([original.pool(reference, pairs, **group) for group in pools])
    trial_pool = np.array([
        [original.pool(arm, pairs, **group) for group in pools]
        for arm in trials
    ])
    if not (np.isfinite(reference_pool).all() and np.isfinite(trial_pool).all()):
        raise ValueError("Missing date-level pool or nonfinite reference")
    ranks = 1 + (reference_pool[None, :, :, None] >= trial_pool[:, :, None, :]).sum(axis=2)
    return dates, ranks


def summarizes(ranks):
    all_dates = ranks[:, 0] <= 2
    omitted = ranks[:, 1:-1] <= 10
    subset = ranks[:, -1] <= 10
    leave = all_dates & omitted.all(axis=1)
    complete = leave & subset
    return all_dates, omitted, leave, complete


def report(pairs, counts, removed, dates, ranks):
    all_dates, omitted, leave, complete = summarizes(ranks)
    before, after = complete
    changes = after.astype(int) - before
    draws = np.random.default_rng(429).integers(0, 40, size=(10_000, 40))
    lower, upper = np.quantile(changes[draws].mean(axis=1), [.025, .975])
    print("gates (out of 40)             published  corrected")
    for label, passed in (("all dates", all_dates), ("+ every date omitted", leave),
                          ("+ four-date subset", complete)):
        print(f"{label:30s}{passed[0].sum():9d}{passed[1].sum():11d}")
    print("full both/pass-loss/gain/neither:",
          int((before & after).sum()), int((before & ~after).sum()),
          int((~before & after).sum()), int((~before & ~after).sum()))
    print(f"corrected minus published: {changes.mean():+.3f} [{lower:+.3f}, {upper:+.3f}]")
    print("leave date out   p<=.01 published corrected   p<=.05 published corrected")
    for i, day in enumerate(dates):
        strict = (ranks[:, i + 1] <= 2).sum(axis=1)
        weak = omitted[:, i].sum(axis=1)
        print(f"{day:16s}{strict[0]:12d}{strict[1]:10d}{weak[0]:16d}{weak[1]:10d}")
    print("seed ranks (all, omissions in order above, four-date subset)")
    for seed in range(40):
        print(f"{seed:02}: {ranks[0, :, seed].tolist()} {ranks[1, :, seed].tolist()}")
    print("direction    original eligible B anchors; removed at lags -2 to +4 s")
    for (b, a, _), n, lag_counts in zip(pairs, counts, removed):
        print(f"{a} -> {b}: {n}; {lag_counts.tolist()}")
    print("all direction/lag removals across seeds:", removed.sum())
    if before.sum() != 38:
        print("REPLAY DISCREPANCY: expected 38/40 published full recoveries")
    elif after.sum() < 36 and -changes.sum() >= 4:
        print("MATERIAL REDUCTION")
    else:
        print("NO MATERIAL REDUCTION UNDER THE PLAN")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    args = parser.parse_args()
    original, pairs, reference, trials, counts, removed = calculate(args.clicks)
    dates, ranks = decisions(original, pairs, reference, trials)
    report(pairs, counts, removed, dates, ranks)


if __name__ == "__main__":
    main()
