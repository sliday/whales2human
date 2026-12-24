"""Tries to break the forecast (C), written after the score.    python3 breaks.py DATA SITE [SITE ...]"""
import csv
import gzip
import sys
from collections import defaultdict

import numpy as np

from pace import AHEAD, BACK, Gulf, text


def angles(G, data, sites):
    s, n = [None] * len(G.t), 0
    for c in sites:
        a = defaultdict(list)
        for q in csv.DictReader(gzip.open(f"{data}/minutes-{c}.csv.gz", "rt")):
            a[n + int(q["whale"])].append((float(q["time"]), float(q["sine"])))
        for k, v in a.items():
            s[k] = np.array(v)
        n += sum(1 for _ in open(f"{data}/whales-{c}.csv")) - 1
    return s


def closest(s, i, j):
    """smallest distance of two whales in sine while both are heard, and a minute beyond"""
    a, b = s[i], s[j]
    g = np.arange(max(a[0, 0], b[0, 0]) - 60, min(a[-1, 0], b[-1, 0]) + 61, 30)
    return abs(np.interp(g, a[:, 0], a[:, 1]) - np.interp(g, b[:, 0], b[:, 1])).min()


def rows(G, others, wait=AHEAD, since=0.0):
    """as Gulf.ahead, with a free choice of the others' value at the moment T"""
    o = []
    for i in range(len(G.t)):
        if not G.good[i]:
            continue
        z = lambda v: (v - G.mean[i]) / G.sd
        for T in np.arange(G.first[i] + max(BACK, since), G.last[i] - wait + 1, 120.0):
            own, past, later = G.level(i, T - BACK, T, 5), G.level(i, -1e12, T, 5), G.level(i, T + wait - 120, T + wait + 120, 4)
            if np.isfinite([own, past, later]).all():
                v = others(i, T)
                if np.isfinite(v).all():
                    o.append((i, z(own), z(past), (T - G.first[i]) / 1800, *[z(x) for x in np.atleast_1d(v)], z(later)))
    return np.array(o)


def two(G, o, reps=2000):
    """like Gulf.beyond with two values of the others: both coefficients, days drawn anew"""
    i, y = o[:, 0].astype(int), o[:, -1]
    w, k = 1 / np.bincount(i)[i], np.unique(G.day[i], return_inverse=True)[1]
    X, n = np.column_stack([np.ones(len(o)), o[:, 1:-1]]), k.max() + 1
    A = np.array([(X[k == q] * w[k == q, None]).T @ X[k == q] for q in range(n)])
    B = np.array([(X[k == q] * w[k == q, None]).T @ y[k == q] for q in range(n)])
    f = lambda q: np.linalg.lstsq(A[q].sum(0), B[q].sum(0), rcond=None)[0][4:]
    rng = np.random.default_rng(0)
    c = np.array([f(rng.integers(n, size=n)) for _ in range(reps)])
    a, lo, hi = f(np.arange(n)), *np.percentile(c, [2.5, 97.5], 0)
    return ", ".join(f"{x:+.2f} ({p:+.2f} to {q:+.2f})" for x, p, q in zip(a, lo, hi)) + f", {len(o)} moments, {len(set(i))} whales, {n} days"


def main(data, sites):
    G = Gulf(data, sites)
    s = angles(G, data, sites)
    say = lambda name, o: print(f"  {name}: " + (lambda r: f"{text(r).replace('pairs', 'moments')}, {r[6]:.1%}")(G.beyond(o)))
    keep = G.I, G.J
    c = np.array([closest(s, i, j) for i, j in zip(G.I, G.J)])
    print("1. Could the program have taken one whale for the other where their angles cross?")
    say("as planned", G.ahead())
    for x in (0.03, 0.05, 0.08):
        G.I, G.J = keep[0][c >= x], keep[1][c >= x]
        say(f"never nearer than {x} in sine", G.ahead())
        i, j, a, b = G.steps()
        print(f"      changes of five minutes: {text(G.alike(a, b, i, j)).replace('pairs', 'steps')}")
        big = abs(b) > np.percentile(abs(np.r_[a, b]), 75)
        print(f"      the largest changes: {text(G.alike(a[big], b[big], i[big], j[big])).replace('pairs', 'steps')}")
    G.I, G.J = keep
    mates = defaultdict(list)
    for i, j in zip(*keep):
        mates[i].append(j), mates[j].append(i)
    print("2. A longer past of its own")
    now = lambda i, T: np.nanmean([G.level(j, T - BACK, T, 5) for j in mates[i]] or [np.nan])
    for m in (8, 12, 16):
        say(f"heard for {m} minutes or longer before", rows(G, now, since=m * 60))
    print("3. The hour or the company? Whales of the same recording that had fallen silent 10 minutes or longer before")
    file = np.zeros(len(G.t), int)
    n = 0
    for q, site in enumerate(sites):
        f = [r["file"] for r in csv.DictReader(open(f"{data}/whales-{site}.csv"))]
        file[n:n + len(f)] = np.unique(f, return_inverse=True)[1] + 10000 * q
        n += len(f)
    same = {f: np.nonzero((file == f) & G.good)[0] for f in set(file)}
    level = np.array([p.mean() if len(p) else np.nan for p in G.p])

    def gone(i, T):
        k = [j for j in same[file[i]] if j != i and G.last[j] < T - 600 and G.last[j] < G.first[i] + 1e9 and T - G.last[j] < 5400]
        return level[k].mean() if k else np.nan
    say("whales that are gone", rows(G, gone))
    before = lambda i, T: np.mean([level[j] for j in same[file[i]] if G.last[j] < G.first[i] - 60 and T - G.last[j] < 5400] or [np.nan])
    say("whales that were gone before this one was heard", rows(G, before))
    print("   both in one forecast: those here now, those gone ", two(G, rows(G, lambda i, T: (now(i, T), gone(i, T)))))
    print("4. Is it their latest pace that counts? Their pace in the last 4 minutes, and their pace before")
    old = lambda i, T: np.nanmean([G.level(j, -1e12, T - BACK - 120, 5) for j in mates[i]] or [np.nan])
    print("   both in one forecast: latest, before ", two(G, rows(G, lambda i, T: (now(i, T), old(i, T)))))
    say("only their pace before", rows(G, old))


if __name__ == "__main__":
    import warnings
    warnings.simplefilter("ignore")
    main(sys.argv[1], sys.argv[2:])
