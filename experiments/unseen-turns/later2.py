"""Looks taken after the second and third scores. Not planned.

    python3 -I experiments/unseen-turns/later2.py        six minutes on two cores"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

import again  # noqa: E402


def halves(files):
    """Every whale cut into two 'whales': windows 0, 1, 4, 5, 8, 9 ... and 2, 3, 6, 7 ... They share all their turning."""
    out = []
    for f in files:
        w, pairs = {}, []
        for q, x in f["w"].items():
            b = x[:, 0] // 2 % 2 == 0
            if min(b.sum(), (~b).sum()) >= 3:
                w[2 * q], w[2 * q + 1] = x[b], x[~b]
                pairs.append((2 * q, 2 * q + 1, 0.0))
        out.append({**f, "w": w, "pairs": pairs})
    return out


def cut(files, speeds):
    return [{**f, "w": {q: np.c_[x[:, 0], speeds[n][q], x[:, 2:]] for q, x in f["w"].items()}} for n, f in enumerate(files)]


def itself(files, speeds, reps, seed):
    h = halves(cut(files, speeds))
    keep = [n for n, f in enumerate(h) if f["pairs"]]
    h = [h[n] for n in keep]
    return again.interval(again.parts(again.prepare(h), again.real(h), 0.0), again.encounters(files)[keep], reps, seed), h


def one(a):
    size, n = a
    files = again.load()
    ready = again.prepare(files)
    y = again.world(files, ready, np.random.default_rng([2030, int(size * 10), n]), 0, size, True, again.own_scatter(files, ready))
    return itself(files, y, 200, n)[0][0]


def main():
    files = again.load()
    unit = again.encounters(files)
    p = again.parts(again.prepare(files), again.real(files))
    v, lo, hi = again.interval(p, unit)
    print("1. the real value against the planted ones: share of 400 scrambled worlds with a value as low, and with an upper end as low")
    with ProcessPoolExecutor() as pool:
        for case, (copies, size) in enumerate(((0, 1), (0.3, 1), (0.5, 1), (0.8, 1), ("together", 1), (0.5, 0.5), (0.8, 0.5))):
            r = np.array(list(pool.map(again.one, [("hide", case, copies, size, n) for n in range(400)], chunksize=10)))
            print(f"  copied {copies}, turns x{size}: average {r[:, 0].mean():+.3f}, value <= {v:+.3f}: {(r[:, 0] <= v).mean():.1%}, upper end <= {hi:+.3f}: {(r[:, 2] <= hi).mean():.1%}", flush=True)
        print("2. can the test see a real turn? Each whale cut into two halves of alternating minutes, which share all their turning")
        x, h = itself(files, again.real(files), 2000, 0)
        print(f"  real whales with themselves        {x[0]:+.3f} ({x[1]:+.3f} to {x[2]:+.3f}), {sum(len(f['pairs']) for f in h)} whales, {len(h)} recordings")
        season = np.array([f["season"] for f in h])
        q = again.parts(again.prepare(h), again.real(h), 0.0)
        for s in again.FIT:
            m = season == s
            print("    %s alone                   %+.3f (%+.3f to %+.3f)" % (s, *again.interval(q[m], again.encounters(h)[m])))
        for size in (0.0, 0.5, 1.0, 2.0):
            r = np.array(list(pool.map(one, [(size, n) for n in range(100)], chunksize=5)))
            print(f"  made-up whales, turns x{size}         {r.mean():+.3f}, 95% of 100 runs {np.percentile(r, 2.5):+.3f} to {np.percentile(r, 97.5):+.3f}", flush=True)
    print("3. weight of the encounters")
    w = {u: p[unit == u, 2].sum() for u in set(unit)}
    t = sum(w.values())
    for u in sorted(w, key=w.get)[::-1][:6]:
        print(f"  {u}: {w[u] / t:.0%} of the weight, value {again.solve(p[unit == u].sum(0)):+.2f}")
    print("4. each season against its own tracks mirrored by a coin, 1,000 times")
    season, rng, ready = np.array([f["season"] for f in files]), np.random.default_rng(2031), again.prepare(files)
    draws = [again.parts(ready, again.scrambled(files, rng)) for _ in range(1000)]
    for s in again.FIT:
        m = season == s
        x, real = np.array([again.solve(d[m].sum(0)) for d in draws]), again.solve(p[m].sum(0))
        print(f"  {s}: {p[m, 2].sum() / t:.0%} of the weight, value {real:+.3f}, 95% of scrambled {np.percentile(x, 2.5):+.3f} to {np.percentile(x, 97.5):+.3f}, {np.mean(x >= real):.1%} as high")


if __name__ == "__main__":
    main()
