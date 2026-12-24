"""Do companions change their movement in the same hour? shared_turn.py gps.csv [--plan|--extra]

On whole hours, each track gives the velocity of an hour. What the whale's own last one and three hours foretell is taken away.
Score: how well the rests of two whales in the same hour agree, as a correlation of vectors. Chance: one of them turned by a random angle per six hours."""
import itertools
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tracks import ENC, load, sec

RINGS = [(0, 1), (1, 2), (2, 5), (5, 10), (10, 20), (20, 80), (80, 300)]


def grid(T, gap=1.5, step=1):
    """whale -> {hour: position}, straight between fixes at most `gap` hours apart"""
    out = {}
    for k, v in T.items():
        h, P = v[:, 0] / 3600 / step, {}
        for q in range(int(np.ceil(h[0])), int(h[-1]) + 1):
            j = max(1, np.searchsorted(h, q))
            if (h[j] - h[j - 1]) * step <= gap:
                P[q] = v[j - 1, 1:] + (q - h[j - 1]) / (h[j] - h[j - 1]) * (v[j, 1:] - v[j - 1, 1:])
        out[k] = P
    return out


def news(P):
    """whale -> {hour: what the own past did not foretell about the next hour}"""
    row = []
    for k, p in P.items():
        for q in p:
            if q + 1 in p and q - 1 in p and q - 3 in p:
                row.append((k, q, p[q + 1] - p[q], p[q] - p[q - 1], (p[q] - p[q - 3]) / 3))
    Y, A, B = (np.array([r[i] for r in row]) for i in (2, 3, 4))
    w = np.linalg.lstsq(np.c_[A.ravel(), B.ravel()], Y.ravel(), rcond=None)[0]
    out = {k: {} for k in P}
    for (k, q, *_), r in zip(row, Y - w[0] * A - w[1] * B):
        out[k][q] = r
    return out, w


def pairs(P, N, lag=0):
    """arrays: distance, news of a, news of b (lag hours later), six-hour block, encounter; and the names"""
    edge = [(sec(x) / 3600, sec(y) / 3600) for _, x, y in ENC]
    D, a_, b_, g, e, who = [], [], [], [], [], []
    for a, b in itertools.combinations(P, 2):
        for q in N[a]:
            if q + lag in N[b] and q in P[b]:
                m = next((i for i, (x, y) in enumerate(edge) if x <= q < y), None)
                if m is not None:
                    D.append(np.hypot(*(P[a][q] - P[b][q]))); a_.append(N[a][q]); b_.append(N[b][q + lag]); g.append(q // 6); e.append(m); who.append(a + "-" + b)
    return np.array(D), np.array(a_), np.array(b_), np.array(g), np.array(e), np.array(who)


def agree(A, B):
    return (A * B).sum() / np.sqrt((A * A).sum() * (B * B).sum())


def test(A, B, g, rng, n=1999):
    """one angle per block, the same for every pair in it"""
    dot, cross = (A * B).sum(1), A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0]
    _, k = np.unique(g, return_inverse=True)
    d, c, z = np.bincount(k, dot), np.bincount(k, cross), np.sqrt((A * A).sum() * (B * B).sum())
    t = rng.uniform(0, 2 * np.pi, (n, len(d)))
    null = (np.cos(t) @ d + np.sin(t) @ c) / z
    r = dot.sum() / z
    return r, (1 + (null >= r).sum()) / (n + 1), np.percentile(null, 95)


def boot(A, B, g, rng, n=1999):
    u, k = np.unique(g, return_inverse=True)
    s = [np.bincount(k, (x * y).sum(1)) for x, y in ((A, B), (A, A), (B, B))]
    w = rng.multinomial(len(u), np.ones(len(u)) / len(u), n)
    return np.percentile((w @ s[0]) / np.sqrt((w @ s[1]) * (w @ s[2])), [2.5, 97.5])


def planted(a):
    """answer hidden: every whale's news turned at random per block, then a shared part of known share is mixed in"""
    path, share, seed = a
    rng = np.random.default_rng(seed)
    P = grid(load(path))
    N, _ = news(P)
    sd = np.sqrt(np.mean([r @ r / 2 for v in N.values() for r in v.values()]))
    hit = []
    for _ in range(60):
        M, common = {}, {}
        for k, v in N.items():
            t = {q // 6: rng.uniform(0, 2 * np.pi) for q in v}
            M[k] = {}
            for q, r in v.items():
                c, s = np.cos(t[q // 6]), np.sin(t[q // 6])
                z = common.setdefault(q, rng.normal(0, sd, 2))
                M[k][q] = np.sqrt(1 - share) * np.array([c * r[0] - s * r[1], s * r[0] + c * r[1]]) + np.sqrt(share) * z
        D, A, B, g, _, _ = pairs(P, M)
        k = D < 5
        hit.append(test(A[k], B[k], g[k], rng, 399)[1] <= .05)
    return share, np.mean(hit)


def line(name, k, D, A, B, g, e, rng):
    if k.sum() < 15 or len(np.unique(g[k])) < 5:
        print(f"  {name:36s} too few ({k.sum()})")
        return
    r, p, hi = test(A[k], B[k], g[k], rng)
    lo, up = boot(A[k], B[k], g[k], rng)
    print(f"  {name:36s} {r:+.2f} ({lo:+.2f} to {up:+.2f}), chance to {hi:+.2f}, p {p:.4f}; {k.sum()} pair-hours, {len(np.unique(g[k]))} blocks, {len(np.unique(e[k]))} encounters")


def main():
    path = sys.argv[1]
    T = load(path)
    P = grid(T)
    N, w = news(P)
    D, A, B, g, e, who = pairs(P, N)
    k = D < 5
    print(f"{k.sum()} pair-hours within 5 km, {len(np.unique(who[k]))} pairs, {len(np.unique(g[k]))} blocks, by encounter", {ENC[i][0]: int((e[k] == i).sum()) for i in range(6)})
    print("own past foretells the next hour with weights", w.round(2), "; pair-hours by ring", {f"{a}-{b}": int(((D >= a) & (D < b)).sum()) for a, b in RINGS})
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            r = list(ex.map(planted, [(path, s, 10 * i + j) for i, s in enumerate((0, .1, .2, .3)) for j in range(5)]))
        for s in (0, .1, .2, .3):
            print(f"  shared part {s:.0%} of the news: found in {np.mean([h for x, h in r if x == s]):.0%} of 300 seas")
        return
    rng = np.random.default_rng(20261224)
    r, p, _ = test(A[k], B[k], g[k], rng, 9999)
    print(f"  within 5 km: agreement {r:+.3f}, p {p:.4f} -> {'they change together' if p <= .05 else 'not shown'}")
    print("by distance")
    for a, b in RINGS:
        line(f"{a} to {b} km", (D >= a) & (D < b), D, A, B, g, e, rng)
    if "--extra" not in sys.argv:
        return
    print("checks, within 5 km")
    for i in range(6):
        line(f"without {ENC[i][0]}", k & (e != i), D, A, B, g, e, rng)
    for i in range(6):
        line(f"only {ENC[i][0]}", k & (e == i), D, A, B, g, e, rng)
    big = max(np.unique(who[k]), key=lambda x: (who[k] == x).sum())
    line(f"without pair {big}", k & (who != big), D, A, B, g, e, rng)
    print("one whale's news against the other's some hours later, within 5 km (both orders)")
    for lag in (1, 2, 3, 6):
        X = [pairs(P, N, s) for s in (lag, -lag)]
        Q = [np.concatenate([x[i] for x in X]) for i in range(5)]
        line(f"{lag} h apart", Q[0] < 5, *Q, rng)
    for name, t, kw in (("six satellites", load(path, sats=6), {}), ("four satellites", load(path, sats=4), {}), ("gaps up to 1 h", T, {"gap": 1.0}), ("gaps up to 45 min", T, {"gap": .75}), ("steps of 2 h", T, {"step": 2})):
        Pq = grid(t, **kw)
        Dq, Aq, Bq, gq, eq, _ = pairs(Pq, news(Pq)[0]) if "step" not in kw else pairs2(Pq)
        line(name, Dq < 5, Dq, Aq, Bq, gq, eq, rng)
    print("control: a whale against its companion 24 to 72 hours later")
    for lag in (24, 48, 72):
        X = pairs(P, N, lag)
        line(f"{lag} h apart", X[0] < 5, *X[:5], rng)


def pairs2(P):
    """for steps of two hours: hours are counted in steps, so blocks and encounters are taken from the doubled count"""
    N, _ = news(P)
    keep = {k: {2 * q: v for q, v in p.items()} for k, p in P.items()}
    return pairs(keep, {k: {2 * q: v for q, v in n.items()} for k, n in N.items()})


if __name__ == "__main__":
    main()
