"""Does the timer of a hunting whale follow Weber's law? See plan.md.

Usage: python3 -I experiments/hunt-weber/score.py clall.txt ListOfTagsUsed.txt --count | --planted | --real   (NumPy, pandas)
"""
import sys

import numpy as np
import pandas as pd

MARK = .003  # s, error of a click time as marked, taken out as a second version
rng = np.random.default_rng(1)
EDGES = np.exp(np.arange(np.log(.25), np.log(2.2), np.log(1.15)))  # bins of the usual gap, 15% wide


def errors(t):
    """Usual gap from the ten around (without the middle three) and the error of the middle one against its neighbours"""
    g = np.diff(np.sort(t))
    n = len(g)
    if n < 200:
        return np.zeros(0), np.zeros(0)
    w = np.lib.stride_tricks.sliding_window_view(g, 13)
    ok = ((w >= .1) & (w <= 4)).all(1)
    m = np.median(np.delete(w, (5, 6, 7), 1), 1)
    e = w[:, 6] - (w[:, 5] + w[:, 7]) / 2
    return m[ok], e[ok]


def curve(m, e, least=60):
    """ln usual gap and ln spread of the error in each bin. The spread is the median of |e|, scaled to one timed gap."""
    b = np.digitize(m, EDGES)
    x, y, v = [], [], []
    for k in np.unique(b):
        q = b == k
        if 0 < k < len(EDGES) and q.sum() >= least:
            x.append(np.log(np.median(m[q])))
            s = np.median(np.abs(e[q])) * 1.4826 / np.sqrt(1.5)
            y.append(np.log(s))
            v.append(np.log(np.sqrt(max(s ** 2 - 2 * MARK ** 2, (s / 5) ** 2))))
    return np.array(x), np.array(y), np.array(v)


def beta(m, e):
    x, y, v = curve(m, e)
    if len(x) < 4 or np.ptp(x) < np.log(1.6):
        return np.nan, np.nan, np.nan
    return np.polyfit(x, y, 1)[0], np.polyfit(x, v, 1)[0], np.exp(np.interp(np.log(.6), x, y)) / .6


def load():
    place = pd.read_csv(sys.argv[2], sep=r"\s+").set_index("tag").location.to_dict()
    return [(k, str(place.get(k, "no place")), *errors(q.sss.values)) for k, q in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")]


def mean(x, k=5000):
    x = x[np.isfinite(x)]
    b = x[rng.integers(len(x), size=(k, len(x)))].mean(1)
    return x.mean(), np.quantile(b, .025), np.quantile(b, .975), len(x)


if __name__ == "__main__":
    data = [d for d in load() if len(d[2])]
    fit = [d for d in data if len(curve(d[2], d[3])[0]) >= 4 and np.ptp(curve(d[2], d[3])[0]) >= np.log(1.6)]
    print(f"tags {len(data)}, with four bins over a range of 1.6 or more {len(fit)}, clicks {sum(len(d[2]) for d in fit)}, usual gap from {min(np.quantile(d[2], .05) for d in fit):.2f} to {max(np.quantile(d[2], .95) for d in fit):.2f} s")
    if "--planted" in sys.argv:
        for b in (0, .5, 1):
            for walk in (0, .5):  # share of the error that stays in the tempo of the next gaps
                out = []
                for d in fit[::3]:
                    m = d[2][:20000]
                    s = .035 * .6 * (m / .6) ** b
                    z = rng.normal(size=len(m) + 2) + walk * np.cumsum(rng.normal(size=len(m) + 2) * .3)
                    e = s * (z[1:-1] - (z[:-2] + z[2:]) / 2) + rng.normal(0, MARK * np.sqrt(2) * 1.22, len(m))
                    out.append(beta(m, e)[:2])
                out = np.array(out)
                print(f"planted beta {b}, tempo that wanders {walk}: raw {mean(out[:, 0])[0]:.2f}, marks taken out {mean(out[:, 1])[0]:.2f}")
    if "--real" in sys.argv:
        r = np.array([beta(d[2], d[3]) for d in fit])
        for word, c in (("as marked, the vote", 0), ("marking error of 3 ms taken out", 1)):
            m, lo, hi, n = mean(r[:, c])
            print(f"beta, {word}: {m:.2f} (95% {lo:.2f} to {hi:.2f}) over {n} tags, quartiles {np.nanquantile(r[:, c], .25):.2f} to {np.nanquantile(r[:, c], .75):.2f}")
        print(f"error of one gap at 0.6 s: {100 * np.nanmedian(r[:, 2]):.1f}% of it in the median tag")
        sea = np.array([d[1] for d in fit])
        for p in sorted(set(sea)):
            if (sea == p).sum() >= 3:
                m, lo, hi, n = mean(r[sea == p, 0])
                print(f"   {p}: {m:.2f} ({lo:.2f} to {hi:.2f}), {n} tags")
        grid = {}
        for d in fit:
            x, y, _ = curve(d[2], d[3])
            for a, b in zip(x, y):
                grid.setdefault(int(np.digitize(np.exp(a), EDGES)), []).append(100 * np.exp(b - a))
        print("   error in % of the gap, median over tags: " + ", ".join(f"{np.sqrt(EDGES[k - 1] * EDGES[k]):.2f} s {np.median(v):.1f} ({len(v)})" for k, v in sorted(grid.items()) if len(v) >= 10))
        x = np.array([[np.log(np.median(d[2])), np.log(np.median(np.abs(d[3])))] for d in fit])
        print(f"   between tags: slope {np.polyfit(x[:, 0], x[:, 1], 1)[0]:.2f}")
