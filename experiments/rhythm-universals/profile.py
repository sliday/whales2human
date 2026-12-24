"""Is it separate rhythms, or one common outline with a long last gap? Chosen after the score.

Usage: python3 -I experiments/rhythm-universals/profile.py S02.csv S28V.xlsx S782M.csv
Turns keep more and more of the outline in place: trend, last gap, first gap, bow. What is left to turn is the rest.
"""
import importlib.util
import itertools
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
SEAS = ("Caribbean", "Mediterranean", "Pacific")


def kept(k, names):
    """Axes of the outline in the frame of score.py, then the rest."""
    x = np.arange(k) - (k - 1) / 2
    v = {"trend": x, "last": np.eye(k)[-1], "first": np.eye(k)[0], "bow": x ** 2}
    a = np.array([(v[n] - v[n].mean()) @ s.frame(k) for n in names]).T
    q = np.linalg.qr(np.c_[a, np.eye(k - 1)])[0][:, :k - 1]
    return q, len(names)


def job(a):
    label, sets, names, k, seed = a
    rng, out = np.random.default_rng(seed), []
    clicks = [n for n in s.CLICKS if n - 2 - len(names) >= 1]
    axes = {n: kept(n - 1, names) if names else (np.eye(n - 2), 0) for n in clicks}

    def turn(n):
        q, m = axes[n]
        u, t = np.linalg.qr(rng.normal(size=(n - 2 - m, n - 2 - m)))
        r = np.eye(n - 2)
        r[m:, m:] = u * np.sign(np.diag(t))
        return q @ r @ q.T

    pairs = [(n, x, y) for n in clicks for x, y in itertools.combinations(SEAS, 2)]
    real = np.mean([s.meet(sets[n, x], sets[n, y]) for n, x, y in pairs])
    for _ in range(k):
        r = {key: turn(key[0]) for key in sets if key[0] in clicks}
        out.append(np.mean([s.meet(sets[n, x] @ r[n, x], sets[n, y] @ r[n, y]) for n, x, y in pairs]))
    return label, real, np.array(out)


def main():
    d, rng = s.read(sys.argv[1:4]), np.random.default_rng(1)
    sets = {k: v[:450] for k, v in s.shapes(d, rng, True).items()}
    heap = {k: rng.multivariate_normal(v.mean(0), np.cov(v.T), len(v)) for k, v in sets.items()}
    ways = [(), ("trend",), ("trend", "last"), ("last", "first"), ("trend", "last", "first"), ("trend", "last", "first", "bow")]
    jobs = [(f"{what} | in place: {', '.join(w) or 'nothing'}", x, w, 500, i) for i, w in enumerate(ways) for what, x in (("calls", sets), ("one smooth heap for each sea", heap))]
    with ProcessPoolExecutor(8) as pool:
        for label, real, z in pool.map(job, jobs):
            print(f"{label:75} {(real - z.mean()) / z.std():+5.1f} sd, p {(1 + np.sum(z >= real)) / (1 + len(z)):.4f}, excess {real - z.mean():+.3f}", flush=True)
    print("mean outline of a call, gaps against their mean in %, groups and days equal; share of calls whose last gap is the longest (chance)")
    for n in s.CLICKS:
        for sea in SEAS:
            g = s.shapes(d, np.random.default_rng(3), True)[n, sea] @ s.frame(n - 1).T
            print(f"   {n} clicks {sea:13}", " ".join(f"{100 * (np.exp(v) - 1):+4.0f}" for v in g.mean(0)), f"| {100 * (g.argmax(1) == n - 2).mean():.0f}% ({100 / (n - 1):.0f}%)")
    print("last gap the longest, by group (5 to 8 clicks, days equal, groups with 20 calls of a length):")
    for (sea, group), q in d.groupby(["sea", "group"]):
        v = []
        for n, p in q.groupby("n"):
            g = p[[f"ICI{i}" for i in range(1, n)]].astype(float).values
            ok = (g > 0).all(1)
            if ok.sum() >= 20:
                hit = (g[ok].argmax(1) == n - 2)
                days = p.day.values[ok]
                v.append(np.mean([hit[days == t].mean() for t in np.unique(days)]) * (n - 1))
        if v:
            print(f"   {sea} {group}: {np.mean(v):.1f} times chance", end=";")
    print()


if __name__ == "__main__":
    main()
