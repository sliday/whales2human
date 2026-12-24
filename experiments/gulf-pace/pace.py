"""Click pace of whales that hunt at the same time in the Gulf of Mexico. See plan.md.

    python3 pace.py count DATA SITE [SITE ...]      numbers only. No pace of one whale is compared with that of another
    python3 pace.py score DATA SITE [SITE ...]      the three predictions
    python3 pace.py power DATA SITE [SITE ...]      paces drawn anew for these whales: how often would each prediction hold?

DATA: folder with the tables of tracks.py"""
import csv
import gzip
import sys
from collections import defaultdict
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np

from tracks import APART, REPEAT, TOGETHER, TWIN

REPS = 4000
STEP = 300.0                                              # A step: 5 minutes
FEW = 15                                                  # days with two whales at once. Below that no verdict
AHEAD, BACK = 900.0, 240.0                                # forecast 15 minutes ahead from the last 4 minutes
LIMIT = 0.20                                              # B: a fifth of the other's change


class Gulf:
    def __init__(self, data, sites):
        self.t, self.p, self.first, self.last, day, self.I, self.J, site = [], [], [], [], [], [], [], []
        for c, s in enumerate(sites):
            n = len(self.t)
            for q in csv.DictReader(open(f"{data}/whales-{s}.csv")):
                self.first.append(float(q["first"])), self.last.append(float(q["last"]))
                day.append(datetime.fromtimestamp(float(q["first"]), timezone.utc).strftime("%Y%m%d"))
                self.t.append([]), self.p.append([]), site.append(c)
            for q in csv.DictReader(gzip.open(f"{data}/minutes-{s}.csv.gz", "rt")):
                if float(q["interval"]) > 0.2:
                    self.t[n + int(q["whale"])].append(float(q["time"])), self.p[n + int(q["whale"])].append(np.log(float(q["interval"])))
            for q in csv.DictReader(open(f"{data}/pairs-{s}.csv")):
                if float(q["seconds"]) >= TOGETHER and float(q["apart"]) >= APART and float(q["repeats"]) <= REPEAT and not float(q["twin"]) > TWIN:
                    self.I.append(n + int(q["whale"])), self.J.append(n + int(q["other"]))
        self.t, self.p = [np.array(x) for x in self.t], [np.array(x) for x in self.p]
        good = np.array([len(x) >= 8 for x in self.t])
        self.I, self.J = np.array(self.I), np.array(self.J)
        m = good[self.I] & good[self.J]
        self.I, self.J, self.good = self.I[m], self.J[m], good
        self.first, self.last = np.array(self.first), np.array(self.last)
        self.site = np.array(site)
        self.names, self.day = np.unique(day, return_inverse=True)
        self.settle()

    def settle(self):
        m = np.array([np.median(x) if len(x) else np.nan for x in self.p])
        self.mean = np.array([np.nanmean(m[self.good & (self.site == c)]) for c in range(self.site.max() + 1)])[self.site]   # usual pace of the site
        self.sd = np.nanstd((m - self.mean)[self.good])
        self.z = (m - self.mean) / self.sd

    def level(self, k, a, b, least):
        m = (self.t[k] >= a) & (self.t[k] < b)
        return self.p[k][m].mean() if m.sum() >= least else np.nan

    def draw(self, days, reps, seed=0):
        """days drawn with replacement among those that have data: how often each is drawn"""
        u = np.unique(days)
        n = len(u)
        rng = np.random.default_rng(seed)
        D = np.zeros((reps, len(self.names)))
        D[:, u] = [np.bincount(rng.integers(n, size=n), minlength=n) for _ in range(reps)]
        return D

    def alike(self, x, y, i, j, reps=REPS):
        """mean product over mean square. A pair weighs 1 / sqrt(pairs of the one x pairs of the other)"""
        c = np.bincount(np.r_[i, j], minlength=len(self.t))
        w, k, n = 1 / np.sqrt(c[i] * c[j]), self.day[i], len(self.names)
        a, b = np.bincount(k, w * x * y, n), np.bincount(k, w * (x * x + y * y) / 2, n)
        D = self.draw(k, reps)
        return a.sum() / b.sum(), *np.percentile((D @ a) / (D @ b), [2.5, 97.5]), len(i), len(set(i) | set(j)), len(set(k))

    def at_once(self, m=slice(None), reps=REPS):
        return self.alike(self.z[self.I[m]], self.z[self.J[m]], self.I[m], self.J[m], reps)

    def heaviest(self):
        c = np.bincount(np.r_[self.I, self.J], minlength=len(self.t))
        w = np.bincount(self.day[self.I], 1 / np.sqrt(c[self.I] * c[self.J]), len(self.names))
        return w.argmax(), w.max() / w.sum()

    def steps(self):
        """change of the pace from one five minutes to the next, two whales at the same moment"""
        o = []
        for i, j in zip(self.I, self.J):
            for T in np.arange(max(self.first[i], self.first[j]) + STEP, min(self.last[i], self.last[j]) - STEP + 1, STEP):
                x = [self.level(k, T, T + STEP, 5) - self.level(k, T - STEP, T, 5) for k in (i, j)]
                if np.isfinite(x).all():
                    o.append((i, j, *x))
        o = np.array(o)
        return o[:, 0].astype(int), o[:, 1].astype(int), o[:, 2], o[:, 3]

    def ahead(self, wait=AHEAD):
        """whale, its pace in the last 4 minutes, in all its past, minutes since its first click, mean of the others in the last 4 minutes, its pace later"""
        mates, o = defaultdict(list), []
        for i, j in zip(self.I, self.J):
            mates[i].append(j), mates[j].append(i)
        for i in mates:
            z = lambda v: (v - self.mean[i]) / self.sd
            for T in np.arange(self.first[i] + BACK, self.last[i] - wait + 1, 120.0):
                own, past, later = self.level(i, T - BACK, T, 5), self.level(i, -1e12, T, 5), self.level(i, T + wait - 120, T + wait + 120, 4)
                v = np.array([self.level(j, T - BACK, T, 5) for j in mates[i]])
                if np.isfinite(v).any() and np.isfinite([own, past, later]).all():
                    o.append((i, z(own), z(past), (T - self.first[i]) / 1800, z(np.nanmean(v)), z(later)))
        return np.array(o)

    def beyond(self, o, reps=REPS):
        """coefficient of the others beside the whale's own past, every whale of equal weight. Share of the squared error they take off, day by day left out"""
        i, y = o[:, 0].astype(int), o[:, 5]
        w, k = 1 / np.bincount(i)[i], np.unique(self.day[i], return_inverse=True)[1]
        X, n = np.column_stack([np.ones(len(o)), o[:, 1:5]]), k.max() + 1
        fit = lambda X, y, w: np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
        G, H = np.array([(X[k == q] * w[k == q, None]).T @ X[k == q] for q in range(n)]), np.array([(X[k == q] * w[k == q, None]).T @ y[k == q] for q in range(n)])
        rng = np.random.default_rng(0)
        c = []
        for _ in range(reps):
            q = rng.integers(n, size=n)
            c.append(np.linalg.lstsq(G[q].sum(0), H[q].sum(0), rcond=None)[0][-1])
        e = np.zeros((2, n))
        for q in range(n):
            t = k == q
            for a, Z in enumerate((X[:, :-1], X)):
                e[a, q] = (w[t] * (y[t] - Z[t] @ fit(Z[~t], y[~t], w[~t])) ** 2).sum()
        return fit(X, y, w)[-1], *np.percentile(c, [2.5, 97.5]), len(o), len(set(i)), n, 1 - e[1].sum() / e[0].sum()

    def planned(self, reps=REPS):
        h, _ = self.heaviest()
        return self.at_once(reps=reps), self.at_once(self.day[self.I] != h, reps), self.alike(*self.steps()[2:], *self.steps()[:2], reps), self.beyond(self.ahead(), reps)


def verdicts(a, b, c, d):
    return a[1] > 0 and b[1] > 0, c[2] < LIMIT, d[1] > 0


def text(r):
    return f"{r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}), {r[3]} pairs, {r[4]} whales, {r[5]} days"


def count(G):
    h, share = G.heaviest()
    s, o = G.steps(), G.ahead()
    print(f"{G.good.sum()} whales on {len(set(G.day[G.good]))} days. At once: {len(G.I)} pairs, {len(set(G.I) | set(G.J))} whales, {len(set(G.day[G.I]))} days, the heaviest {G.names[h]} has {share:.0%} of the weight")
    print(f"steps of 5 minutes: {len(s[0])}, {len(set(s[0]) | set(s[1]))} whales, {len(set(G.day[s[0]]))} days")
    print(f"15 minutes ahead: {len(o)} moments, {len(set(o[:, 0]))} whales, {len(set(G.day[o[:, 0].astype(int)]))} days")


def score(G):
    a, b, c, d = G.planned()
    v = verdicts(a, b, c, d)
    say = lambda x: "TOO FEW DAYS" if a[5] < FEW else "HELD" if x else "NOT CONFIRMED"
    print(f"A  the pace of two whales heard at once: {text(a)}\n   without the heaviest day: {text(b)}   {say(v[0])}")
    print(f"B  their changes from five minutes to the next: {text(c).replace('pairs', 'steps')}, has to stay below {LIMIT:+.2f}   {say(v[1])}")
    print(f"C  the others beside the whale's own past, 15 minutes ahead: {text(d).replace('pairs', 'moments')}, {d[6]:.1%} of the squared error   {say(v[2])}")
    print("without a vote")
    gap = np.maximum(G.first[:, None] - G.last, (G.first[:, None] - G.last).T) / 3600
    ok = np.triu(G.good[:, None] & G.good & (G.site[:, None] == G.site), 1)
    for lo, hi in ((0.02, 0.5), (0.5, 1.5), (1.5, 3.5), (3.5, 12), (20, 28), (72, 1e9)):
        i, j = np.nonzero(ok & (gap >= lo) & (gap < hi))
        print(f"  {lo:g} to {hi:g} h apart: {text(G.alike(G.z[i], G.z[j], i, j))}" if hi < 1e9 else f"  three days apart or more: {text(G.alike(G.z[i], G.z[j], i, j))}")
    for w in (300, 600, 1200):
        r = G.beyond(G.ahead(w))
        print(f"  the others, {w / 60:.0f} minutes ahead: {text(r).replace('pairs', 'moments')}, {r[6]:.1%} of the squared error")


def draw(a):
    G, shared, follow, seed = a
    rng = np.random.default_rng(seed)
    n = len(G.names)
    old, mean = [x.copy() for x in G.p], G.mean.copy()
    # a pace of the day, one of the whale, slow changes of its own, noise of a minute. follow: share of the other's slow changes that a whale takes up
    day, whale = rng.normal(size=n) * np.sqrt(shared), rng.normal(size=len(G.t)) * np.sqrt(1 - shared)
    slow = []
    for t in G.t:
        x = np.zeros(len(t))
        for k in range(1, len(t)):
            r = np.exp(-(t[k] - t[k - 1]) / 600)
            x[k] = r * x[k - 1] + rng.normal() * np.sqrt(1 - r * r)
        slow.append(x)
    mates = defaultdict(list)
    for i, j in zip(G.I, G.J):
        mates[i].append(j), mates[j].append(i)
    for k, t in enumerate(G.t):
        x = slow[k].copy()
        if follow and mates[k]:
            x += follow * np.mean([np.interp(t, G.t[j], slow[j], left=0, right=0) for j in mates[k]], 0) * np.sqrt(len(mates[k]))
        G.p[k] = mean[k] + 0.09 * (day[G.day[k]] + whale[k]) + 0.07 * x + 0.05 * rng.normal(size=len(t))
    G.settle()
    out = G.planned(400)
    G.p = old
    G.settle()
    return [*verdicts(*out), out[0][0], out[2][0], out[3][0]]


def power(G, n=100):
    with Pool() as pool:
        for shared, follow in ((0.4, 0.0), (0.25, 0.0), (0.0, 0.0), (0.4, 0.3)):
            r = np.array(pool.map(draw, [(G, shared, follow, s) for s in range(n)]), float)
            print(f"shared by the day {shared:.2f}, taken up from the other {follow:.1f}: A holds in {r[:, 0].mean():.0%}, B in {r[:, 1].mean():.0%}, C in {r[:, 2].mean():.0%} of {n} draws. Middle values {np.median(r[:, 3]):+.2f}, {np.median(r[:, 4]):+.2f}, {np.median(r[:, 5]):+.2f}", flush=True)


if __name__ == "__main__":
    {"count": count, "score": score, "power": power}[sys.argv[1]](Gulf(sys.argv[2], sys.argv[3:]))
