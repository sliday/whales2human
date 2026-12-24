"""Do two whales that make slow clicks within minutes of each other do so at the same pace?

    python3 match.py supply 2022 2024        counts of pairs, no pace
    python3 match.py score 2022 2024         the rule of match-plan.md"""
import csv
import sys

import numpy as np

import slow as S

SCATTER, NEAR, APART = 0.08, 0.05, 15      # steadiness of a bout, 'the same pace', degrees between two callers
FAR = (3 * 1440, 30 * 1440)                # minutes: whales of other days


def read(outs):
    B = [r for o in outs for r in csv.DictReader(open(o + "-bouts.csv"))]
    f = lambda k: np.array([float(r[k]) for r in B])
    return dict(name=np.array([r["recording"] for r in B]), t=np.array([S.minute(r["recording"]) for r in B]), pace=np.log(f("gap")), scatter=f("scatter"),
                bearing=f("bearing"), begin=f("begin"), end=f("end"), clicks=f("clicks"))


def pairs(d, lo, hi, scatter=SCATTER, apart=APART):
    i, j = np.triu_indices(len(d["t"]), 1)
    dt = abs(d["t"][i] - d["t"][j])
    m = (dt >= lo) & (dt <= hi) & (d["scatter"][i] < scatter) & (d["scatter"][j] < scatter) & (abs(S.turn(d["bearing"][i] - d["bearing"][j])) > apart)
    return i[m], j[m]


def share(d, i, j, reps=4000):
    """Share of pairs within 5% of each other. Every recording weighs the same, whole weeks drawn"""
    u, k = np.unique(d["t"][i], return_inverse=True)
    x = np.bincount(k, abs(d["pace"][i] - d["pace"][j]) < NEAR) / np.bincount(k)
    w, q = np.unique(u // 10080, return_inverse=True)
    N, M = np.bincount(q, x), np.bincount(q)
    r = np.random.default_rng(0).integers(0, len(w), (reps, len(w)))
    return x.mean(), np.percentile(N[r].sum(1) / M[r].sum(1), [2.5, 97.5]), len(i), len(u), len(w)


def strangers(d, i, j, scatter, reps=2000):
    """The second whale of every pair is changed for a bout 3 to 30 days away"""
    rng = np.random.default_rng(1)
    ok = d["scatter"] < scatter
    pool = [np.flatnonzero(ok & (abs(d["t"] - d["t"][a]) >= FAR[0]) & (abs(d["t"] - d["t"][a]) <= FAR[1])) for a in i]
    k = np.unique(d["t"][i], return_inverse=True)[1]
    n = np.bincount(k)
    return np.array([(np.bincount(k, abs(d["pace"][i] - d["pace"][[rng.choice(p) for p in pool]]) < NEAR) / n).mean() for _ in range(reps)])


def line(name, d, i, j):
    s, c, n, r, w = share(d, i, j)
    print(f"  {name:52s} {s:.2f}  95% [{c[0]:.2f}, {c[1]:.2f}]  {n} pairs in {r} recordings, {w} weeks")
    return s, r


def score(outs):
    d = read(outs)
    i, j = pairs(d, 0, 0)
    s, n = line("same recording, other direction", d, i, j)
    v = strangers(d, i, j, SCATTER)
    p = (1 + (v >= s).sum()) / (1 + len(v))
    print(f"  {'the second one from another day':52s} {v.mean():.2f}  95% of draws below {np.percentile(v, 95):.2f}, p {p:.4f}")
    print("    ->", "NO VERDICT, too few" if n < 15 else "HELD" if p <= 0.025 else "not confirmed")
    print("Without a vote")
    i, j = pairs(d, 0, 0, 0.12)
    s, _ = line("all bouts, also less steady ones", d, i, j)
    v = strangers(d, i, j, 0.12, 500)
    print(f"  {'   the second one from another day':52s} {v.mean():.2f}  p {(1 + (v >= s).sum()) / (1 + len(v)):.4f}")
    line("more than 40 degrees apart", d, *pairs(d, 0, 0, apart=40))
    i, j = pairs(d, 0, 0)
    k = np.minimum(d["end"][i], d["end"][j]) > np.maximum(d["begin"][i], d["begin"][j])
    if k.sum() > 3:
        line("at the same time", d, i[k], j[k])
    line("one after the other", d, i[~k], j[~k])
    line("20 and 40 minutes apart, other direction", d, *pairs(d, 15, 45))
    line("1 to 4 hours apart, other direction", d, *pairs(d, 46, 240))
    line("4 to 24 hours apart, other direction", d, *pairs(d, 241, 1439))


if __name__ == "__main__":
    if sys.argv[1] == "supply":
        d = read(sys.argv[2:])
        for q in (SCATTER, 0.12):
            i, j = pairs(d, 0, 0, q)
            print(f"steady within {q:.0%}: {len(i)} pairs in {len(np.unique(d['t'][i]))} recordings, {len(np.unique(d['t'][i] // 10080))} weeks")
    else:
        score(sys.argv[2:])
