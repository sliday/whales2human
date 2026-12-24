"""T-354. Does a feeding buzz mark a change in effort that another whale follows?"""
import argparse
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = ("241a 241b", "244a 245a", "255b 255c", "259a 259b")
B = "s0 s1 s2 s3 z0 z1 z2 z3 depth step magnitude travel".split()
CONTEXT = B + ["a_" + k for k in B if k != "z3"] + ["gap", "lag"]


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S160W Supplementary_data.Rdata")
    data = rdata.read_rda(path)
    m = data["mtab"]
    m["row"] = np.arange(1, len(m) + 1)
    m["base"] = data["fitBool_baseline"]
    tags = {}
    for name in " ".join(PAIRS).split():
        g = m[m.ind == "sw19_" + name].sort_values("datetime")
        t = np.rint(g.datetime.to_numpy() * 1000).astype(np.int64)
        assert np.all(np.diff(t) == 60000)
        s, z, d = (g[k].to_numpy() for k in ("fluken", "BUZZ_pres", "depth_first"))
        valid = np.isfinite(s) & (s >= 0) & (s == np.floor(s))
        history = {}
        for i in range(4, len(t)):
            h = slice(i - 4, i)
            w = slice(i - 4, i + 1)
            if (g.base.to_numpy()[w].all() and np.isfinite(d[w]).all()
                    and valid[h].all() and np.isin(z[h], [0, 1]).all()):
                step = d[i] - d[i - 1]
                history[i] = [*s[h], *z[h], d[i], step, abs(step), d[i] - d[i - 4]]
        tags[name] = t, g.row.to_numpy(), np.where(valid, s, np.nan), history
    return tags


def change(h):
    return h[3] - sum(h[:3]) / 3


def examples(tags):
    rows = []
    for group, pair in enumerate(PAIRS):
        for a, b in (pair.split(), pair.split()[::-1]):
            at, ar, _, ah = tags[a]
            bt, br, y, bh = tags[b]
            counts = Counter()
            for i, t in enumerate(bt):
                j = (t - 30000 - at[0]) // 60000  # A end boundary
                if i not in bh:
                    counts["B history/mask"] += 1
                elif not np.isfinite(y[i]):
                    counts["follow-up"] += 1
                elif j not in ah:
                    counts["A coverage/history/mask"] += 1
                elif min(ah[j][8], bh[i][8]) < 100:
                    counts["shallow"] += 1
                else:
                    counts["kept"] += 1
                    lag = (t - at[j]) / 1000
                    assert 30 <= lag < 90
                    features = bh[i] + ah[j][:7] + ah[j][8:]
                    features += [abs(ah[j][8] - bh[i][8]), lag]
                    rows.append(dict(group=group, donor=a, i=i, A=ar[j-1], B=br[i],
                                     y=y[i], flag=ah[j][7], x=change(ah[j]),
                                     prior=change(bh[i]), **dict(zip(CONTEXT, features, strict=True))))
            print(a, b, len(bt), dict(counts))
    return pd.DataFrame(rows)


def ridge(train, test, cols):
    x = train[cols].to_numpy()
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    x = (x - mu) / sd
    y = train.y.to_numpy()
    beta = np.linalg.solve(x.T @ x + 10 * np.eye(len(cols)), x.T @ (y - y.mean()))
    return np.maximum(0, y.mean() + ((test[cols].to_numpy() - mu) / sd) @ beta)


def predict(rows):
    out = []
    for group, test in rows.groupby("group"):
        train = rows[rows.group != group]
        base = ridge(train, test, CONTEXT)
        main = ridge(train, test, CONTEXT + ["flag"])
        dx = .1 * test.x
        out.append(test.assign(own=ridge(train, test, B), context=base,
                               cue=np.maximum(0, base + dx * test.flag),
                               always=np.maximum(0, base + dx), main=main,
                               both=np.maximum(0, main + dx * test.flag)))
    return pd.concat(out, ignore_index=True)


def scores(p):
    cols = ["s3", "own", "context", "cue", "always", "main", "both"]
    loss = p[cols].sub(p.y, axis=0).pow(2)
    diff = loss.context - loss.cue
    by = loss.groupby(p.group).mean()
    return by, ((diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())


def rotations(p):
    # A rotated positive substitutes 'always' for context at just that row.
    rng = np.random.default_rng(20261220)
    gain = ((p.y - p.context)**2 - (p.y - p.always)**2).to_numpy()
    draws = []
    for _, g in p.groupby("group"):
        sample = np.zeros(999)
        for _, d in g.groupby("donor"):
            for run in np.split(d.index.to_numpy(), np.flatnonzero(np.diff(d.i) != 1) + 1):
                f = p.flag.to_numpy()[run]
                n = len(f)
                shifts = rng.integers(1, n, size=999) if n > 1 else np.zeros(999, int)
                sample += f[(np.arange(n) - shifts[:, None]) % n] @ gain[run]
        draws.append(sample / len(g))
    return np.mean(draws, axis=0)


def floored_limit(p, column):
    """Minimize the equal-pair quadratic on each interval of constant active set."""
    base, y = p[column].to_numpy(), p.y.to_numpy()
    z = (p.x * p.flag).to_numpy()
    w = 1 / (p.groupby("group").y.transform("size").to_numpy() * p.group.nunique())
    edges = np.unique(np.r_[0, -base[z < 0] / z[z < 0], np.inf])

    def loss(k):
        return w @ (y - np.maximum(0, base + k*z))**2

    best = (loss(0), 0.)
    for lo, hi in zip(edges, edges[1:]):
        mid = (lo + hi) / 2 if np.isfinite(hi) else lo + 1
        active = w * (base + mid*z > 0)
        denom = active @ (z*z)
        k = np.clip((active*z) @ (y-base) / denom, lo, hi) if denom else lo
        best = min(best, (loss(k), k))
    print(column, "MSE at .10, best weight, best MSE", loss(.1), best[1], best[0])


def report(rows, cases):
    p = predict(rows)
    by, counts = scores(p)
    print("counts, flags, lag and wins/ties/losses")
    for a, d in p.groupby("donor"):
        print(a, len(d), int(d.flag.sum()), d.lag.unique(), *scores(d)[1])
    print("all", len(p), int(p.flag.sum()), *counts)
    print(by.to_string(float_format="%.8f"))
    print("equal pair", by.mean().round(8).to_dict())
    for name, d in [("marked", p[p.flag == 1]), ("no agreement", p[p.x * p.prior <= 0])]:
        sub, wtl = scores(d)
        print(name, len(d), *wtl, sub[["context", "cue"]].mean().round(8).to_dict())
    gain = (by.context - by.cue).mean()
    null = rotations(p)
    print("gain, rotated mean, at least as good", gain, null.mean(), (null >= gain).sum())
    for group in by.index:
        reduced, _ = scores(predict(rows[rows.group != group]))
        print("omit", group, (reduced.context - reduced.cue).mean())
    z = p.flag * p.x
    cross = (z * (p.y - p.context)).groupby(p.group).mean()
    square = (z*z).groupby(p.group).mean()
    weight = max(0, cross.mean() / square.mean())
    print("cross", cross.to_list(), "mean square", square.mean(),
          "best weight", weight, "saving", weight**2 * square.mean())
    floored_limit(p, "context")
    floored_limit(p, "own")
    for group in by.index:
        print("drop scores", group, end=" ")
        floored_limit(p[p.group != group], "context")
    if cases:
        for r in p.itertuples():
            print("case", r.donor, r.A, r.B, int(r.flag), r.x, r.prior,
                  r.y - r.context, r.y - r.cue)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    report(examples(load(args.archive)), args.cases)
