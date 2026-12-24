#!/usr/bin/env python3
"""How alike must the paces of whales of one day be to give the scores of T-1978, when few days set the usual pace? Plan: plan.md. Needs numpy.

python3 -I days.py --check   the published scores again, made-up whales. No new range
python3 -I days.py --score"""
import csv, datetime as dt, hashlib, os, pathlib, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from concurrent.futures import ProcessPoolExecutor
import numpy as np

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
SETS = {"first set, 2018-2020": ["pace-development"], "test 1, Blake Escarpment": ["pace-test-ble"], "test 2, Hatteras and Jacksonville": ["pace-test-other"],
        "test 3, Savannah and Wilmington": ["pace-test-third"], "the three tests together": ["pace-test-ble", "pace-test-other", "pace-test-third"]}
SHA = {"pace-development": "00a2de9948705a4ca13ad5f31052a92c5a5f249bf15dcc25e8eda5eeb907c4dc",
       "pace-test-ble": "fc550f7566ae106ec0d0d24c7c47675bb158f5bcd7dd79b42df327b7839e2dc7",
       "pace-test-other": "0c24ccfdcae3e1c2a9099243f861b32ae5a9b8faeb47c315f28a7083b189828d",
       "pace-test-third": "9e7b26944a5c55eba78bbacaab312d02bd95d3afc23a41e936394cd1ebc3f1df"}
GRID = np.linspace(0, .95, 20)                         # s: part of the spread of a pace that belongs to the day
KINDS = ("bell", "long tails", "days in a row", "uneven days", "very uneven")
RUNS = 4000
FITS = .10                                             # a kind counts for a set if this share of its worlds has a drawn range as wide as the real one


class Set:
    """Pairs, seasons and days as in pace.py"""
    def __init__(self, name):
        rows = []
        for n in SETS[name]:
            data = (ADEON / f"{n}.csv").read_bytes()
            if hashlib.sha256(data).hexdigest() != SHA[n]:
                raise SystemExit(n + ": input digest differs")
            rows += csv.DictReader(data.decode().splitlines())
        by, p = {}, []
        for i, r in enumerate(rows):
            by.setdefault(r["recording"], []).append(i)
        v = lambda i, k: float(rows[i][k])
        for g in by.values():
            for x, i in enumerate(g):
                for j in g[:x]:
                    apart = abs((v(i, "bearing") - v(j, "bearing") + 180) % 360 - 180)
                    if min(v(i, "end"), v(j, "end")) - max(v(i, "start"), v(j, "start")) >= 120 and apart >= 12:
                        p.append((i, j))
        used = sorted({i for q in p for i in q})       # whales with company
        at = {i: k for k, i in enumerate(used)}
        self.p = np.array([(at[i], at[j]) for i, j in p])
        self.y = np.log([v(i, "pace") for i in used])
        day = [rows[i]["station_day"] for i in used]
        season = [rows[i]["recording"].split(".")[0] + rows[i]["station_day"][:3] for i in used]
        # one unit is a day of one season; the score joins them by station-day, as published
        unit = [a + " " + b for a, b in zip(season, day)]
        self.units, self.u = np.unique(unit, return_inverse=True)
        self.s = np.unique([x.split()[0] for x in self.units], return_inverse=True)[1]
        self.days, self.d = np.unique([day[i] for i, _ in self.p], return_inverse=True)
        self.U = np.eye(len(self.units))[self.u] / np.bincount(self.u)                    # whales -> mean of a day
        self.S = (np.eye(self.s.max() + 1)[self.s] / np.bincount(self.s))                 # days -> mean of a season
        self.D = np.eye(len(self.days))[self.d] / np.bincount(self.d)                     # pairs -> mean of a day
        when = lambda x: dt.date(int(x[-8:-4]), int(x[-4:-2]), int(x[-2:]))
        order = sorted(range(len(self.units)), key=lambda i: (self.s[i], when(self.units[i])))
        self.run, k = np.zeros(len(order), int), 0
        for i, j in zip(order, order[1:]):
            k += not (self.s[i] == self.s[j] and (when(self.units[j]) - when(self.units[i])).days <= 2)
            self.run[j] = k

    def parts(self, y):
        """worlds x whales in, for each day the mean product and the mean square"""
        z = y - ((y @ self.U) @ self.S)[:, self.s[self.u]]
        z = np.clip(z, -.5, .5)
        a, b = z[:, self.p[:, 0]], z[:, self.p[:, 1]]
        return (a * b) @ self.D, ((a * a + b * b) / 2) @ self.D

    def drawn(self, n, m, draws=1000, seed=0):
        k = np.random.default_rng(seed).multinomial(n.shape[1], np.full(n.shape[1], 1 / n.shape[1]), size=draws)
        return np.percentile((n @ k.T) / (m @ k.T), [2.5, 97.5], axis=1)

    def world(self, s, kind, seed, runs=RUNS):
        """Pace = part of the day + part of the whale, with the spread of the real paces of the set"""
        rng = np.random.default_rng(seed)
        draw = (lambda *z: rng.standard_t(5, z) / np.sqrt(5 / 3)) if kind == "long tails" else (lambda *z: rng.normal(size=z))
        day, whale = draw(runs, len(self.units)), draw(runs, len(self.y))
        if kind == "days in a row":
            day = np.sqrt(.5) * day + np.sqrt(.5) * rng.normal(size=(runs, self.run.max() + 1))[:, self.run]
        if kind in ("uneven days", "very uneven"):     # on some days whales differ more, from each other and from the usual pace
            e = np.exp((.5 if kind == "uneven days" else .8) * rng.normal(size=(runs, len(self.units))))
            e /= np.sqrt((e ** 2).mean(1))[:, None]
            day, whale = day * e, whale * e[:, self.u]
        return self.y.std() * (np.sqrt(s) * day[:, self.u] + np.sqrt(1 - s) * whale)


def job(a):
    """For one set, one kind and one s: scores of made-up whales, and how often the published kind of range holds s or clears 0"""
    name, kind, s = a
    x = Set(name)
    n, m = x.parts(x.world(s, kind, [5, KINDS.index(kind)]))
    v = n.sum(1) / m.sum(1)
    lo, hi = x.drawn(n, m)
    a, b = x.drawn(*x.parts(x.y[None]), 4000)
    return np.percentile(v, [2.5, 50, 97.5]), np.mean((lo <= s) & (hi >= s)), np.mean(lo > 0), np.mean(hi < s), np.mean(hi - lo >= b[0] - a[0])


def worlds(names):
    jobs = [(n, k, s) for n in names for k in KINDS for s in GRID]
    with ProcessPoolExecutor(8) as ex:
        return dict(zip(jobs, ex.map(job, jobs, chunksize=2)))


def allowed(res, name, kind, seen):
    """All s for which the score seen lies in the middle 95% of the made-up scores, ends read off a straight line between the steps"""
    q = np.array([res[name, kind, s][0] for s in GRID])
    low = np.interp(seen, q[:, 2], GRID, left=0, right=1)              # smallest s whose upper end reaches the score
    high = np.interp(seen, q[:, 0], GRID, left=0, right=1)
    return low, np.interp(seen, q[:, 1], GRID, left=0, right=1), high


def main():
    res = worlds(SETS)
    for name in SETS:
        x = Set(name)
        n, m = x.parts(x.y[None])
        a, b = x.drawn(n, m, 4000)
        seen = n.sum() / m.sum()
        print(f"{name}: {len(x.p)} pairs, {len(x.days)} station-days, {len(x.units)} days in {x.s.max() + 1} seasons of {np.bincount(x.s).min()} to {np.bincount(x.s).max()} days. Score {seen:+.3f} ({a[0]:+.3f} to {b[0]:+.3f})")
        rows = []
        for kind in KINDS:
            wide = max(res[name, kind, GRID[k]][4] for k in (0, 6, 12))
            if "--score" in sys.argv:
                lo, mid, hi = allowed(res, name, kind, seen)
                rows += [(lo, hi)] if wide >= FITS else []
                print(f"    {kind:14s} s that gives this score: {mid:.2f}, allowed {lo:.2f} to {hi:.2f}" + ("" if wide >= FITS else "   does not count, its ranges are too narrow"))
            else:
                print(f"    {kind:14s} a drawn range as wide as the real one in at most {100 * wide:.1f}% of worlds" + ("" if wide >= FITS else ". DOES NOT COUNT"))
                for s in (0, GRID[6], GRID[12]):
                    q, hold, clear, under, _ = res[name, kind, s]
                    print(f"        true s {s:.1f}: middle score {q[1]:+.2f} (95% {q[0]:+.2f} to {q[2]:+.2f}). Drawn range holds s in {100 * hold:5.1f}%, all below s {100 * under:5.1f}%, starts above 0 {100 * clear:5.1f}%")
        if "--score" in sys.argv:
            print("    ALLOWED BY ANY KIND THAT COUNTS: " + (f"{min(r[0] for r in rows):.2f} to {max(r[1] for r in rows):.2f}" if rows else "no kind describes these days, no range"))


if __name__ == "__main__":
    main()
