"""Does the depth that hunting whales share fade with the distance between them? See plan.md.

    python3 distance.py count                numbers of the test whales by distance. No depth is compared
    python3 distance.py score development    the seasons on which the question arose
    python3 distance.py power                depths drawn anew at the places of the test whales: how often would the plan hold?
    python3 distance.py score test           the planned score, once"""
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import whales as E  # noqa: E402

SEASONS = {"development": ("ble384", "ble705"), "test": ("ble508", "ble501", "sav505", "sav509", "sav510", "sav679", "wil379", "wil504", "wil511", "wil532")}
NEAR, FAR = 2.0, 3.0                                    # km between two whales
BOTH = 30.0                                             # s for which both must click. One whale heard twice cannot pass
BINS = (0, 0.7, 1.2, 2, 3, 4, 20)
REPS = 4000


class Pairs:
    def __init__(self, season):
        r = [q for q in csv.DictReader(open(HERE / "whales.csv")) if q["deployment"] in SEASONS[season]]
        self.W = W = E.Whales([(q["deployment"], q["file"], float(q["depth"]), float(q["range"]), float(q["bearing"])) for q in r])
        a, b = np.array([(float(q["first"]), float(q["last"])) for q in r]).T
        m = np.minimum(b[W.i], b[W.j]) - np.maximum(a[W.i], a[W.j]) >= BOTH
        W.i, W.j = W.i[m], W.j[m]
        W.w = np.zeros(len(W.i))
        for f in dict.fromkeys(W.file[W.i]):            # every whale weighs one
            k = W.file[W.i] == f
            W.w[k] = len(np.unique(np.r_[W.i[k], W.j[k]])) / k.sum()
        self.i, self.j, self.w = W.i, W.j, W.w
        self.apart = np.hypot(W.x[W.i] - W.x[W.j], W.y[W.i] - W.y[W.j]) / 1e3
        self.unlike, self.far_out = abs(W.r[W.i] - W.r[W.j]) / 1e3, (W.r[W.i] + W.r[W.j]) / 2e3
        self.day = np.unique(W.day[W.i], return_inverse=True)[1]
        self.X = np.column_stack([np.ones(len(W.i)), np.log2(np.maximum(self.apart, 0.3)), self.unlike, self.far_out])

    def draws(self, reps, seed=0):
        n = self.day.max() + 1
        rng = np.random.default_rng(seed)
        return np.array([np.bincount(rng.integers(n, size=n), minlength=n) for _ in range(reps)])

    def likeness(self, d, m, D=None):
        """correlation of the depths of the pairs in m, and in every draw of days"""
        m = m & np.isfinite(d[self.i]) & np.isfinite(d[self.j])
        k, n = self.day[m], self.day.max() + 1
        c = np.bincount(k, self.w[m] * d[self.i[m]] * d[self.j[m]], n)
        v = np.bincount(k, self.w[m] * (d[self.i[m]] ** 2 + d[self.j[m]] ** 2) / 2, n)
        return c.sum() / v.sum(), None if D is None else (D @ c) / (D @ v + 1e-12)

    def fade(self, d, D):
        """change of the likeness with every doubling of the distance, the ranges of the two whales allowed for"""
        y, n = d[self.i] * d[self.j], self.day.max() + 1
        A = np.array([(self.X[self.day == q] * self.w[self.day == q][:, None]).T @ self.X[self.day == q] for q in range(n)])
        b = np.array([(self.X[self.day == q] * self.w[self.day == q][:, None]).T @ y[self.day == q] for q in range(n)])
        s = np.mean(d[self.i] ** 2 + d[self.j] ** 2) / 2
        f = lambda w: np.linalg.solve(np.tensordot(w, A, 1) + 1e-9 * np.eye(4), w @ b)[1] / s
        return f(np.ones(n)), np.array([f(w) for w in D])

    def difference(self, d, D):
        """likeness of near pairs less likeness of far pairs, 95% by drawing days"""
        a, A = self.likeness(d, self.apart < NEAR, D)
        b, B = self.likeness(d, self.apart >= FAR, D)
        return a - b, *np.percentile(A - B, [2.5, 97.5])

    def planned(self, d, reps=REPS):
        D = self.draws(reps)
        return self.difference(d, D), self.difference(self.W.strangers(d), D)

    def other_days(self, d):
        """whales of one season heard three days apart or more: likeness of near places less likeness of far places"""
        W, c = self.W, np.zeros((2, 2))
        for q in dict.fromkeys(W.dep):
            k = np.flatnonzero(W.dep == q)
            i, j = np.triu_indices(len(k), 1)
            i, j = k[i], k[j]
            m = (abs(W.when[i] - W.when[j]) >= E.DAYS) & (abs((W.a[i] - W.a[j] + 180) % 360 - 180) >= E.APART)
            i, j = i[m], j[m]
            s = np.hypot(W.x[i] - W.x[j], W.y[i] - W.y[j]) / 1e3
            for e, g in enumerate((s < NEAR, s >= FAR)):
                c[e] += (d[i[g]] * d[j[g]]).sum(), (d[i[g]] ** 2 + d[j[g]] ** 2).sum() / 2
        return c[:, 0] / c[:, 1]


def held(p):
    return p[0][1] > 0 and p[1][1] > 0


def score(season):
    P = Pairs(season)
    d = P.W.plain()
    D = P.draws(REPS)
    print(f"{season}: {len(P.i)} pairs on {P.day.max() + 1} days")
    for a, b in zip(BINS, BINS[1:]):
        m = (P.apart >= a) & (P.apart < b)
        s, S = P.likeness(d, m, D)
        lo, hi = np.percentile(S, [2.5, 97.5])
        gap = np.median(abs(P.W.z[P.i[m]] - P.W.z[P.j[m]]))
        print(f"  {a:3.1f} to {b:4.1f} km apart: {s:+.2f} ({lo:+.2f} to {hi:+.2f}), {m.sum()} pairs on {len(set(P.day[m]))} days, {gap:.0f} m between their depths")
    p = P.planned(d)
    t = lambda q: f"{q[0]:+.2f} ({q[1]:+.2f} to {q[2]:+.2f})"
    print(f"  nearer than {NEAR:.0f} km less {FAR:.0f} km or more: {t(p[0])}")
    print(f"  the same less what strangers did at the same spot: {t(p[1])}")
    print("  HELD" if held(p) else "  NOT CONFIRMED")
    print("without a vote")
    a, b = P.other_days(d)
    print(f"  whales of other days: near places {a:+.2f}, far places {b:+.2f}")
    g, G = P.fade(d, D)
    print(f"  with every doubling of the distance, ranges of the two whales allowed for: {t((g, *np.percentile(G, [2.5, 97.5])))}")
    for q in dict.fromkeys(P.W.dep):
        m = P.W.dep[P.i] == q
        if min((m & (P.apart < NEAR)).sum(), (m & (P.apart >= FAR)).sum()) >= 10:
            print(f"  {q} alone: near {P.likeness(d, m & (P.apart < NEAR))[0]:+.2f}, far {P.likeness(d, m & (P.apart >= FAR))[0]:+.2f}")
    n = np.bincount(P.day[P.apart >= FAR], P.w[P.apart >= FAR], P.day.max() + 1)
    m = P.day != n.argmax()
    q = np.copy(P.w)
    P.w = q * m
    print(f"  without the day that weighs most among the far pairs: {t(P.difference(d, D))}")


def count():
    P = Pairs("test")
    print(f"test: {len(P.i)} pairs on {P.day.max() + 1} days")
    for a, b in ((0, NEAR), (NEAR, FAR), (FAR, 20)):
        m = (P.apart >= a) & (P.apart < b)
        n = np.bincount(P.day[m], P.w[m])
        print(f"  {a:.0f} to {b:.0f} km apart: {m.sum()} pairs on {(n > 0).sum()} days, the heaviest day has {n.max() / n.sum():.0%} of the weight")
    for q in dict.fromkeys(P.W.dep):
        m = P.W.dep[P.i] == q
        print(f"  {q}: {m.sum()} pairs, {(m & (P.apart < NEAR)).sum()} near, {(m & (P.apart >= FAR)).sum()} far")


def draw(a):
    kind, seed = a
    P = Pairs("test")
    rng, W = np.random.default_rng(seed), P.W
    d = np.zeros(len(W.z))
    for f in dict.fromkeys(W.file):
        k = np.flatnonzero(W.file == f)
        s = np.hypot(W.x[k][:, None] - W.x[k], W.y[k][:, None] - W.y[k]) / 1e3
        C = 0.7 * np.exp(-(s / 3.0) ** 2) if kind == "fades" else np.full(s.shape, 0.44)
        d[k] = np.linalg.cholesky(C + (1 - (0.7 if kind == "fades" else 0.44)) * np.eye(len(k)) + 1e-6 * np.eye(len(k))) @ rng.normal(size=len(k))
    return held(P.planned(d, 500))


def power(n=300):
    n = int(n)
    with Pool() as pool:
        for kind, say in (("fades", "likeness 0.70 side by side, 0.45 at 2 km, 0.12 at 4 km"), ("same", "likeness 0.44 at every distance")):
            print(f"  {say}: the plan holds in {np.mean(pool.map(draw, [(kind, s) for s in range(n)])):.0%} of {n} draws")


if __name__ == "__main__":
    {"count": count, "score": score, "power": power}[sys.argv[1]](*sys.argv[2:])
