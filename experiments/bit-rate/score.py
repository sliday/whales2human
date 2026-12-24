"""Do clans with short calls say less in each call? See plan.md.

Usage: python3 -I experiments/bit-rate/score.py S02.csv S01.csv --count | --planted | --real
Needs NumPy and pandas.
"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
LIKE, LEAST, CAP = .15, 20, 80


def load(pacific, dominica):
    """clan -> list of days, each a list of calls (log gaps), at most CAP calls a day"""
    p = pd.read_csv(pacific, low_memory=False)
    p = p[(p.date.astype(str).str.len() == 10) & p.clan_name.notna()]
    c = pd.read_csv(dominica, low_memory=False)
    c["Date"] = c.Date.astype(str).str.replace("/", "-")  # four days are written both ways
    out = {}
    for frame, clan, day in ((p, "clan_name", "date"), (c, "Clan", "Date")):
        col = [k for k in frame.columns if k.startswith("ICI") and k[3:].isdigit()]
        for (name, _), q in frame.groupby([clan, day]):
            g = np.nan_to_num(q[col].to_numpy(float))
            calls = [np.log(r[r > 0]) for r in g if (r > 0).sum() >= 2]
            if len(calls) >= LEAST:
                pick = rng.permutation(len(calls))[:CAP]
                out.setdefault(name, []).append([calls[i] for i in pick])
    return out


def table(calls):
    by = {}
    for g in calls:
        by.setdefault(len(g), []).append(g)
    return {k: np.array(v) for k, v in by.items()}


def alike(a, b, na, nb):
    """Chance that a call of day a and a call of day b are the same: as many clicks, gaps within LIKE on average."""
    hit = sum((np.abs(a[k][:, None] - b[k][None]).mean(2) < LIKE).sum() for k in a.keys() & b.keys())
    return hit / (na * nb)


def bits(days):
    t = [(table(d), len(d)) for d in days]
    m = np.array([[alike(x, y, n, k) if i < j else 0 for j, (y, k) in enumerate(t)] for i, (x, n) in enumerate(t)])
    m = m + m.T
    return m


def info(m, pick=None):
    """Bits: minus log2 of the chance that calls of two different days are the same, days weighted equally."""
    if pick is not None:
        same = pick[:, None] == pick[None]
        return -np.log2(m[np.ix_(pick, pick)][~same].mean())
    return -np.log2(m[~np.eye(len(m), dtype=bool)].mean())


def spread(h, d):
    r = np.log(h / d)
    return r.std()


def verdict(h, d, n=20000):
    real = spread(h, d)
    null = np.array([spread(rng.permutation(h), d) for _ in range(n)])
    slope = np.polyfit(np.log(d), np.log(h), 1)[0]
    return real, (1 + (null <= real + 1e-12).sum()) / (n + 1), slope


if __name__ == "__main__":
    data = load(*sys.argv[1:3])
    names = sorted(data)
    long = np.array([np.mean([np.mean([np.exp(g).sum() for g in d]) for d in data[k]]) for k in names])
    if "--count" in sys.argv:
        for k, x in zip(names, long):
            print(f"{k:5s} days {len(data[k]):3d}, calls {sum(map(len, data[k])):5d}, mean duration {x:.2f} s")
    if "--planted" in sys.argv:
        for rule, word in ((1, "constant rate"), (.5, "half way"), (0, "no tie")):
            for noise in (.1, .2, .3):
                p = [verdict(long ** rule * np.exp(rng.normal(0, noise, len(long))), long, 400)[1] for _ in range(300)]
                print(f"{word:14s} noise {noise:.1f}: passes {np.mean(np.array(p) < .05):.2f}")
    if "--real" in sys.argv:
        m = {k: bits(data[k]) for k in names}
        h = np.array([info(m[k]) for k in names])
        for k, x, y in zip(names, long, h):
            b = [info(m[k], rng.integers(len(m[k]), size=len(m[k]))) for _ in range(500)]
            print(f"{k:5s} duration {x:.2f} s, {y:.2f} bits a call (days drawn anew {np.quantile(b, .025):.2f} to {np.quantile(b, .975):.2f}), {y / x:.1f} bits a second")
        r, p, s = verdict(h, long)
        print(f"1. spread of the rate {100 * r:.0f}%, spread of the duration {100 * np.log(long).std():.0f}%, p {p:.4f}, slope of bits on duration {s:.2f}")
        # the same lengths, with calls taken at random from all other clans
        dull = []
        for k in names:
            pool = table([g for j in names if j != k for d in data[j] for g in d])
            got = []
            for _ in range(5):
                fake = [[pool[len(g)][rng.integers(len(pool[len(g)]))] if len(g) in pool else g for g in d] for d in data[k]]
                got.append(info(bits(fake)))
            dull.append(np.mean(got))
        dull = np.array(dull)
        left = np.log(h / dull)
        c = np.corrcoef(left, np.log(long))[0, 1]
        null = np.array([np.corrcoef(rng.permutation(left), np.log(long))[0, 1] for _ in range(20000)])
        print("bits expected from the click counts alone: " + ", ".join(f"{k} {x:.2f}" for k, x in zip(names, dull)))
        print(f"2. beyond the click counts: correlation with duration {c:+.2f}, p {(1 + (null >= c - 1e-12).sum()) / 20001:.4f}")
