"""Does the pulse interval of a whale change with depth and after a deep dive? See plan.md.

Usage: python3 -I experiments/cold-head/score.py S19A.csv S06_DIR --planted | --real
Needs NumPy, SciPy and pandas.
"""
import hashlib
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.stats

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def disputed(d):
    """Rows of one coda credited to the wearers of two tags on one date: same clicks, one clock offset."""
    gaps, skip = d[[f"ICI{k}" for k in range(1, 41)]].fillna(0), set()
    for _, g in d.groupby(d.Tag.str[:-1]):
        for one, two in itertools.combinations(sorted(g.Tag.unique()), 2):
            a, b = g.index[g.Tag == one], g.index[g.Tag == two]
            r, c = np.nonzero(np.abs(gaps.loc[a].values[:, None] - gaps.loc[b].values).max(2) < .002)
            if len(r):
                lag = d.TsTo[a[r]].values - d.TsTo[b[c]].values
                ok = np.abs(lag - np.median(lag)) < 1
                skip |= set(a[r[ok]]) | set(b[c[ok]])
    return sorted(skip)


def read(table, folder):
    if hashlib.sha256(pathlib.Path(table).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    d = pd.read_csv(table)
    d = d[(d.Tag != "sw133b") & (d.Focal == 1)]
    d = d.drop(index=disputed(d))
    ipi = d[[f"IPI{k}" for k in range(1, 41)]].apply(pd.to_numeric, errors="coerce")
    d["ipi"] = ipi.where(ipi > 0).median(axis=1)
    out = []
    for tag, g in d.groupby("Tag"):
        m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"sw??_{tag[2:]}prh*.mat")), variable_names=["p", "fs"])
        p, fs = m["p"].ravel(), float(m["fs"].squeeze())
        n = int(len(p) / fs)
        z = p[np.round(np.arange(n) * fs).astype(int).clip(0, len(p) - 1)]
        g = g[g.TsTo < n - 1].sort_values("TsTo")
        at = g.TsTo.values.astype(int)
        deep = np.flatnonzero(z > 300)
        k = np.searchsorted(deep, at)
        since = np.where(k > 0, (at - deep[np.maximum(k - 1, 0)]) / 60, np.inf) if len(deep) else np.full(len(at), np.inf)
        y = np.log(g.ipi / g.ipi.median()).values
        ok = np.abs(y) < np.log(1.05)
        # a rested call needs 30 minutes of record before it
        rested = (since >= 30) & (at >= 1800)
        out.append(pd.DataFrame(dict(tag=tag, day=tag[:-1], at=at, depth=z[at], y=y, after=since < 15, rested=rested))[ok])
    return pd.concat(out, ignore_index=True)


def slopes(g, rng, k):
    """Slope of ln IPI on depth in rested codas: the true one first, then with depths turned."""
    g = g[g.rested]
    n = len(g)
    if n < 10 or np.ptp(g.depth) < 80:
        return None
    x, y = g.depth.values / 100, g.y.values - g.y.mean()
    turn = np.r_[0, rng.integers(1, n, k)]
    x = x[(np.arange(n) + turn[:, None]) % n]
    x = x - x.mean(1, keepdims=True)
    return x @ y / (x * x).sum(1)


def colds(g, rng, k):
    """Codas after a deep dive minus rested ones within 25 m: the true labels first, then turned."""
    z, y, n = g.depth.values, g.y.values, len(g)
    near = (np.abs(z[:, None] - z) <= 25).astype(float)
    turn = np.r_[0, rng.integers(1, n, k)] if n > 1 else np.zeros(k + 1, int)
    place = (np.arange(n) + turn[:, None]) % n
    a, r = g.after.values[place], g.rested.values[place].astype(float)
    count = r @ near
    mean = np.divide((r * y) @ near, count, out=np.zeros(r.shape), where=count > 0)
    use = a & (count > 0)
    size = use.sum(1)
    if size[0] < 5:
        return None
    return np.divide(((y - mean) * use).sum(1), size, out=np.full(k + 1, np.nan), where=size >= 5)


def test(d, measure, rng, k):
    t = {tag: v for tag, g in d.groupby("tag") if (v := measure(g, rng, k)) is not None}
    t = pd.DataFrame(t)
    v = t.T.groupby(t.columns.str[:-1]).mean().T.values  # draws by dates
    real, null = v[0].mean(), np.nanmean(v[1:], 1)
    null = null[np.isfinite(null)]
    return t.iloc[0], v[0], (1 + np.sum(np.abs(null - null.mean()) >= abs(real - null.mean()))) / (1 + len(null))


def main():
    d, rng = read(*sys.argv[1:3]), np.random.default_rng(1)
    if "--planted" in sys.argv:
        for size in (0, .0025, .005, .01):
            hits, seen = 0, []
            for _ in range(200):
                parts = []
                for _, g in d.groupby("tag"):
                    k = rng.integers(len(g))
                    g = g.assign(after=np.roll(g.after.values, k), rested=np.roll(g.rested.values, k))
                    parts.append(g.assign(y=g.y + np.log(1 - size) * g.after))
                t, v, p = test(pd.concat(parts), colds, rng, 300)
                hits += p < .025 and v.mean() < 0
                seen.append(v.mean())
            print(f"shorter by {100 * size:.2f}% after a deep dive: mean {100 * np.mean(seen):+.2f}%, found {hits / 200:.2f}", flush=True)
        return
    for name, measure in (("1 depth, per 100 m", slopes), ("2 after a deep dive", colds)):
        t, v, p = test(d, measure, rng, 5000)
        half = scipy.stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
        print(f"{name:20} tags {len(t)}, dates {len(v)}: {100 * v.mean():+.2f}% ({100 * (v.mean() - half):+.2f} to {100 * (v.mean() + half):+.2f})  p {p:.4f}  dates below zero {np.sum(v < 0)}")
        print("    " + ", ".join(f"{k} {100 * x:+.2f}" for k, x in t.items()))


if __name__ == "__main__":
    main()
