"""The next test of the page: the first call of an exchange on recordings of 2022 and 2023 (S62R). See plan-2.md.

Usage: python3 -I later.py S62R_DIR --count | --planted | --real      (NumPy, pandas, xlrd)
"""
import glob
import itertools
import re
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
QUIET = 60


def load():
    """exchanges: (encounter, clicks of the calls in order)"""
    out, cut = [], 0
    files = sorted(glob.glob(sys.argv[1] + "/*.xls"), key=lambda f: (0 if "CETI23" in f else 1, f))
    number = [int(re.search(r"CETI\d+-(\d+)", f)[1]) + (0 if "CETI23" in f else 10000) for f in files]
    # files are numbered in the order they were made: numbers within 5 of each other count as one encounter
    group = np.cumsum(np.r_[0, np.diff(number) > 5])
    for f, g in zip(files, group):
        d = pd.read_excel(f, sheet_name=0, header=None).apply(pd.to_numeric, errors="coerce").values
        calls = []
        for r in d:
            t = np.sort(r[np.isfinite(r)])
            if len(t) >= 3:
                t = t[np.r_[True, np.diff(t) > .025]]  # an echo marked beside its click
                calls.append((t[0], len(t)))
        calls.sort()
        s = np.array([c[0] for c in calls])
        k = [0, *(np.flatnonzero(np.diff(s) > QUIET) + 1), len(s)]
        for a, b in zip(k, k[1:]):
            if b - a >= 6:
                cut += s[a] - (s[a - 1] if a else 0) <= QUIET
                out.append((g, np.array([c[1] for c in calls[a:b]], float)))
    return out, cut


def test(E, first=1, n=4000, sign=True):
    g, d, z = {}, [], []
    for e, v in E:
        o = np.argsort(rng.random((n, len(v))), 1)[:, :first]
        f = lambda a: a / first - (v.sum() - a) / (len(v) - first)
        g.setdefault(e, []).append(len(d))
        d.append(f(v[:first].sum()))
        z.append(f(v[o].sum(1)))
    d, z, i = np.array(d), np.array(z), list(g.values())
    m = np.array([d[k].mean() for k in i])
    u = np.array([z[k].mean(0) for k in i]).mean(0)
    f = np.array(list(itertools.product((1, -1), repeat=len(m)))) @ m if sign else np.zeros(1)
    return m, (1 + (u >= m.mean() - 1e-12).sum()) / (n + 1), np.mean(f >= m.sum() - 1e-12), d


if __name__ == "__main__":
    E, cut = load()
    print(f"{len(E)} exchanges, {len({e for e, _ in E})} encounters, {sum(len(v) for _, v in E)} calls, {np.mean(np.concatenate([v for _, v in E])):.2f} clicks a call; {cut} exchanges have less than {QUIET} s of record before them, so their opening may be cut off")
    if "--planted" in sys.argv:
        for add in (0, .5, 1, 1.5):
            hit = 0
            for _ in range(300):
                F = []
                for e, v in E:
                    v = rng.permutation(v)
                    v[0] += int(add) + (rng.random() < add % 1)
                    F.append((e, v))
                hit += test(F, n=400, sign=False)[1] < .025
            print(f"first call {add} clicks longer: found in {hit / 3:.0f}%")
    if "--real" in sys.argv:
        for word, k in (("THE VOTE, first call", 1), ("first three calls", 3)):
            m, p, q, d = test(E, k)
            b = [m[rng.integers(len(m), size=len(m))].mean() for _ in range(4000)]
            print(f"{word}: {m.mean():+.2f} clicks against the others (95% over encounters {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}), above zero on {(m > 0).sum()} of {len(m)} encounters; one-sided p {p:.4f} with calls dealt anew, {q:.4f} by sign flips over encounters; over exchanges {d.mean():+.2f}")
        m, p, _, _ = test([(e, v[::-1]) for e, v in E])
        print(f"last call: {m.mean():+.2f}, one-sided p {p:.4f}")
