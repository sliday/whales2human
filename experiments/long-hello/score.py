"""Is the first call of a recording longer than the others? See plan.md.

Usage: python3 -I score.py S782M_codas.csv S02_pacific.csv S04_DIR --count | --planted | --real      (NumPy, pandas, xlrd for S04)
"""
import glob
import re
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)


def units(name):
    """(date, numbers of clicks in order) of each unit with 6 calls or more"""
    if name == "Mediterranean":
        d = pd.read_csv(sys.argv[1], dtype=str)
        d["n"], d["k"] = d.nclicks.astype(float), pd.to_numeric(d.codanum)
        g = d.sort_values("k", kind="stable").groupby(["grpvar", "date", "file"])
        out = [(k[1], q.n.values) for k, q in g]
    elif name == "Pacific":
        d = pd.read_csv(sys.argv[2], dtype=str)
        d["n"], d["k"] = d.nclicks.astype(float), pd.to_numeric(d.coda_number, errors="coerce")
        g = d.dropna(subset=["k"]).sort_values("k", kind="stable").groupby(["grpvar", "date"])
        out = [(k[1], q.n.values) for k, q in g]
    else:
        out = []
        for f in sorted(glob.glob(sys.argv[3] + "/*.xls")):
            d = pd.read_excel(f, sheet_name=0)
            d.columns = [str(c).strip() for c in d.columns]
            first = next(c for c in d.columns if re.search("click 1$|ToA|TfS|start", c, re.I))
            d = d.dropna(subset=["Coda size", first]).sort_values(first, kind="stable")
            out.append((re.search(r"sw(\d+)", f)[1], d["Coda size"].astype(float).values))
    return [(t, v) for t, v in out if len(v) >= 6]


def score(U, first=1, cap=None, n=2000, add=0):
    """mean over dates, the same for calls dealt anew, one-sided p, interval over dates"""
    day, x, z = {}, [], []
    for t, v in U:
        v = np.minimum(v, cap) if cap else v
        s, m = v.sum(), len(v)
        o = np.argsort(rng.random((n, m)), 1)[:, :first]
        f = lambda a: a / first - (s - a) / (m - first)
        i = day.setdefault(t, len(day))
        x.append((i, f(v[:first].sum()) + add))
        z.append(f(v[o].sum(1)))
    i = np.array([a for a, _ in x])
    c = np.bincount(i)
    x = np.bincount(i, [a for _, a in x]) / c
    z = np.stack([np.bincount(i, k) / c for k in np.array(z).T])
    b = x[rng.integers(len(x), size=(4000, len(x)))].mean(1)
    return x.mean(), z.mean(), (1 + (z.mean(1) >= x.mean() - 1e-12).sum()) / (n + 1), np.quantile(b, .025), np.quantile(b, .975), (x > 0).sum(), len(x)


if __name__ == "__main__":
    for name in ("Mediterranean", "Pacific", "Dominica 2018"):
        U = units(name)
        print(f"{name}: {len(U)} units with 6 calls or more, {len({t for t, _ in U})} dates, {sum(len(v) for _, v in U)} calls, clicks a call {np.mean(np.concatenate([v for _, v in U])):.2f}")
        if "--planted" in sys.argv:
            for add in (0, .25, .5, 1):
                hit = 0
                for _ in range(200):
                    W = []
                    for t, v in U:
                        v = rng.permutation(v)
                        v[0] += rng.random() < add  # one click more in a share of the units
                        W.append((t, v))
                    hit += score(W, n=300)[2] < .025
                print(f"   the first call {add} clicks longer in the mean: found in {hit / 2:.0f}%", flush=True)
        if "--real" in sys.argv:
            for word, kw in (("THE VOTE, " if name == "Mediterranean" else "") + "first call", {}), ("first call, clicks above 10 counted as 10", {"cap": 10}), ("first two calls", {"first": 2}), ("first three calls", {"first": 3}):
                m, c, p, lo, hi, up, k = score(U, n=5000, **kw)
                print(f"   {word}: {m:+.2f} clicks against the others (95% over dates {lo:+.2f} to {hi:+.2f}), dealt anew {c:+.2f}, above zero on {up} of {k} dates, one-sided p {p:.4f}")
            m, _, p, lo, hi, up, k = score([(t, v[::-1]) for t, v in U], n=5000)
            print(f"   last call: {m:+.2f} ({lo:+.2f} to {hi:+.2f}), one-sided p {p:.4f}")
