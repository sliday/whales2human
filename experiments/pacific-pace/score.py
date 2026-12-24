"""Do sperm whales heard together off California click at a similar pace, and is it their size? plan.md

    python3 score.py table.csv [table.csv ...]

z is the logarithm of a whale's pace minus the mean of all whales with company in that survey, every day of an encounter counted once, cut at 0.5.
Score: mean of z1 * z2 over the mean of their squares, 1 if whales heard together always share a pace, 0 if they are as different as whales of other encounters.
A day of an encounter counts by its number of pairs, but never more than one with five. Intervals draw whole encounters."""
import csv
import itertools
import sys

import numpy as np

OVERLAP, APART = 20.0, 0.3        # s and ms between the hydrophones
CUT, FULL = 0.5, 5
NUMBERS = "hour start end delay pace loud noise spacing clear marks".split()


def read(paths):
    r = [x for p in paths for x in csv.DictReader(open(p))]
    d = {k: np.array([float(x.get(k) or "nan") for x in r]) for k in NUMBERS}
    d["file"] = np.array([x["file"] for x in r])
    d["survey"] = np.array([x["drift"][:4] for x in r])
    d["encounter"] = np.array([x["encounter"] for x in r])
    d["day"] = np.array([f"{x['encounter']}-{int(float(x['hour']) // 24)}" for x in r])
    return d


def pairs(d, close=APART):
    out = []
    for f in np.unique(d["file"]):
        for i, j in itertools.combinations(np.flatnonzero(d["file"] == f), 2):
            if min(d["end"][i], d["end"][j]) - max(d["start"][i], d["start"][j]) >= OVERLAP and abs(d["delay"][i] - d["delay"][j]) >= close:
                out.append((i, j))
    return np.array(out, int).reshape(-1, 2)


def centred(d, k, y, cut=CUT):
    """k: rows of the whales with company"""
    z = np.full(len(y), np.nan)
    for s in np.unique(d["survey"][k]):
        m = k[d["survey"][k] == s]
        u, i = np.unique(d["day"][m], return_inverse=True)
        z[m] = y[m] - (np.bincount(i, y[m]) / np.bincount(i)).mean()
    return np.clip(z, -cut, cut)


def draws(group, reps, seed=0):
    """How often each row's encounter is drawn"""
    u, i = np.unique(group, return_inverse=True)
    rng = np.random.default_rng(seed)
    for _ in range(reps):
        yield np.bincount(rng.integers(len(u), size=len(u)), minlength=len(u))[i]


def score(day, encounter, a, b, reps=4000):
    u, first, i = np.unique(day, return_index=True, return_inverse=True)
    n = np.bincount(i)
    w = np.minimum(n, FULL) / n
    N, M = w * np.bincount(i, a * b), w * np.bincount(i, (a * a + b * b) / 2)
    if not reps:
        return N.sum() / M.sum()
    c = [(k @ N) / (k @ M) for k in draws(encounter[first], reps) if k @ M > 0]
    return N.sum() / M.sum(), np.percentile(c, [2.5, 97.5]), N, M


def strangers(d, z, p, reps=2000, seed=0):
    """One whale of every pair is replaced by a whale with company from another encounter of the same survey"""
    rng = np.random.default_rng(seed)
    pool = [np.flatnonzero((d["survey"] == d["survey"][i]) & (d["encounter"] != d["encounter"][i]) & np.isfinite(z)) for i, _ in p]
    keep = np.array([len(m) > 0 for m in pool])
    q, pool = p[keep], [m for m in pool if len(m)]
    out = np.zeros(reps)
    for r in range(reps):
        out[r] = score(d["day"][q[:, 0]], None, z[q[np.arange(len(q)), rng.integers(2, size=len(q))]], z[[m[rng.integers(len(m))] for m in pool]], 0)
    return out


def line(name, d, z, p):
    e = np.unique(d["encounter"][p[:, 0]]) if len(p) else []
    if len(e) < 3:
        return print(f"  {name:42s} {len(p)} pairs, {len(e)} encounters")
    s, c, N, _ = score(d["day"][p[:, 0]], d["encounter"][p[:, 0]], z[p[:, 0]], z[p[:, 1]])
    print(f"  {name:42s} {s:+.2f}  95% [{c[0]:+.2f}, {c[1]:+.2f}]  {len(p)} pairs, {len(N)} days ({(N > 0).sum()} above 0), {len(e)} encounters")
    return s


def fit(y, X, w):
    r = np.sqrt(w)[:, None]
    return np.linalg.lstsq(X * r, y * r[:, 0], rcond=None)[0]


def size(d, p, z, name, use, reps=4000):
    """Pace of a whale from its own pulse spacing and from the pace of the whales heard with it"""
    near = np.full(len(z), np.nan)
    for k in np.unique(p):
        near[k] = np.mean([z[a if b == k else b] for a, b in p if k in (a, b)])
    k = np.flatnonzero(np.isfinite(near) & np.isfinite(d["spacing"]) & (d["clear"] == 1) & use)
    e = np.unique(d["encounter"][k])
    if len(k) < 12 or len(e) < 4:
        return print(f"  {name}: {len(k)} whales, {len(e)} encounters, too few")
    x = np.log(d["spacing"][k])
    x = x - x.mean()
    i = np.unique(d["day"][k], return_inverse=True)[1]
    n = np.bincount(i)
    w = (np.minimum(n, FULL) / n)[i]
    models = {"length alone": np.c_[x, np.ones(len(k))], "neighbours alone": np.c_[near[k], np.ones(len(k))], "neighbours beyond length": np.c_[near[k], x, x ** 2, np.ones(len(k))]}
    print(f"  {name}: {len(k)} whales, {len(e)} encounters, spacing {np.percentile(d['spacing'][k], 10):.1f} to {np.percentile(d['spacing'][k], 90):.1f} ms")
    for m, X in models.items():
        b = fit(z[k], X, w)[0]
        c = np.percentile([fit(z[k], X, w * g + 1e-9)[0] for g in draws(d["encounter"][k], reps)], [2.5, 97.5])
        print(f"    {m:28s} slope {b:+.2f}  95% [{c[0]:+.2f}, {c[1]:+.2f}]")


def main(paths):
    d = read(paths)
    p = pairs(d)
    k, y = np.unique(p), np.log(d["pace"])
    z = centred(d, k, y)
    print(f"{', '.join(paths)}: {len(y)} whales, {len(k)} with company")
    s = line("whales heard together", d, z, p)
    v = strangers(d, z, p)
    print(f"  {'whales of other encounters':42s} {v.mean():+.2f}  95% below {np.percentile(v, 95):+.2f}, p {(1 + (v >= s).sum()) / (len(v) + 1):.4f}")
    q = p[(d["pace"][p] < 1.2).all(1)]
    line("both faster than 1.2 s", d, centred(d, np.unique(q), y), q)
    for name in ("PASC", "CCES"):
        line(name, d, z, p[d["survey"][p[:, 0]] == name])
    r = y.copy()
    for a in np.unique(d["survey"][k]):
        m = k[d["survey"][k] == a]
        X = np.c_[np.ones(len(m)), d["noise"][m] - d["noise"][m].mean(), d["loud"][m] - d["loud"][m].mean()]
        r[m] = y[m] - X @ np.linalg.lstsq(X, y[m], rcond=None)[0]
    line("noise and loudness taken out", d, centred(d, k, r), p)
    size(d, p, z, "whales with a clear pulse spacing", np.ones(len(y), bool))
    size(d, p, z, "of these, large ones, over 6 ms", d["spacing"] > 6)


if __name__ == "__main__":
    main(sys.argv[1:])
