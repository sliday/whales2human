#!/usr/bin/env python3
"""Do whales of the first ADEON season (2017-2018) hunt side by side? Plan: plan.md. Own code, from the committed tables.

python3 -I rank.py --check   the published season 2019-2020, false alarms, and what 8 kHz may cost. No score of 2017-2018
python3 -I rank.py --score   the season 2017-2018
Needs NumPy."""
import collections, csv, datetime as dt, hashlib, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
FLOOR = dict(ble=868., sav=790., wil=460., chb=401.)      # depth of the recorder, m
SHA = {"heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f", "heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d", "season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8", "season-pairs.csv": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0"}
WAYS = ("everyone in the recording", "other recordings only")


def table(name):
    raw = (ADEON / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        sys.exit(name + ": checksum mismatch")
    return csv.DictReader(raw.decode().splitlines())


def load(which, per_minute):
    """Recordings with, for each whale, rows of minute, speed, error, bearing, horizontal range."""
    out = collections.OrderedDict()
    for r in table(which + "-windows.csv"):
        stamp = dt.datetime.strptime(r["recording"].split(".")[-2][:15], "%Y%m%dT%H%M%S")
        f = out.setdefault(r["recording"], dict(day=r["station_day"], site=r["station_day"][:3], pairs=[],
                           hour=(stamp - dt.datetime(2017, 1, 1)).total_seconds() / 3600, w=collections.defaultdict(list)))
        # the table took the height out of a range that was horizontal already (#2272), so put it back
        rng = np.hypot(float(r["range"]), FLOOR[f["site"]] - float(r["depth"]))
        f["w"][int(r["whale"])].append((int(r["window"]) // per_minute, float(r["speed"]), float(r["error"]), float(r["bearing"]), rng))
    for r in table(which + "-pairs.csv"):
        if r["recording"] in out:
            out[r["recording"]]["pairs"].append((int(r["whale_a"]), int(r["whale_b"])))
    files = list(out.values())
    for f in files:
        f["w"] = {k: np.array(v) for k, v in f["w"].items()}
    return files


def velocity(whales):
    """One velocity from sideways speeds. Each whale counts once, no movement counts as one more."""
    m, b = np.eye(2), np.zeros(2)
    for v in whales:
        q, w = np.c_[-np.sin(v[:, 3]), np.cos(v[:, 3])], 1 / (v[:, 2] ** 2 + .49)
        m, b = m + (q * w[:, None]).T @ q / len(v), b + (q * (w * v[:, 1])[:, None]).sum(0) / len(v)
    return complex(*np.linalg.solve(m, b))


def pair_minutes(files, way):
    """day, site, course, place of both whales (complex, m) for each pair and minute"""
    out = []
    for n, f in enumerate(files):
        if way == WAYS[0]:
            use, least = [v for v in f["w"].values() if len(v) >= 2], 1
        else:
            use, least = [v for m, g in enumerate(files) if m != n and g["site"] == f["site"] and abs(g["hour"] - f["hour"]) <= 1.5
                          for v in g["w"].values() if len(v) >= 2], 2
        if len(use) < least:
            continue
        c = velocity(use)
        spot = {(k, int(t)): np.median(v[v[:, 0] == t, 4]) * np.exp(1j * np.median(v[v[:, 0] == t, 3]))
                for k, v in f["w"].items() for t in set(v[:, 0])}
        for a, b in f["pairs"]:
            for t in sorted({t for k, t in spot if k == a} & {t for k, t in spot if k == b}):
                p, q = spot[a, t], spot[b, t]
                if max(abs(p), abs(q)) <= 2500:
                    out.append((f["day"], f["site"], c, p, q))
    return (np.array([r[0] for r in out]), np.array([r[1] for r in out]), *(np.array([r[i] for r in out]) for i in (2, 3, 4)))


def strangers(day, site, w, z):
    """Expected score of each whale with whales of other days at the site, all turned to their own group's course."""
    met = np.full(len(w), np.nan)
    for i in range(len(w)):
        m = (day != day[i]) & (site == site[i])
        if m.any():
            met[i] = np.mean([w[m] @ np.cos(2 * np.angle(z[i, s] - z[m, t])) / w[m].sum() for s in (0, 1) for t in (0, 1)])
    return met


def interval(day, num, den, rng, reps=4000):
    u, i = np.unique(day, return_inverse=True)
    n, d = np.bincount(i, num), np.bincount(i, den)
    k = rng.integers(len(u), size=(reps, len(u)))
    return num.sum() / den.sum(), *np.percentile(n[k].sum(1) / d[k].sum(1), [2.5, 97.5])


def measure(rows):
    day, site, c, p, q = rows
    w, z = abs(c) ** 2, np.c_[p, q] * np.exp(-1j * np.angle(c))[:, None]
    real, met = np.cos(2 * np.angle(z[:, 0] - z[:, 1])), strangers(day, site, w, z)
    g = np.isfinite(met)
    return day[g], site[g], w[g], real[g], met[g], z[g]


def show(files):
    for way in WAYS:
        day, site, w, real, met, _ = measure(pair_minutes(files, way))
        rng, gap = np.random.default_rng(0), real - met
        print(f"{way}: {len(day)} pair-minutes, {len(set(day))} station-days")
        f = lambda t: f"{t[0]:+.3f} ({t[1]:+.3f} to {t[2]:+.3f})"
        print("   real", f(interval(day, w * real, w, rng)), "| strangers", f(interval(day, w * met, w, rng)))
        print("   REAL LESS STRANGERS", f(interval(day, w * gap, w, rng)))
        days = np.unique(day)
        load_ = np.array([w[day == d].sum() for d in days])
        for n in (1, 3):
            m = ~np.isin(day, days[np.argsort(-load_)[:n]])
            print(f"   without the {n} heaviest (their weight {1 - w[m].sum() / w.sum():.0%})", f(interval(day[m], (w * gap)[m], w[m], rng)))
        each = np.array([(w * gap)[day == d].sum() / w[day == d].sum() for d in days if (day == d).sum() >= 3])
        k = rng.integers(len(each), size=(4000, len(each)))
        print(f"   every day alike ({len(each)} with 3 or more) {each.mean():+.3f} "
              f"({np.percentile(each[k].mean(1), 2.5):+.3f} to {np.percentile(each[k].mean(1), 97.5):+.3f}), {(each < 0).sum()} below 0")
        for s in sorted(set(site)):
            m = site == s
            print(f"   {s}: {m.sum()} pair-minutes, {len(set(day[m]))} days", f(interval(day[m], (w * gap)[m], w[m], rng)) if len(set(day[m])) > 2 else "too few days")


def false_alarms(files, way, runs=400):
    """Each day's second whales are taken from one other day. How often does the interval lie below 0?"""
    day, site, w, _, _, z = measure(pair_minutes(files, way))
    rng, hit, values = np.random.default_rng(1), 0, []
    met = strangers(day, site, w, z)
    for _ in range(runs):
        fake = np.empty(len(w))
        for d in sorted(set(day)):
            i = np.flatnonzero(day == d)
            far = sorted({e for e in day[site == site[i[0]]]} - {d})
            j = np.flatnonzero(day == rng.choice(far, p=(lambda x: x / x.sum())(np.array([w[day == e].sum() for e in far]))))
            j = rng.choice(j, len(i), p=w[j] / w[j].sum())
            fake[i] = np.cos(2 * np.angle(z[i, rng.integers(0, 2, len(i))] - z[j, rng.integers(0, 2, len(i))]))
        v, _, hi = interval(day, w * (fake - met), w, rng, 500)
        hit += hi < 0
        values.append(v)
    return (f"   {way}: interval wholly below 0 in {hit}/{runs} runs without a rank, mean {np.mean(values):+.3f}, sd {np.std(values):.3f}")


def blur(files, noise, far, rng):
    """Worse speeds (m/s) and ranges (share, one error per whale)"""
    return [dict(f, w={k: np.c_[v[:, 0], v[:, 1] + rng.normal(0, noise, len(v)), v[:, 2:4], v[:, 4] * np.exp(rng.normal(0, far))]
                       for k, v in f["w"].items()}) for f in files]


def worse(job):
    r, far = job
    old, rng, s = load("heading", 2), np.random.default_rng([2, int(100 * r), int(100 * far)]), []
    v = np.concatenate([x[:, 1] for f in old for x in f["w"].values()])
    for _ in range(100):
        _, _, c, p, q = pair_minutes(blur(old, v.std() * np.sqrt(1 / r ** 2 - 1), far, rng), WAYS[0])
        s.append((abs(c) ** 2 * np.cos(2 * (np.angle(p - q) - np.angle(c)))).sum() / (abs(c) ** 2).sum())
    return f"   speeds agree at {r:.2f}, range error {far:.0%}: {np.mean(s):+.3f} (sd {np.std(s):.3f})"


def main():
    if "--score" in sys.argv:
        return show(load("season", 1))
    old, new = load("heading", 2), load("season", 1)
    with ProcessPoolExecutor(6) as ex:
        alarms = [ex.submit(false_alarms, new, way) for way in WAYS]
        jobs = ex.map(worse, [(r, far) for r in (1, .65, .5) for far in (0, .15, .3)])
        print("Published season 2019-2020, rebuilt")
        show(old)
        print("Coverage of 2017-2018, no score")
        for way in WAYS:
            r = pair_minutes(new, way)
            print(f"   {way}: {len(r[0])} pair-minutes, {len(set(r[0]))} station-days, median speed of the course {np.median(abs(r[2])):.2f} m/s")
        print("False alarms at the places of 2017-2018")
        for x in alarms:
            print(x.result())
        print("2019-2020 made worse, real pairs, everyone in the recording (mean and sd of 100)")
        print("\n".join(jobs))


if __name__ == "__main__":
    main()
