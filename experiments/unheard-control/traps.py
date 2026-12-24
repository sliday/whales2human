"""Worlds without listening that the model does not describe. How often does the test say yes at 5%?

    python3 traps.py hunts.csv [worlds]"""
import sys

import numpy as np

import model as m

g = m.G["march"] = m.gulf(sys.argv[1], m.MARCH)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 64
S = 165
LAG = {w: k * 1.0 for k, w in enumerate(m.MARCH)}  # hours


def ou(rng, dt, sd, h):
    return np.linalg.cholesky(sd ** 2 * np.exp(-dt / h) + 1e-6 * np.eye(len(dt))) @ rng.normal(size=len(dt))


def world(kind, rng):
    n, dt = len(g.y), g.dt
    own = np.linalg.cholesky((S * .5) ** 2 * np.exp(-dt / 6) * g.same + 1e-6 * np.eye(n)) @ rng.normal(size=n)
    noise = rng.normal(size=n) * S * .5
    if kind == "two shared drifts, 1 h and 24 h":
        return ou(rng, dt, S * .45, 24) + ou(rng, dt, S * .45, 1) + own + noise
    if kind == "one straight trend for all":
        return rng.normal() * 8 * g.leaves / 3600 + own + noise
    if kind == "food reaches the whales an hour apart":
        t = g.leaves / 3600 + np.array([LAG[w] for w in g.who])
        return ou(rng, np.abs(t[:, None] - t), S * .6, 4) + own + noise
    if kind == "whales follow the drift by different amounts":
        k = np.array([dict(zip(m.MARCH, (0, .5, 1, 1.5)))[w] for w in g.who])
        return k * ou(rng, dt, S * .6, 6) + own + noise
    if kind == "two layers, shared switching":
        return np.where(ou(rng, dt, 1, 6) + rng.normal(size=n) > 0, S, -S) + noise
    if kind == "dives begun within 5 min share a depth":
        y = own + noise
        for i in range(n):
            k = np.flatnonzero((np.abs(g.leaves - g.leaves[i]) <= 300) & (np.arange(n) < i))
            if len(k):
                y[i] = .5 * y[k[-1]] + .5 * y[i]
        return y


KINDS = ("two shared drifts, 1 h and 24 h", "one straight trend for all", "food reaches the whales an hour apart",
         "whales follow the drift by different amounts", "two layers, shared switching", "dives begun within 5 min share a depth")


def one(job):
    est, root, *_ = g.test(world(KINDS[job[0]], np.random.default_rng((2, *job))))
    return est, root


if __name__ == "__main__":
    with m.mp.get_context("fork").Pool(4) as pool:
        r = np.array(pool.map(one, [(i, k) for i in range(len(KINDS)) for k in range(N)], chunksize=2)).reshape(len(KINDS), N, 2)
    for k, x in zip(KINDS, r):
        print(f"{k:46s} mean estimate {x[:, 0].mean():+.2f}, says yes {(x[:, 1] > 1.645).mean():.0%}")
