"""Attempts to break the result, chosen after the score. Usage: after.py S02.csv S28V.xlsx S782M.csv  (about a minute)"""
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


def bend(k):
    """Turns the axes of score.py so that the second one is the bow: ends against the middle."""
    x = np.arange(k) - (k - 1) / 2
    f = s.frame(k)
    q = (x ** 2 - (x ** 2).mean()) @ f
    q[0] = 0
    m = np.linalg.qr(np.c_[np.eye(k - 1)[:, 0], q, np.eye(k - 1)[:, 1:]])[0][:, :k - 1]
    return m


def turned(n, rng, keep):
    d = n - 2
    q, t = np.linalg.qr(rng.normal(size=(d - keep, d - keep)))
    r = np.eye(d)
    r[keep:, keep:] = q * np.sign(np.diag(t))
    if keep == 2:
        b = bend(n - 1)
        r = b @ r @ b.T
    return r


def job(a):
    label, sets, keep, clicks, seas, k, seed = a
    sets = {key: v[:400] for key, v in sets.items()}
    rng, out = np.random.default_rng(seed), []
    pairs = [(n, x, y) for n in clicks for x, y in itertools.combinations(seas, 2) if (n, x) in sets and (n, y) in sets]
    real = np.mean([s.meet(sets[n, x], sets[n, y]) for n, x, y in pairs])
    for _ in range(k):
        r = {key: turned(key[0], rng, keep) for key in sets}
        out.append(np.mean([s.meet(sets[n, x] @ r[n, x], sets[n, y] @ r[n, y]) for n, x, y in pairs]))
    z = np.array(out)
    return f"{label:58} closeness {real:.2f}, turned {z.mean():.2f}, {(real - z.mean()) / z.std():+.1f} sd, p {(1 + np.sum(z >= real)) / (k + 1):.4f}"


def smooth(sets, rng):
    """Each sea replaced by one smooth heap with its own mean and spread: no separate rhythms are left."""
    return {k: rng.multivariate_normal(v.mean(0), np.cov(v.T), len(v)) for k, v in sets.items()}


def main():
    d, rng = s.read(sys.argv[1:4]), np.random.default_rng(1)
    full, clean = s.shapes(d, rng), s.shapes(d, rng, True)
    far = {k: v[np.linalg.norm(v, axis=1) > .5] for k, v in clean.items()}
    jobs = [("trend kept", clean, 1, s.CLICKS, SEAS), ("trend and bow kept", clean, 2, range(6, 9), SEAS), ("trend kept, only clearly uneven calls (over 0.5)", {k: v for k, v in far.items() if len(v) >= 30}, 1, s.CLICKS, SEAS),
            ("trend kept, one smooth heap in place of each sea", smooth(clean, rng), 1, s.CLICKS, SEAS)]
    jobs += [(f"trend kept, {n} clicks", clean, 1, [n], SEAS) for n in s.CLICKS]
    jobs += [(f"trend kept, {x} and {y}", clean, 1, s.CLICKS, (x, y)) for x, y in itertools.combinations(SEAS, 2)]
    for sea in ("Pacific", "Caribbean"):
        for g in sorted(d[d.sea == sea].group.unique()):
            if not g.startswith("unit"):
                jobs.append((f"trend kept, {sea} is {g} alone", s.shapes(d[(d.sea != sea) | (d.group == g)], np.random.default_rng(2), True), 1, s.CLICKS, SEAS))
    with ProcessPoolExecutor(8) as pool:
        for line in pool.map(job, [(*j, 400, i) for i, j in enumerate(jobs)]):
            print(line, flush=True)
    print("share of uneven calls (over 0.5) of one sea within 0.3 of the ten densest uneven rhythms of another")
    for n in s.CLICKS:
        for x, y in itertools.permutations(SEAS, 2):
            a, b = far.get((n, x)), far.get((n, y))
            if a is None or b is None or min(len(a), len(b)) < 30:
                continue
            left, peaks = a.copy(), []
            dens = np.exp(-((a[:, None] - a) ** 2).sum(2) / (2 * .15 ** 2)).sum(1)
            while len(peaks) < 10 and np.isfinite(dens).any() and dens.max() > 0:
                i = dens.argmax()
                peaks.append(a[i])
                dens[np.linalg.norm(a - a[i], axis=1) < .4] = 0
            hit = lambda v: (np.linalg.norm(v[:, None] - np.array(peaks), axis=2).min(1) < .3).mean()
            null = [hit(b @ turned(n, rng, 1)) for _ in range(300)]
            print(f"   {n} clicks, rhythms of {x}, calls of {y}: {100 * hit(b):.0f}%, turned {100 * np.mean(null):.0f}% (95% up to {100 * np.quantile(null, .95):.0f}%)")


if __name__ == "__main__":
    main()
