"""Does the gap between searching clicks foretell where the whale goes next? See plan.md.

Usage: python3 -I score.py clall.txt ListOfTagsUsed.txt --dominica | --count | --planted | --real      (NumPy, pandas)
"""
import re
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)


def rows(t, z):
    """(dive, place, depth, speed now, speed before, log gap, speed later), speeds in m/s, plus is down, one row every 10 s of the search phase"""
    ok = np.isfinite(z)
    t, z = t[ok], z[ok]
    g = np.diff(t)
    bad = t[:-1][(g < .25) | (g > 4)]
    at = lambda s: np.interp(s, t, z)
    out, cut = [], np.r_[0, np.flatnonzero(g > 180) + 1, len(t)]
    for n, (a, b) in enumerate(zip(cut, cut[1:])):
        if b - a < 300 or z[a:b].max() < 200:
            continue
        deep = np.flatnonzero(z[a:b] > .7 * z[a:b].max()) + a
        lo, hi = t[deep[0]], t[deep[-1]]
        if hi - lo < 300:
            continue
        for s in np.arange(lo + 40, hi - 50, 10):
            if np.searchsorted(bad, s - 40) != np.searchsorted(bad, s + 45):
                continue
            i, j = np.searchsorted(t, (s - 10, s))
            if j - i < 5:
                continue
            out.append((n, (s - lo) / (hi - lo), at(s), (at(s) - at(s - 10)) / 10, (at(s - 10) - at(s - 30)) / 20, np.log(np.median(g[i:j - 1])), (at(s + 40) - at(s + 10)) / 30))
    return np.array(out).reshape(-1, 7)


def slope(w, y=None):
    """slope of the speed later on the gap within dives; depth, place, speed now and before with their squares taken out"""
    n = w[:, 0].astype(int)
    c = lambda v: v - np.bincount(n, v)[n] / np.maximum(np.bincount(n)[n], 1)
    v1, v2 = w[:, 3], w[:, 4]
    X = np.column_stack([c(v) for v in (w[:, 5], w[:, 2], w[:, 2] ** 2, w[:, 1], w[:, 1] ** 2, v1, v2, v1 * abs(v1), v2 * abs(v2), v1 * w[:, 2], v1 * w[:, 1])])
    X = X / np.maximum(X.std(0), 1e-12)
    b = np.linalg.lstsq(X, c(w[:, 6]) if y is None else y, rcond=None)[0][0]
    return b / c(w[:, 6]).std()  # both in their own spreads


def moved(w):
    """the gaps of each dive moved round"""
    w = w.copy()
    for d in np.unique(w[:, 0]):
        k = np.flatnonzero(w[:, 0] == d)
        if len(k) > 7:
            w[k, 5] = np.roll(w[k, 5], rng.integers(4, len(k) - 3))
    return w


def load(dominica):
    place = pd.read_csv(sys.argv[2], sep=None, engine="python").set_index("tag").location
    out = {}
    for tag, q in pd.read_csv(sys.argv[1], sep=" ").groupby("tag"):
        if (place.get(tag) == "Dominica" or bool(re.match(r"sw1[456]_", tag))) != dominica:
            continue
        q = q.sort_values("sss")
        w = rows(q.sss.values, q.z.values)
        if len(w) >= 100:
            out[tag] = w, place.get(tag, "not named")
    return out


def summary(word, b, D, n=500):
    b = np.array(b)
    null = np.array([np.mean([slope(moved(w)) for w, _ in D.values()]) for _ in range(n)])
    date = {}
    for i, t in enumerate(D):
        date.setdefault(re.sub(r"[a-z]+$", "", t), []).append(i)
    k = list(date.values())
    boot = [b[np.concatenate([k[i] for i in rng.integers(len(k), size=len(k))])].mean() for _ in range(4000)]
    print(f"{word}: {len(b)} tags, {len(k)} dates, slope {b.mean():+.3f} spreads (95% {np.quantile(boot, .025):+.3f} to {np.quantile(boot, .975):+.3f}), plus on {(b > 0).sum()}, gaps moved round {null.mean():+.3f}, one-sided p {(1 + (null >= b.mean()).sum()) / (n + 1):.4f}", flush=True)


if __name__ == "__main__":
    D = load("--dominica" in sys.argv)
    print(f"{len(D)} tags, {sum(len(w) for w, _ in D.values())} rows; " + ", ".join(f"{k} {v}" for k, v in pd.Series([p for _, p in D.values()]).value_counts().items()))
    if "--planted" in sys.argv:
        lim = np.quantile([np.mean([slope(moved(w)) for w, _ in D.values()]) for _ in range(200)], .975)
        for e in (0, .02, .04, .06):
            hit = 0
            for _ in range(100):
                v = []
                for w, _ in D.values():
                    w = moved(w)
                    n = w[:, 0].astype(int)
                    x = w[:, 5] - np.bincount(n, w[:, 5])[n] / np.maximum(np.bincount(n)[n], 1)
                    w[:, 6] += e * w[:, 6].std() * x / x.std()
                    v.append(slope(w))
                hit += np.mean(v) > lim
            print(f"planted slope {e:.2f}: found in {hit}% of 100 sets")
    if "--dominica" in sys.argv or "--real" in sys.argv:
        b = [slope(w) for w, _ in D.values()]
        summary("Dominica, where the method was built" if "--dominica" in sys.argv else "THE VOTE, other seas", b, D)
        if "--real" in sys.argv:
            for p in sorted({p for _, p in D.values()}):
                x = np.array([v for v, (_, q) in zip(b, D.values()) if q == p])
                print(f"   {p}: {x.mean():+.3f}, plus on {(x > 0).sum()} of {len(x)}")
