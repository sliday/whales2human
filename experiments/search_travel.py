"""Forecast a lower bound on B's vertical travel from A's marked search time."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GROUPS = {"sw05_199": "abc", "sw17_182": "ab", "sw17_186": "ab"}
FIELDS = "depth_first depth_mean pitch_mean fl_rate nBUZZ BUZZ_prop RC_prop".split()


def read_tags(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Expected the S148M archive in search-travel-plan.md")
    frame = rdata.read_rda(path)["mtab"]
    tags = {}
    for prefix, order in GROUPS.items():
        for tag in order:
            name = prefix + tag
            rows = frame[frame.Tag_ID == name]
            time = np.rint(rows.Start_UTC.to_numpy() * 1000).astype(np.int64)
            assert np.all(np.diff(time) == 60000)
            x = rows[FIELDS].to_numpy(dtype=float, na_value=np.nan)
            base = (rows.Session == "Baseline").to_numpy(dtype=bool)
            good = base & np.isfinite(x).all(axis=1)
            assert (x[good, -2:] >= 0).all() and (x[good, -2:].sum(1) <= 60.000001).all()
            tags[name] = time, x, base, good, rows.index.to_numpy()
            endpoints = [datetime.fromtimestamp(t / 1000, timezone.utc).isoformat()
                         for t in (time[0], time[-1] + 60000)]
            print(name, len(rows), *endpoints)
    return tags


def travel(start, mean, end):
    return abs(mean - start) + abs(end - mean)


def history(x, k):
    d = x[k, 0]
    prev = x[k-5:k]
    steps = d - prev[[-1, -3, -5], 0]
    moves = travel(prev[:, 0], prev[:, 1], x[k-4:k+1, 0])
    return [d, *steps, abs(steps[0]), d > 300, d > 600, *prev[-1, 2:],
            prev[-3:, -1].mean(), prev[:, -1].mean(), abs(prev[-1, 2]),
            abs(prev[:, 2]).mean(), moves[-1], moves.mean()]


def inputs(a, i, b, j):
    own = history(b, j)
    both = own + history(a, i) + list(a[i, 1:-1]) + [abs(a[i, 1] - b[j, 0])]
    return own, both, a[i, -1]


def select(tags, shift=0, buffer=30, reverse=False, audit=False):
    """Apply gates in plan order. A times move by shift seconds."""
    rows = []
    for group, order in GROUPS.items():
        counts = Counter()
        if reverse and order == "abc":
            order = "acb"
        for src, dst in zip(order, order[1:] + order[0]):
            ta, a, _, good_a, ar = tags[group + src]
            tb, b, base, good_b, br = tags[group + dst]
            starts = ta + shift * 1000
            indices = np.searchsorted(starts, tb - (60 + buffer)*1000, side="right") - 1
            for j, i in enumerate(indices):
                if not base[j] or not np.isfinite(b[j, 0]):
                    counts["B boundary"] += 1
                elif j < 5 or not good_b[j-5:j].all():
                    counts["B history"] += 1
                elif b[j, 0] < 100 or b[j-1, -1] <= 0:
                    counts["B shallow/inactive"] += 1
                elif i < 5 or tb[j] - starts[i] >= (120 + buffer)*1000 or not good_a[i-5:i+1].all():
                    counts["A coverage"] += 1
                elif a[i, 0] < 100 or a[i-1, -1] <= 0:
                    counts["A shallow/inactive"] += 1
                else:
                    own, both, r = inputs(a, i, b, j)
                    if audit:
                        # Give the feature builder only completed rows and B's first depth.
                        past = b[:j+1].copy()
                        past[j, 1:] = np.nan
                        assert (own, both, r) == inputs(a[:i+1], i, past, j)
                    if j+1 == len(b) or not np.isfinite([*b[j, 1:3], b[j+1, 0]]).all():
                        counts["missing r>=30" if r >= 30 else "missing r<30"] += 1
                        continue
                    counts["scored"] += 1
                    net = abs(b[j+1, 0] - b[j, 0])
                    y = travel(b[j, 0], b[j, 1], b[j+1, 0])
                    assert y >= net - 1e-8
                    prior = travel(b[j-2, 0], b[j-2, 1], b[j-1, 0])
                    rows.append(dict(group=group, direction=group+src+dst,
                                     ar=ar[i], br=br[j], hour=tb[j]//3600000,
                                     lag=(tb[j]-starts[i])/1000-60,
                                     own=own, both=both, r=r, last=own[-2],
                                     stable=own[-2] >= prior, pitch=abs(b[j, 2]),
                                     net=net, y=y))
        if audit:
            print("gates", group, sum(counts.values()), dict(counts))
    d = pd.DataFrame(rows)
    assert d.br.is_unique and d.lag.between(buffer, buffer+60, inclusive="left").all()
    return d


def ridge(train, column, targets):
    x = np.stack(train[column])
    mean, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    z = (x - mean) / sd
    y = train[targets].to_numpy()
    intercept = y.mean(axis=0)
    slopes = np.linalg.solve(z.T @ z + 20*np.eye(z.shape[1]), z.T @ (y - intercept))

    def predict(test):
        return intercept + (np.stack(test[column]) - mean) / sd @ slopes
    return predict


def score(train_pool, d):
    d = d.copy()
    for group, test in d.groupby("group"):
        train = train_pool[train_pool.group != group]
        d.loc[test.index, "H"] = ridge(train, "own", ["y"])(test).ravel().clip(0)
        d.loc[test.index, ["raw", "q"]] = ridge(train, "both", ["y", "r"])(test)
    d["q"] = d.q.clip(0, 60)
    d["e"] = d.r - d.q
    d["C"] = d.raw.clip(0)
    d["F"] = (d.raw - 0.1*d.e).clip(0)
    d["opposite"] = (d.raw + 0.1*d.e).clip(0)
    d["gain"] = (d.C - d.y)**2 - (d.F - d.y)**2
    return d


def summary(d, by="group"):
    losses = d[["last", "H", "C", "F", "opposite"]].sub(d.y, axis=0)**2
    checks = pd.DataFrame(dict(positive=d.e > 0, negative=d.e < 0,
                               better=d.gain > 0, worse=d.gain < 0,
                               extra=d.y > d.net + 1e-8, flat=d.pitch <= .10,
                               flat10=(d.pitch <= .10) & (d.y >= 10)))
    means = losses.groupby(d[by]).mean()
    return pd.concat([d.groupby(by).size().rename("n"), checks.groupby(d[by]).sum(),
                      means, d.groupby(by).gain.mean()], axis=1)


def rotate(d):
    """Shift the surprise, keeping cue timing within the direction and hour."""
    rng = np.random.default_rng(549)
    n = 1999
    null = np.zeros(n)
    movable = 0
    size = d.groupby("group").size()
    for (direction, _), block in d.groupby(["direction", "hour"], sort=True):
        # Within each direction data were appended in increasing B time.
        k = len(block)
        if k > 1:
            movable += k
        shifts = rng.integers(k, size=n)
        idx = (np.arange(k) - shifts[:, None]) % k
        pred = np.maximum(0, block.raw.to_numpy() - .1*block.e.to_numpy()[idx])
        loss = (pred - block.y.to_numpy())**2
        null += (((block.C - block.y)**2).sum() - loss.sum(axis=1)) / (len(size)*size[direction[:-2]])
    gain = d.groupby("group").gain.mean().mean()
    exceed = int((null >= gain).sum())
    print("rotations", movable, "movable", exceed, ">= observed", np.quantile(null, [.025, .975]))
    return (exceed + 1) / (n + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    tags = read_tags(args.archive)
    primary = select(tags, audit=True)
    d = score(primary, primary)
    table = summary(d)
    print(table.to_string(), summary(d, "direction").to_string(), sep="\n")
    avg = table[["last", "H", "C", "F", "opposite", "gain"]].mean()
    print("equal groups", avg.to_dict(), "lag", d.lag.min(), d.lag.max())
    print("follow-up by r>=30", d.groupby(d.r >= 30).size().to_dict())
    deletion = {g: table.drop(g).gain.mean() for g in table.index}
    print("omit one score", deletion)
    stable = summary(d[d.stable])
    print("not already decreasing", stable.n.sum(), stable.gain.to_dict(), stable.gain.mean())
    tail = rotate(d)
    for name, options in [("A-20", dict(shift=-20)), ("A+20", dict(shift=20)),
                          ("60s", dict(buffer=60)), ("reverse trio", dict(reverse=True))]:
        alt = score(primary, select(tags, **options))
        same = len(alt.merge(d, on=["ar", "br"]))
        print(name, len(alt), "same pairs", same, "gain", summary(alt).gain.mean())
    if not ((table.n >= 50) & (table.positive >= 10) & (table.negative >= 10)).all():
        verdict = "inconclusive support"
    elif avg.gain <= 0 or (table.gain > 0).sum() < 2:
        verdict = "retire"
    elif (avg.gain >= .01*avg.C and avg.F < min(avg.H, avg["last"])
          and min(deletion.values()) > 0 and stable.gain.mean() > 0 and tail <= .05):
        verdict = "candidate"
    else:
        verdict = "inconclusive"
    print("verdict", verdict, "rotation tail", tail)
    if args.cases:
        columns = "direction ar br lag r q e stable pitch net y last H raw C F gain".split()
        d[columns].to_csv(sys.stdout, index=False)


if __name__ == "__main__":
    main()
