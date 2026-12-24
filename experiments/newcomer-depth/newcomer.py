"""Do whales that hunt already foretell how deep the next one goes, before it is heard? See plan.md.

    python3 newcomer.py table OUT.csv NAME=tracks.pkl [...]     whales on their way down, from tracks that went through echo_check.py
    python3 newcomer.py count TABLE.csv                         numbers only
    python3 newcomer.py fit TABLE.csv                           slope and spreads of a season, to be frozen
    python3 newcomer.py power TABLE.csv                         planted stops in the recordings of TABLE: how often would the plan hold?
    python3 newcomer.py score TABLE.csv                         the planned score, once"""
import csv
import pickle
import re
import sys
from multiprocessing import Pool

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

STEP, LEAST = 20.0, 3                                  # s, and clicks with an echo in each step
RATE, OFF, LONG, DEEPER, SHALLOW = (0.6, 2.2), 20.0, 60.0, 60.0, 650.0      # way down: m/s, m off the line, s, m gained, first depth in m
APART, STAYS = 15.0, 30.0                              # degrees from the newcomer, and s that a hunter is heard on after the newcomer began
SLOPE, ALONE, TOLD = 0.50, 2.30, 2.22                  # frozen on ble384 and ble705: slope, and spread of the stop without and with the hunters, in 100 m
REPS = 4000


def steps(w):
    p = w["paired"]
    t, z = w["t"][p], w["dep"][p]
    b = np.floor(t / STEP)
    u, n = np.unique(b, return_counts=True)
    u = u[n >= LEAST]
    return np.array([t[b == q].mean() for q in u]), np.array([np.median(z[b == q]) for q in u])


def way_down(T, Z):
    """number of steps in the longest steady way down at the beginning of a track, and its rate. 0 if there is none"""
    for e in range(len(T), 3, -1):
        a, c = np.polyfit(T[:e], Z[:e], 1)
        if RATE[0] <= a <= RATE[1] and np.median(abs(Z[:e] - a * T[:e] - c)) < OFF and T[e - 1] - T[0] >= LONG and Z[e - 1] - Z[0] >= DEEPER and Z[0] < SHALLOW:
            return e, a
    return 0, np.nan


def bearing(w):
    a = np.radians(w["az"])
    return np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean()))


HEAD = "deployment,file,first_heard,first_depth,rate,last_depth,stop,could_see,range,bearing,hunters,hunters_depth,hunters_range,hunters_apart".split(",")


def table(out, sources):
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(HEAD)
        for s in sources:
            name, path = s.split("=")
            files = pickle.load(open(path, "rb"))["files"]
            for k in sorted(files):
                X = [(w, *steps(w), bearing(w)) for w in files[k][0] if w["paired"].sum() >= 15]
                X = [(w, T, Z, b, *way_down(T, Z)) for w, T, Z, b in X]
                for i, (w, T, Z, b, e, rate) in enumerate(X):
                    if not e:
                        continue
                    first = w["t"][0]
                    stop = np.median(Z[e:]) if len(Z) - e >= 3 else np.nan          # a minute or more after the way down
                    hunters = []
                    for j, (v, U, Y, q, g, _) in enumerate(X):
                        turn = abs((b - q + 180) % 360 - 180)
                        if j == i or turn < APART or v["t"][-1] < first + STAYS:    # heard on beside the newcomer, so it is another whale
                            continue
                        m = (U < first) & (np.arange(len(U)) >= g)                  # after its own way down, before the newcomer is heard
                        if m.sum() >= 2:
                            hunters.append((np.median(Y[m]), np.median(v["r"][v["paired"]]), turn))
                    h = np.mean(hunters, axis=0) if hunters else (np.nan,) * 3
                    see = Z[0] + rate * (w["t"][-1] - T[0])                         # as deep as it could have been followed
                    o.writerow([name, re.search(r"\d{8}T\d{6}", k).group(), f"{first:.0f}", f"{Z[0]:.0f}", f"{rate:.2f}", f"{Z[e - 1]:.0f}", *(f"{x:.0f}" if np.isfinite(x) else "" for x in (stop, see, np.median(w["r"][w["paired"]]), b)),
                                len(hunters), *(f"{x:.0f}" if np.isfinite(x) else "" for x in h)])


class Newcomers:
    """depths in 100 m"""

    def __init__(self, path):
        r = list(csv.DictReader(open(path)))
        n = lambda k: np.array([float(x[k] or "nan") for x in r])
        self.dep, self.site = np.array([x["deployment"] for x in r]), np.array([x["deployment"][:3] for x in r])
        self.day = np.array([x["deployment"] + x["file"][:8] for x in r])
        hour = np.array([int(x["file"][9:11]) + int(x["file"][11:13]) / 60 for x in r])
        self.night = ((hour - 5) % 24 < 6) | ((hour - 5) % 24 >= 18)                # local time by the sun, about
        self.seen = np.isfinite(n("stop"))
        self.y = np.where(self.seen, n("stop"), n("last_depth")) / 100
        self.see = np.maximum(n("could_see"), n("last_depth")) / 100
        self.r, self.h, self.hr, self.apart = n("range") / 1e3, n("hunters_depth") / 100, n("hunters_range") / 1e3, n("hunters_apart")
        a, ble = np.radians(n("bearing")), self.site == "ble"                       # the sea floor slopes, enough whales to allow for it at one site only
        self.X = np.column_stack([*[(self.site == s) * 1.0 for s in np.unique(self.site)], self.night - 0.5, self.r - 2.5, ble * np.cos(a), ble * np.sin(a)])
        self.with_h = np.isfinite(self.h)

    def usual(self, w, y=None, slope=False):
        """usual stop by site, night, distance and bearing, spread, and slope on the hunters if asked. A stop not seen counts as deeper than the last depth"""
        y = self.y if y is None else y
        c = self.away(w)
        k = self.X.shape[1]

        def loss(p):
            z = (y - self.X @ p[:k] - (p[k + 1] * c if slope else 0)) / np.exp(p[k])
            return -(w * np.where(self.seen, norm.logpdf(z) - p[k], norm.logsf(z))).sum() + 0.05 * (((p[:k - 4] - 6) / 2) ** 2).sum() + 0.5 * (p[k - 4:k] ** 2).sum()
        q = minimize(loss, np.r_[np.full(k - 4, 6.0), np.zeros(4), np.log(2), np.zeros(int(slope))], method="L-BFGS-B").x
        return q[:k], np.exp(q[k]), (q[k + 1] if slope else 0)

    def away(self, w):
        """depth of the hunters less what is usual for hunters at the site, 0 if there are none"""
        c = np.zeros(len(self.y))
        for s in np.unique(self.site):
            m = (self.site == s) & self.with_h
            if m.any():
                g = m & (w > 0)
                c[m] = self.h[m] - (np.average(self.h[g], weights=w[g]) if g.any() else self.h[m].mean())
        return c

    def gain(self, slope=SLOPE, keep=None):
        """log likelihood of each newcomer with hunters, forecast with them less forecast without. The usual depth comes from other days"""
        out = np.full(len(self.y), np.nan)
        m = self.with_h if keep is None else self.with_h & keep
        for d in np.unique(self.day[m]):
            w = (self.day != d) * 1.0
            q, k = (self.day == d) & m, self.usual(w)[0]
            u, c = self.X[q] @ k, self.away(w)[q]
            f = lambda mean, sd: np.where(self.seen[q], norm.logpdf(self.y[q], mean, sd), norm.logsf(self.y[q], mean, sd))
            out[q] = f(u + slope * c, TOLD) - f(u, ALONE)
        return out

    def total(self, g, seed=0):
        m = np.isfinite(g)
        k = np.unique(self.day[m], return_inverse=True)[1]
        v, n = np.bincount(k, g[m]), np.bincount(k)
        q = np.random.default_rng(seed).integers(len(v), size=(REPS, len(v)))
        b = v[q].sum(1) / n[q].sum(1)
        return v.sum() / n.sum(), *np.percentile(b, [2.5, 97.5]), n.sum(), len(v)

    def slope(self, reps=300, seed=0):
        k = np.unique(self.day, return_inverse=True)[1]
        rng, one = np.random.default_rng(seed), np.ones(len(self.y))
        b = [self.usual(np.bincount(rng.integers(k.max() + 1, size=k.max() + 1), minlength=k.max() + 1)[k] * 1.0, slope=True)[2] for _ in range(reps)]
        return self.usual(one, slope=True)[2], *np.percentile(b, [2.5, 97.5])


def count(path):
    N = Newcomers(path)
    m = N.with_h
    print(f"{path}: {len(N.y)} whales on their way down, stop seen for {N.seen.sum()}. {m.sum()} came while others hunted, stop seen for {(m & N.seen).sum()}, on {len(set(N.day[m]))} days")
    for s in dict.fromkeys(N.dep):
        print(f"  {s}: {(N.dep == s).sum()}, {(m & (N.dep == s)).sum()} with hunters, stop seen for {(m & N.seen & (N.dep == s)).sum()}, days {len(set(N.day[m & (N.dep == s)]))}")


def fit(path):
    N = Newcomers(path)
    one = np.ones(len(N.y))
    k, alone, _ = N.usual(one)
    _, told, b = N.usual(one, slope=True)
    print(f"{path}: usual stop {', '.join(f'{s} {100 * x:.0f} m' for s, x in zip(np.unique(N.site), k[:-4]))}, by night {100 * k[-4]:+.0f} m, spread {100 * alone:.0f} m alone, {100 * told:.0f} m with the hunters")
    s = N.slope()
    print(f"  slope on the depth of the hunters {s[0]:.2f} ({s[1]:.2f} to {s[2]:.2f})")


def show(N):
    g = N.total(N.gain())
    print(f"  gain of the forecast {g[0]:+.3f} ({g[1]:+.3f} to {g[2]:+.3f}) for each newcomer, {g[3]} newcomers on {g[4]} days")
    s = N.slope()
    print(f"  slope on the depth of the hunters {s[0]:+.2f} ({s[1]:+.2f} to {s[2]:+.2f})")
    return g, s


def draw(a):
    path, b, seed = a
    N = Newcomers(path)
    rng, one = np.random.default_rng(seed), np.ones(len(N.y))
    k, c = N.usual(one)[0], N.away(one)
    day = np.unique(N.day, return_inverse=True)[1]
    own = np.sqrt(0.3) * rng.normal(size=day.max() + 1)[day] + np.sqrt(0.7) * rng.normal(size=len(day))
    s = N.X @ k + b * c + (TOLD if b else ALONE) * own
    N.seen, N.y = s < N.see, np.minimum(s, N.see)
    return N.slope(reps=100, seed=seed)[1] > 0


def power(path, n=80):
    """the newcomers of TABLE keep place, time, hunters and how long they are heard. Their stops are drawn anew, those of one day share 30% of their spread"""
    with Pool() as pool:
        for b in (0.0, 0.3, 0.5):
            print(f"  true slope {b:.1f}: the plan holds in {np.mean(pool.map(draw, [(path, b, i) for i in range(n)])):.0%} of {n} draws", flush=True)


def score(path):
    print(path)
    g, s = show(Newcomers(path))
    print("  HELD" if s[1] > 0 else "  NOT CONFIRMED")


if __name__ == "__main__":
    {"table": lambda a: table(a[0], a[1:]), "count": lambda a: count(*a), "fit": lambda a: fit(*a), "power": lambda a: power(*a), "score": lambda a: score(*a)}[sys.argv[1]](sys.argv[2:])
