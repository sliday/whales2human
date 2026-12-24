#!/usr/bin/env python3
"""T-1978 takes noise, loudness, gaps and clock out of the pace, and the likeness shrinks. Does that show that they made it? Plan: plan.md. Needs numpy.

python3 -I taken.py --check   the published scores again, made-up whales. No verdict
python3 -I taken.py --score"""
import csv, datetime as dt, hashlib, os, pathlib, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from concurrent.futures import ProcessPoolExecutor
import numpy as np

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
SETS = {"test 1": "pace-test-ble", "test 2": "pace-test-other", "test 3": "pace-test-third"}
SHA = {"pace-test-ble": "fc550f7566ae106ec0d0d24c7c47675bb158f5bcd7dd79b42df327b7839e2dc7", "pace-test-other": "0c24ccfdcae3e1c2a9099243f861b32ae5a9b8faeb47c315f28a7083b189828d", "pace-test-third": "9e7b26944a5c55eba78bbacaab312d02bd95d3afc23a41e936394cd1ebc3f1df"}
GRID = np.linspace(0, .95, 20)                         # s: part of the spread of a pace that belongs to the day
KINDS = ("bell", "long tails", "days in a row", "uneven days", "very uneven")
RUNS = 2000


class Set:
    """All whales of a table, pairs and usual pace as in pace.py"""
    def __init__(self, name):
        data = (ADEON / f"{SETS[name]}.csv").read_bytes()
        if hashlib.sha256(data).hexdigest() != SHA[SETS[name]]:
            raise SystemExit(name + ": input digest differs")
        rows = list(csv.DictReader(data.decode().splitlines()))
        c = {k: np.array([float(r[k]) for r in rows]) for k in ("hour", "start", "end", "bearing", "pace", "steady", "snr", "noise")}
        by, p = {}, []
        for i, r in enumerate(rows):
            by.setdefault(r["recording"], []).append(i)
        for g in by.values():
            for x, i in enumerate(g):
                for j in g[:x]:
                    if min(c["end"][i], c["end"][j]) - max(c["start"][i], c["start"][j]) >= 120 and abs((c["bearing"][i] - c["bearing"][j] + 180) % 360 - 180) >= 12:
                        p.append((i, j))
        self.p, self.y = np.array(p), np.log(c["pace"])
        day = [r["station_day"] for r in rows]
        self.units, self.u = np.unique([r["recording"].split(".")[0] + d[:3] + " " + d for r, d in zip(rows, day)], return_inverse=True)
        self.s = np.unique([x.split()[0] for x in self.units], return_inverse=True)[1]
        self.near = np.isin(np.arange(len(rows)), self.p)                                   # whales with company set the usual pace
        n = np.bincount(self.u, self.near)
        has = n > 0
        self.U = np.eye(len(n))[self.u] * self.near[:, None] / np.maximum(n, 1)             # whales -> mean of a day
        self.S = np.eye(self.s.max() + 1)[self.s] * has[:, None]
        self.S = self.S / np.maximum(self.S.sum(0), 1)                                      # days -> mean of a season
        self.days, d = np.unique([day[i] for i, _ in p], return_inverse=True)
        self.D = np.eye(len(self.days))[d] / np.bincount(d)
        X = np.c_[np.ones(len(rows)), c["noise"], c["snr"], c["steady"] / (c["end"] - c["start"] + 60) * c["pace"], np.sin(np.pi * c["hour"] / 12), np.cos(np.pi * c["hour"] / 12)]
        self.Q = np.linalg.qr((X - np.r_[0, X[:, 1:].mean(0)]) / np.r_[1, X[:, 1:].std(0)])[0]
        self.noise = np.bincount(self.u, c["noise"]) / np.bincount(self.u)                  # mean noise of a day
        when = lambda x: dt.date(int(x[-8:-4]), int(x[-4:-2]), int(x[-2:]))
        order = sorted(range(len(self.units)), key=lambda i: (self.s[i], when(self.units[i])))
        self.run, k = np.zeros(len(order), int), 0
        for i, j in zip(order, order[1:]):
            k += not (self.s[i] == self.s[j] and (when(self.units[j]) - when(self.units[i])).days <= 2)
            self.run[j] = k
        self.spread = self.y[self.near].std()
        self.usual = ((self.y @ self.U) @ self.S)[self.s[self.u]]                           # the real usual pace of each season stays in the worlds

    def left(self, y):
        return y - (y @ self.Q) @ self.Q.T

    def parts(self, y):
        z = np.clip(y - ((y @ self.U) @ self.S)[:, self.s[self.u]], -.5, .5)
        a, b = z[:, self.p[:, 0]], z[:, self.p[:, 1]]
        return (a * b) @ self.D, ((a * a + b * b) / 2) @ self.D

    def score(self, y):
        n, m = self.parts(y)
        return n.sum(1) / m.sum(1)

    def width(self, y, draws=1000):
        n, m = self.parts(y)
        k = np.random.default_rng(0).multinomial(n.shape[1], np.full(n.shape[1], 1 / n.shape[1]), size=draws)
        lo, hi = np.percentile((n @ k.T) / (m @ k.T), [2.5, 97.5], axis=1)
        return hi - lo

    def world(self, s, kind, seed, runs=RUNS):
        rng = np.random.default_rng(seed)
        draw = (lambda *z: rng.standard_t(5, z) / np.sqrt(5 / 3)) if kind == "long tails" else (lambda *z: rng.normal(size=z))
        day, whale = draw(runs, len(self.units)), draw(runs, len(self.y))
        if kind == "days in a row":
            day = np.sqrt(.5) * day + np.sqrt(.5) * rng.normal(size=(runs, self.run.max() + 1))[:, self.run]
        if kind == "noise makes it":                   # the part of the day is the mean noise of that day and nothing else
            day = np.tile((self.noise - self.noise.mean()) / self.noise.std(), (runs, 1))
        if kind in ("uneven days", "very uneven"):
            e = np.exp((.5 if kind == "uneven days" else .8) * rng.normal(size=(runs, len(self.units))))
            e /= np.sqrt((e ** 2).mean(1))[:, None]
            day, whale = day * e, whale * e[:, self.u]
        return self.usual + self.spread * (np.sqrt(s) * day[:, self.u] + np.sqrt(1 - s) * whale)


def job(a):
    name, kind, s = a
    x = Set(name)
    y = x.world(s, kind, [6, (*KINDS, "noise makes it").index(kind)])
    wide = np.mean(x.width(y) >= x.width(x.y[None], 4000)[0]) if s in (GRID[0], GRID[6], GRID[12]) else 0
    return x.score(y), x.score(x.left(y)), wide


def main():
    jobs = [(n, k, s) for n in SETS for k in KINDS for s in GRID] + [(n, "noise makes it", s) for n in SETS for s in GRID]
    with ProcessPoolExecutor(8) as ex:
        res = dict(zip(jobs, ex.map(job, jobs, chunksize=2)))
    for name in SETS:
        x = Set(name)
        raw, out = x.score(x.y[None])[0], x.score(x.left(x.y[None]))[0]
        print(f"{name}: {len(x.y)} whales, {len(x.p)} pairs, {len(x.days)} station-days. Score {raw:+.3f}, with noise, loudness, gaps and clock taken out {out:+.3f}")
        lows, highs, falls = [], [], []
        for kind in (*KINDS, "noise makes it"):
            r = [res[name, kind, s] for s in GRID]
            wide = max(v[2] for v in r)
            if "--score" not in sys.argv:
                print(f"    {kind:15s}range as wide as the real one in at most {100 * wide:4.1f}%. " + "; ".join(
                    f"s {GRID[i]:.1f}: {np.median(r[i][0]):+.2f}, taken out {np.median(r[i][1]):+.2f}" for i in (0, 6, 12)))
                continue
            mid = np.interp(raw, [np.median(v[0]) for v in r], GRID)
            i = int(round(mid / .05))                  # worlds with the s that fits the score before anything is taken out
            near = abs(r[i][0] - raw) < .1             # and that score like the real whales
            fall = np.mean((r[i][0] - r[i][1])[near] >= raw - out)
            q = np.array([np.percentile(v[1], [2.5, 50, 97.5]) for v in r])
            lo, best, hi = (np.interp(out, q[:, k], GRID, left=0, right=1) for k in (2, 1, 0))
            counts = kind in KINDS and wide >= .10
            if counts:
                lows, highs, falls = lows + [lo], highs + [hi], falls + [fall]
            print(f"    {kind:15s}s {GRID[i]:.2f}, {near.sum()} worlds: middle fall {np.median((r[i][0] - r[i][1])[near]):+.2f}, as large as the real {raw - out:+.2f} or larger in {100 * fall:5.1f}%. "
                  f"Likeness left: {best:.2f}, allowed {lo:.2f} to {hi:.2f}" + ("" if counts else "   does not count"))
        if lows:
            print(f"    ALL KINDS THAT COUNT: fall as large in {100 * min(falls):.1f} to {100 * max(falls):.1f}%, likeness left {min(lows):.2f} to {max(highs):.2f}")


if __name__ == "__main__":
    main()
