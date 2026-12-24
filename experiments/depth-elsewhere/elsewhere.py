"""Do whales that hunt together hunt at one depth away from Blake Escarpment too? See plan.md.

    python3 elsewhere.py table OUT.csv NAME=tracks.pkl [...]     hunting depth of every whale, from tracks that went through echo_check.py
    python3 elsewhere.py count TABLE.csv                         whales, pairs and days. No depth is compared
    python3 elsewhere.py power PLACE.csv TABLE.csv               whales of PLACE cut down to the numbers of TABLE: how often would the plan hold?
    python3 elsewhere.py score TABLE.csv                         the planned score, once"""
import csv
import pickle
import re
import sys

import numpy as np

STEP, LEAST, SHALLOW, FAR = 20.0, 3, 150.0, 4000.0      # s, clicks with an echo in each step, m, m
APART, DAYS, NEAR, FEW = 15.0, 3, 700.0, 3              # degrees between two whales, days between strangers, m between places, strangers needed
REPS = 4000


def hunting(w):
    """middle depth of a whale after its way down, in steps of 20 s. None if it is too short, too shallow or too far"""
    p = w["paired"]
    t, z = w["t"][p], w["dep"][p]
    if len(t) < 15 or np.median(w["r"][p]) >= FAR:
        return None
    b = np.floor(t / STEP)
    u, n = np.unique(b, return_counts=True)
    u = u[n >= LEAST]
    T, Z = np.array([t[b == q].mean() for q in u]), np.array([np.median(z[b == q]) for q in u])
    for e in range(len(T), 3, -1):                      # the way down: a line of 0.6 to 2.2 m/s, 60 s and 60 m or more, from above 650 m
        a, c = np.polyfit(T[:e], Z[:e], 1)
        if 0.6 <= a <= 2.2 and np.median(abs(Z[:e] - a * T[:e] - c)) < 20 and T[e - 1] - T[0] >= 60 and Z[e - 1] - Z[0] >= 60 and Z[0] < 650:
            Z = Z[e:]
            break
    return float(np.median(Z)) if len(Z) >= LEAST and np.median(Z) > SHALLOW else None


def table(out, sources):
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(["deployment", "file", "depth", "range", "bearing"])
        for s in sources:
            name, path = s.split("=")
            files = pickle.load(open(path, "rb"))["files"]
            for k in sorted(files):
                for w in files[k][0]:
                    z = hunting(w)
                    if z is not None:
                        p, a = w["paired"], np.radians(w["az"])
                        o.writerow([name, re.search(r"\d{8}T\d{6}", k).group(), f"{z:.0f}", f"{np.median(w['r'][p]):.0f}",
                                    f"{np.degrees(np.arctan2(np.sin(a[p]).mean(), np.cos(a[p]).mean())):.1f}"])


class Whales:
    def __init__(self, rows):
        self.dep = np.array([r[0] for r in rows])
        self.station = np.array([r[0][:3] for r in rows])
        self.file = np.array([r[0] + r[1] for r in rows])
        self.day = np.array([r[0] + r[1][:8] for r in rows])
        self.when = np.array([np.datetime64(f"{r[1][:4]}-{r[1][4:6]}-{r[1][6:8]}") for r in rows]).astype(int)
        self.z, self.r, self.a = np.array([r[2:] for r in rows], float).T
        self.x, self.y = self.r * np.cos(np.radians(self.a)), self.r * np.sin(np.radians(self.a))
        self.i, self.j, self.w = self.pairs()

    def pairs(self):
        """two whales of one recording, 15 degrees apart or more. Every whale weighs one"""
        I, J, W = [], [], []
        for f in dict.fromkeys(self.file):
            k = np.flatnonzero(self.file == f)
            i, j = np.triu_indices(len(k), 1)
            i, j = k[i], k[j]
            ok = abs((self.a[i] - self.a[j] + 180) % 360 - 180) >= APART
            if ok.any():
                i, j = i[ok], j[ok]
                n = len(np.unique(np.r_[i, j]))
                I.append(i), J.append(j), W.append(np.full(len(i), n / len(i)))
        return np.concatenate(I), np.concatenate(J), np.concatenate(W)

    def plain(self):
        """depth less what is usual for the recorder, the distance and the bearing, in its own spread"""
        d = np.zeros(len(self.z))
        for s in dict.fromkeys(self.station):
            m = self.station == s
            a = np.radians(self.a[m])
            A = np.column_stack([*[(self.dep[m] == q) * 1.0 for q in dict.fromkeys(self.dep[m])], self.r[m] / 1e3, (self.r[m] / 1e3) ** 2, np.cos(a), np.sin(a)])
            v = self.z[m] - A @ np.linalg.lstsq(A, self.z[m], rcond=None)[0]
            d[m] = v / v.std()
        return d

    def strangers(self, d):
        """the same less the mean of whales of the same recorder site that hunted within 700 m of the place three days or more before or after"""
        out = np.full(len(d), np.nan)
        for q in range(len(d)):
            m = (self.station == self.station[q]) & (abs(self.when - self.when[q]) >= DAYS) & (np.hypot(self.x - self.x[q], self.y - self.y[q]) < NEAR)
            if m.sum() >= FEW:
                out[q] = d[q] - d[m].mean()
        return out

    def alike(self, d, keep=None, seed=0):
        """correlation of two whales of one recording, 95% by drawing days"""
        m = np.isfinite(d[self.i]) & np.isfinite(d[self.j])
        if keep is not None:
            m &= keep[self.i] & keep[self.j]
        i, j, w = self.i[m], self.j[m], self.w[m]
        u, k = np.unique(self.day[i], return_inverse=True)
        c, v = np.bincount(k, w * d[i] * d[j]), np.bincount(k, w * (d[i] ** 2 + d[j] ** 2) / 2)
        q = np.random.default_rng(seed).integers(len(u), size=(REPS, len(u)))
        lo, hi = np.percentile(c[q].sum(1) / v[q].sum(1), [2.5, 97.5])
        return c.sum() / v.sum(), lo, hi, len(i), len(u)


def load(path):
    return Whales([(r["deployment"], r["file"], float(r["depth"]), float(r["range"]), float(r["bearing"])) for r in csv.DictReader(open(path))])


def text(q):
    return f"{q[0]:+.2f} ({q[1]:+.2f} to {q[2]:+.2f}), {q[3]} pairs on {q[4]} days"


def count(W):
    print(f"{len(W.z)} whales on {len(set(W.day))} days, {len(W.i)} pairs in {len(set(W.file[W.i]))} recordings on {len(set(W.day[W.i]))} days")
    for s in dict.fromkeys(W.dep):
        k = W.dep[W.i] == s
        print(f"  {s}: {(W.dep == s).sum()} whales, {k.sum()} pairs on {len(set(W.day[W.i][k]))} days")


def power(P, W, n=300):
    """days of P with the numbers of whales that W has. The whales keep their own recording, or get whales of other days beside them"""
    rng = np.random.default_rng(0)
    want = {}
    for f in dict.fromkeys(W.file):
        want.setdefault(W.day[W.file == f][0], []).append((W.file == f).sum())
    files = {}
    for f in dict.fromkeys(P.file):
        files.setdefault(P.day[P.file == f][0], []).append(np.flatnonzero(P.file == f))
    out = {True: [], False: []}
    for real in out:
        for _ in range(n):
            rows = []
            for q, (day, sizes) in enumerate(want.items()):
                for e, size in enumerate(sizes):
                    can = []
                    while not can:                          # a day of P with a recording of this many whales
                        d = files[list(files)[rng.integers(len(files))]]
                        can = [f for f in d if len(f) >= size]
                    k = rng.permutation(can[rng.integers(len(can))])[:size]
                    if not real:
                        k = [rng.integers(len(P.z)) for _ in range(size)]
                    name = day[:6]
                    rows += [(name, day[6:] + f"T{e:06d}", P.z[g], P.r[g], P.a[g]) for g in k]
            V = Whales(rows)
            d = V.plain()
            out[real].append((V.alike(d)[:3], V.alike(V.strangers(d))[:3]))
    for real, v in out.items():
        v = np.array(v)
        print(f"{'whales of one recording' if real else 'whales of any days'}: middle {np.median(v[:, 0, 0]):+.2f}, held in {np.mean(v[:, 0, 1] > 0):.0%}. "
              f"Less strangers at the place: {np.median(v[:, 1, 0]):+.2f}, held in {np.mean(v[:, 1, 1] > 0):.0%}")


def score(W):
    count(W)
    d = W.plain()
    a, b = W.alike(d), W.alike(W.strangers(d))
    print("two whales of one recording       ", text(a))
    print("less strangers at the same place  ", text(b))
    print("  ->", "HELD" if a[1] > 0 and b[1] > 0 else "HELD, BUT MAY BE THE PLACE" if a[1] > 0 else "NOT CONFIRMED")
    for s in dict.fromkeys(W.station):
        print(f"  {s}: {text(W.alike(d, W.station == s))}")
    for s in dict.fromkeys(W.dep):
        if len(set(W.day[W.i][W.dep[W.i] == s])) > 2:
            print(f"    {s}: {text(W.alike(d, W.dep == s))}")
    print("  nearer than 2 km:", text(W.alike(d, W.r < 2000)))


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == "power":
        power(load(sys.argv[2]), load(sys.argv[3]))
    else:
        {"count": count, "score": score}[sys.argv[1]](load(sys.argv[2]))
