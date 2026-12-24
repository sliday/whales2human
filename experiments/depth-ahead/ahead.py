"""Does the depth of a hunting whale foretell how deep another whale hunts later? See plan.md.

    python3 ahead.py count                numbers of the test whales. No depth is compared
    python3 ahead.py score development    the seasons on which the question arose
    python3 ahead.py power                depths drawn anew at the places and times of the test whales: how often would the plan hold?
    python3 ahead.py score test           the planned score, once"""
import csv
import sys
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import whales as E  # noqa: E402

SEASONS = {"development": ("ble384", "ble705"), "test": ("ble508", "ble501", "sav505", "sav509", "sav510", "sav679", "wil379", "wil504", "wil511", "wil532")}
SOON, LATE = 60.0, 2700.0                               # s from the last click of the earlier whale to the first of the later one
SPEED, SPARE = 2.5, 300.0                               # m/s and m. Farther than that the earlier whale cannot have come: it is another whale
HEAVY = ("ble50820180910", "ble50820180911")            # two days with a large gathering, known to weigh most
REPS = 4000


class Later:
    """pairs of an earlier and a later whale that surely are two"""

    def __init__(self, season):
        r = [q for q in csv.DictReader(open(HERE / "whales.csv")) if q["deployment"] in SEASONS[season]]
        self.W = W = E.Whales([(q["deployment"], q["file"], float(q["depth"]), float(q["range"]), float(q["bearing"])) for q in r])
        t = np.array([datetime.strptime(q["file"], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp() for q in r])
        self.first, self.last = t + np.array([float(q["first"]) for q in r]), t + np.array([float(q["last"]) for q in r])
        I, J = [], []
        for s in dict.fromkeys(W.dep):
            k = np.flatnonzero(W.dep == s)
            i, j = np.meshgrid(k, k, indexing="ij")
            wait = self.first[j] - self.last[i]
            m = (wait >= SOON) & (wait < LATE) & (np.hypot(W.x[i] - W.x[j], W.y[i] - W.y[j]) > SPEED * wait + SPARE)
            I.append(i[m]), J.append(j[m])
        self.i, self.j = np.concatenate(I), np.concatenate(J)
        self.wait = (self.first[self.j] - self.last[self.i]) / 60
        self.apart = np.hypot(W.x[self.i] - W.x[self.j], W.y[self.i] - W.y[self.j]) / 1e3
        self.names, self.day = np.unique(W.day[self.j], return_inverse=True)
        self.heavy = np.isin(self.names[self.day], HEAVY)

    def draws(self, reps, seed=0):
        n = len(self.names)
        rng = np.random.default_rng(seed)
        return np.array([np.bincount(rng.integers(n, size=n), minlength=n) for _ in range(reps)])

    def likeness(self, d, D, m=None):
        """correlation of the earlier and the later depth, every later whale of equal weight: value and 95% by drawing days"""
        m = (np.ones(len(self.i), bool) if m is None else m) & np.isfinite(d[self.i]) & np.isfinite(d[self.j])
        i, j, k, n = self.i[m], self.j[m], self.day[m], len(self.names)
        w = 1 / np.bincount(j, minlength=len(d))[j]
        c, v = np.bincount(k, w * d[i] * d[j], n), np.bincount(k, w * (d[i] ** 2 + d[j] ** 2) / 2, n)
        return c.sum() / v.sum(), *np.percentile((D @ c) / (D @ v + 1e-12), [2.5, 97.5]), m.sum(), len(set(j)), len(set(k))

    def less_the_usual(self, d):
        """the depth less the usual course of the day at the recorder site, then less strangers at the same spot"""
        W, e = self.W, np.array(d)
        h = (self.first % 86400) / 43200 * np.pi
        for s in dict.fromkeys(W.station):
            m = W.station == s
            A = np.column_stack([np.ones(m.sum()), np.cos(h[m]), np.sin(h[m]), np.cos(2 * h[m]), np.sin(2 * h[m])])
            e[m] = d[m] - A @ np.linalg.lstsq(A, d[m], rcond=None)[0]
        return W.strangers(e)

    def planned(self, d, reps=REPS, seed=0):
        D = self.draws(reps, seed)
        return self.likeness(d, D), self.likeness(d, D, ~self.heavy), self.likeness(self.less_the_usual(d), D)


def held(p):
    return all(q[1] > 0 for q in p)


def text(q):
    return f"{q[0]:+.2f} ({q[1]:+.2f} to {q[2]:+.2f}), {q[3]} pairs, {q[4]} later whales on {q[5]} days"


def slope(P, d):
    """best multiple of the mean depth of the earlier whales as a forecast of the later one"""
    n = np.bincount(P.j, minlength=len(d))
    m = n > 0
    x = np.bincount(P.j, d[P.i], len(d))[m] / n[m]
    return x, d[m], np.unique(P.W.day[m], return_inverse=True)[1]


def score(season):
    P = Later(season)
    d = P.W.plain()
    D = P.draws(REPS)
    p = P.planned(d)
    print(f"{season}\n  earlier and later whale: {text(p[0])}\n  without 10 and 11 September 2018: {text(p[1])}\n  less the usual course of the day and strangers at the spot: {text(p[2])}")
    print("  HELD" if held(p) else "  NOT CONFIRMED")
    print("without a vote")
    for a, b in ((1, 5), (5, 15), (15, 25), (25, 45)):
        print(f"  {a} to {b} min later: {text(P.likeness(d, D, (P.wait >= a) & (P.wait < b)))}")
    for a, b in ((0, 2), (2, 3), (3, 4), (4, 20)):
        m = (P.apart >= a) & (P.apart < b)
        if m.sum() > 20:
            print(f"  {a} to {b} km apart: {text(P.likeness(d, D, m))}")
    for s in dict.fromkeys(P.W.dep):
        m = P.W.dep[P.i] == s
        if m.sum() >= 40:
            print(f"  {s} alone: {text(P.likeness(d, D, m))}")
    Q = Later("development")
    x, y, _ = slope(Q, Q.W.plain())
    b = (x * y).sum() / (x * x).sum()
    x, y, k = slope(P, d)
    e = np.bincount(k, y ** 2 - (y - b * x) ** 2), np.bincount(k, y ** 2)
    q = np.random.default_rng(1).integers(len(e[0]), size=(REPS, len(e[0])))
    lo, hi = np.percentile(e[0][q].sum(1) / e[1][q].sum(1), [2.5, 97.5])
    print(f"  forecast {b:.2f} times the mean of the earlier whales, the number taken from the first seasons: {e[0].sum() / e[1].sum():.0%} of the squared error ({lo:.0%} to {hi:.0%})")


def count():
    P = Later("test")
    for say, m in (("all", np.ones(len(P.i), bool)), ("without 10 and 11 September 2018", ~P.heavy)):
        w = np.bincount(P.day[m], 1 / np.bincount(P.j)[P.j[m]])
        print(f"{say}: {m.sum()} pairs, {len(set(P.j[m]))} later whales on {(w > 0).sum()} days, the heaviest day has {w.max() / w.sum():.0%} of the weight")
    for s in dict.fromkeys(P.W.dep):
        m = P.W.dep[P.i] == s
        print(f"  {s}: {m.sum()} pairs, {len(set(P.j[m]))} later whales on {len(set(P.day[m]))} days")


def draw(a):
    amount, seed = a
    P = Later("test")
    rng, W, t = np.random.default_rng(seed), P.W, (P.first + P.last) / 120
    d = np.zeros(len(t))
    for q in dict.fromkeys(W.day):
        k = np.flatnonzero(W.day == q)
        s = np.hypot(W.x[k][:, None] - W.x[k], W.y[k][:, None] - W.y[k]) / 1e3
        C = amount * np.exp(-(s / 3.5) ** 2 - ((t[k][:, None] - t[k]) / 70) ** 2) + (1 - amount + 1e-6) * np.eye(len(k))
        d[k] = np.linalg.cholesky(C) @ rng.normal(size=len(k))
    return held(P.planned(d, 500, seed))


def power(n=200):
    with Pool() as pool:
        for amount in (0.62, 0.35, 0.0):
            print(f"  likeness {amount:.2f} side by side, fading over 3.5 km and 70 min: the plan holds in {np.mean(pool.map(draw, [(amount, s) for s in range(int(n))])):.0%} of {n} draws")


if __name__ == "__main__":
    {"count": count, "score": score, "power": power}[sys.argv[1]](*sys.argv[2:])
