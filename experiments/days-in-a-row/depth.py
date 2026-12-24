#!/usr/bin/env python3
"""Do hunting whales share a depth when every day counts alike? Plan: plan.md. Needs numpy.

python3 -I depth.py --check   coverage, replay of the published numbers, made-up seasons. No new score
python3 -I depth.py --score"""
import csv, hashlib, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
FLOOR = dict(ble=868., sav=790., wil=460., chb=401.)
SEASONS = {"2017-2018": ("season-minutes", "season-pairs"), "2018-2019": ("first-minutes", "first-pairs"), "2019-2020": ("vertical-minutes", "heading-pairs")}
SHA = {
    "season-minutes": "c3492c8f3610004604cc1155e1c5f10f5e621cc0d1e376d9d884de3857884b70", "season-pairs": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
    "first-minutes": "192657f7e3693d977810f49cb6985cf687a34cd9f358475457be0748798c7d1c", "first-pairs": "f120926c4910ca3a6c1fd0a9ae0e0043d95af3be51bea410cd0b11941f4f03eb",
    "vertical-minutes": "329478cc4f76296885aff414c4cf6d55b6eb172a6563cec455a87f876c177d93", "heading-pairs": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d"}
HEAVY = ("ble20180910", "ble20200615")                 # named on earlier pages as carrying most of the likeness
NEAR, LEAST = .10, 5                                   # strangers: range within 10%, at least 5 whale-minutes each, as in same_range.py


def table(name):
    path = ADEON / f"{name}.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[name]:
        raise ValueError(name + ": input digest differs")
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def repair(depth, far, floor):
    """The published depth took the horizontal range for the straight path (#2272). Get the extra path of the echo back from it,
    then the depth in closed form: all points with one extra path lie on a hyperbola. Where none fits, the published depth stays."""
    half = (-far + np.sqrt(far ** 2 + 4 * floor * depth)) / 2
    with np.errstate(all="ignore"):
        d = half * np.sqrt(1 + far ** 2 / (floor ** 2 - half ** 2))
    return np.where(half < floor, d, depth)


class Season:
    def __init__(self, name, fixed=True):
        minutes, pairs = (table(x) for x in SEASONS[name])
        track, self.t, self.m, depth = {}, [], [], []
        self.day, self.far = [], []
        for r in minutes:
            k = r["recording"], int(r["whale"])
            if k not in track:
                track[k] = len(track)
                self.day.append(r["station_day"]), self.far.append(float(r["range"]))
            self.t.append(track[k]), self.m.append(int(r["minute"])), depth.append(float(r["depth"]))
        self.t, self.m, depth = np.array(self.t), np.array(self.m), np.array(depth)
        self.day, self.far = np.array(self.day), np.array(self.far)
        self.site = np.array([d[:3] for d in self.day])
        self.rec = np.unique([k[0] for k in track], return_inverse=True)[1]
        if fixed:
            depth = repair(depth, self.far[self.t], np.array([FLOOR[s] for s in self.site])[self.t])
        self.z = self.standard(depth)
        at = [{} for _ in track]
        for i, (t, m) in enumerate(zip(self.t, self.m)):
            at[t][m] = i
        a, b, self.pairs = [], [], sorted({(r["recording"], *sorted((int(r["whale_a"]), int(r["whale_b"])))) for r in pairs})
        for rec, i, j in self.pairs:
            if (rec, i) in track and (rec, j) in track:
                x, y = at[track[rec, i]], at[track[rec, j]]
                for m in sorted(x.keys() & y.keys()):
                    a.append(x[m]), b.append(y[m])
        self.a, self.b = np.array(a), np.array(b)
        self.near = (self.site[:, None] == self.site) & (abs(np.log(self.far[:, None] / self.far)) < NEAR)
        self.days, self.d = np.unique(self.day, return_inverse=True)
        hot = np.eye(len(self.days))[self.d]
        self.count = self.near @ (np.bincount(self.t, minlength=len(track))[:, None] * hot)
        self.hot = hot

    def standard(self, depth):
        z, s = np.empty(len(depth)), self.site[self.t]
        for x in set(s):
            z[s == x] = (depth[s == x] - depth[s == x].mean()) / depth[s == x].std()
        return z

    def score(self, z):
        """Per station-day: name, pair-minutes, likeness of real pairs, of strangers"""
        total = self.near @ (np.bincount(self.t, z, minlength=len(self.day))[:, None] * self.hot)
        ta, tb = self.t[self.a], self.t[self.b]
        q = self.d[ta]
        sa, sb, na, nb = total[ta].copy(), total[tb].copy(), self.count[ta].copy(), self.count[tb].copy()
        for x in (sa, sb, na, nb):
            x[np.arange(len(q)), q] = 0
        n = na.sum(1) * nb.sum(1) - (na * nb).sum(1)
        ok = (np.minimum(na.sum(1), nb.sum(1)) >= LEAST) & (n > 0)
        other = (sa.sum(1) * sb.sum(1) - (sa * sb).sum(1))[ok] / n[ok]
        real, q = (z[self.a] * z[self.b])[ok], q[ok]
        k = np.bincount(q, minlength=len(self.days))
        with np.errstate(all="ignore"):
            out = np.c_[k, np.bincount(q, real, len(k)) / k, np.bincount(q, other, len(k)) / k]
        return [(d, *v) for d, v in zip(self.days, out) if v[0]]

    def world(self, rng, r):
        """Every track gets the depths of a track of another day at the same range. A share r of the variance belongs to the recording."""
        z = np.empty(len(self.z))
        if not hasattr(self, "rows"):
            self.rows = [np.flatnonzero(self.t == t) for t in range(len(self.day))]
            self.give = [np.flatnonzero(self.near[t] & (self.day != self.day[t])) for t in range(len(self.day))]
        for t, rows in enumerate(self.rows):
            give = self.give[t]
            from_ = self.rows[rng.choice(give)] if len(give) else rows
            z[rows] = self.z[np.resize(from_, len(rows))]
        g = rng.normal(size=self.rec.max() + 1)[self.rec][self.t]
        return self.standard(np.sqrt(r) * g + np.sqrt(1 - r) * z)


def summary(days, seed=0, draws=10_000, alike=True, column=None):
    n, real, other = np.array([x[1:] for x in days], float).T
    v = {None: real - other, "real": real, "strangers": other}[column]
    w = np.ones(len(v)) if alike else n
    k = np.random.default_rng(seed).integers(len(v), size=(draws, len(v)))
    return np.average(v, weights=w), *np.percentile((v[k] * w[k]).sum(1) / w[k].sum(1), [2.5, 97.5])


def line(label, days, **kw):
    if len(days) < 3:
        return print(f"  {label:44s}{len(days)} days, no interval")
    print(f"  {label:44s}{int(sum(x[1] for x in days)):5d} minutes {len(days):3d} days  {{:+.3f}} ({{:+.3f}} to {{:+.3f}})".format(*summary(days, **kw)))


def worlds(job):
    r, seed, runs = job
    rng, seasons = np.random.default_rng(seed), [Season(s) for s in SEASONS]
    hit = np.zeros(6, int)
    size = []
    for _ in range(runs):
        parts = [s.score(s.world(rng, r)) for s in seasons]
        every = sum(parts, [])
        v = summary(every, draws=1000)
        size.append(v[0])
        few = [x for x in every if x[0] not in HEAVY]
        hit += [v[1] > 0, summary(few, draws=1000)[1] > 0, summary(every, draws=1000, alike=False)[1] > 0, *(summary(p, draws=1000)[1] > 0 for p in parts)]
    return hit, size


def main():
    if "--score" in sys.argv:
        parts = {s: Season(s).score(Season(s).z) for s in SEASONS}
        every = sum(parts.values(), [])
        print("Real pairs less strangers at the same range, every day alike, depths repaired")
        line("PRIMARY all three seasons", every)
        line("  without 10 Sept 2018 and 15 June 2020", [x for x in every if x[0] not in HEAVY])
        for s, p in parts.items():
            line("  " + s, p)
        line("  days with 10 pair-minutes or more", [x for x in every if x[1] >= 10])
        line("  Blake Escarpment alone", [x for x in every if x[0][:3] == "ble"])
        print("Beside it")
        for c in ("real", "strangers"):
            line(f"  {c}, every day alike", every, column=c)
        line("  every pair-minute alike", every, alike=False)
        for s, p in parts.items():
            line(f"    {s}", p, alike=False)
        v = np.array([x[2] - x[3] for x in every])
        print(f"  days above 0: {(v > 0).sum()} of {len(v)}, middle day {np.median(v):+.3f}")
        old = sum([Season(s, False).score(Season(s, False).z) for s in SEASONS], [])
        line("  primary, tables as published", old)
        return
    print("Published values again: tables as published, every pair-minute alike, real less strangers")
    for s in SEASONS:
        x = Season(s, False)
        p = x.score(x.z)
        line(s, p, alike=False)
        print(f"    pairs {len(x.pairs)}, pair-minutes {len(x.a)}, with strangers {int(sum(q[1] for q in p))}; days with 10 or more {sum(q[1] >= 10 for q in p)}")
    print("Made-up seasons, 200 each: how often the lower end lies above 0")
    print("  share   mean     primary  no heavy days  minutes alike  2017-2018  2018-2019  2019-2020")
    shares = (0, .1, .2, .3, .4)
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(worlds, [(r, 100 * i + j, 25) for i, r in enumerate(shares) for j in range(8)]))
    for i, r in enumerate(shares):
        part = res[8 * i:8 * i + 8]
        print(f"  {r:.1f}   {np.mean([p[1] for p in part]):+.3f}   ", "  ".join(f"{h:9d}" for h in sum(p[0] for p in part)))


if __name__ == "__main__":
    main()
