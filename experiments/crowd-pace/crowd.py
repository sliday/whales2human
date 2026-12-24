"""Do sperm whales click faster when more of them hunt around? See plan.md.

    python3 crowd.py atlantic PACES      PACES: folder of daylight.py (#2273). Writes atlantic.csv.gz, one row for each whale
    python3 crowd.py supply              numbers of whales by company, no pace
    python3 crowd.py development         the first files of 2018, with which the question was shaped
    python3 crowd.py power
    python3 crowd.py score               the planned tests and the readings without a vote"""
import csv
import gzip
import sys
import warnings
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gulf-pace"))
from pace import Gulf  # noqa: E402

GULF = HERE.parent / "gulf-pace"
NEW = "rest2018", "canyon2019", "slope2019"
REGIONS = {"2022": "Northeast Channel", "Northeast Channel 2023 to 2025": "Northeast Channel", "Inside the Gulf of Maine": "Inside the Gulf of Maine", "Off Virginia to Florida": "Off Virginia to Florida"}
NEAR = 1800.0                                             # s: heard within half an hour of the whale


def atlantic(paces):
    sys.path.insert(0, paces)
    from daylight import load
    with gzip.GzipFile(HERE / "atlantic.csv.gz", "wb", mtime=0) as z:
        z.write(b"region,recorder,day,recording,interval\n")
        for g, region in REGIONS.items():
            d = load(g)
            for u, day, rec, p in zip(d["unit"], d["day"], d["rec"], d["pace"]):
                z.write(f"{region},{u},{day.split()[-1]},{rec},{np.exp(p):.4f}\n".encode())


def gulf(sites):
    """log interval, others within half an hour, others heard at the same time, angle to the nearest of them, array, day"""
    G = Gulf(GULF, sites)
    angle = np.array([float(r["sine"]) for s in sites for r in csv.DictReader(open(GULF / f"whales-{s}.csv"))])
    k, o = np.flatnonzero(G.good), []
    for i in k:
        j = k[(G.site[k] == G.site[i]) & (k != i)]
        a = (G.first[j] < G.last[i]) & (G.last[j] > G.first[i])
        o.append((np.median(G.p[i]), ((G.first[j] < G.last[i] + NEAR) & (G.last[j] > G.first[i] - NEAR)).sum(), a.sum(), abs(angle[j[a]] - angle[i]).min() if a.any() else 9.0, G.site[i], G.day[i]))
    return G, k, *np.array(o).T


def slope(y, n, unit, day, level=95.0, reps=4000):
    """change of the interval (%) for each doubling of the whales heard, within a recorder, whole days drawn"""
    x, u = np.log2(1 + n), np.unique(unit, return_inverse=True)[1]
    c = np.bincount(u)
    x, y = x - (np.bincount(u, x) / c)[u], y - (np.bincount(u, y) / c)[u]
    d = np.unique(day, return_inverse=True)[1]
    m = d.max() + 1
    S = np.array([np.bincount(d, v, m) for v in (np.ones(len(y)), x, y, x * x, x * y)])
    f = lambda s: 100 * np.expm1((s[4] - s[1] * s[2] / s[0]) / (s[3] - s[1] ** 2 / s[0]))
    rng = np.random.default_rng(0)
    D = np.array([np.bincount(rng.integers(m, size=m), minlength=m) for _ in range(reps)], float)
    return f(S.sum(1)), *np.nanpercentile(f(S @ D.T), [50 - level / 2, 50 + level / 2]), len(y), m


def say(name, r):
    print(f"{name:52s} {r[0]:+.1f}% ({r[1]:+.1f} to {r[2]:+.1f}), {r[3]} whales, {r[4]} days")
    return r


def read_atlantic():
    R = list(csv.DictReader(gzip.open(HERE / "atlantic.csv.gz", "rt")))
    c = Counter((r["recorder"], r["recording"]) for r in R)
    return {g: tuple(np.array(v) for v in zip(*[(np.log(float(r["interval"])), c[r["recorder"], r["recording"]] - 1, r["recorder"], r["recorder"] + r["day"]) for r in R if r["region"] == g])) for g in dict.fromkeys(REGIONS.values())}


def readings(sites):
    _, _, y, n, once, apart, unit, day = gulf(sites)
    t = lambda m: slope(y[m], n[m], unit[m], day[m])
    r = say("MAIN  Gulf of Mexico, each doubling", t(y < 9)), say("CONTROL  whales with nobody else at the same time", t(once == 0))
    print("Without a vote")
    say("  no other whale within 0.08 in angle", t(apart >= 0.08))
    say("  others at the same time instead of half an hour", slope(y, once, unit, day))
    say("  intervals below 0.8 s", t(y < np.log(0.8)))
    say("  three others or more", t(n >= 3))
    for s in np.unique(unit):
        if len(np.unique(unit)) > 1:
            say(f"  {sites[int(s)]}", t(unit == s))
    d = np.unique(day)
    m = lambda v: np.array([v[day == q].mean() for q in d])
    c = [np.corrcoef(*(m(v)[k] for v in (np.log2(1 + n), y)))[0, 1] for k in [np.arange(len(d)), *np.random.default_rng(0).integers(len(d), size=(2000, len(d)))]]
    print(f"  every day once, correlation of its means {c[0]:+.2f} ({np.percentile(c[1:], 2.5):+.2f} to {np.percentile(c[1:], 97.5):+.2f})")
    for lo, hi in ((0, 0), (1, 2), (3, 5), (6, 10), (11, 999)):
        k = (n >= lo) & (n <= hi)
        if k.any():
            print(f"  {lo} to {hi} others: middle interval {np.exp(np.median(y[k])):.3f} s, {k.sum()} whales on {len(set(day[k]))} days")
    return r


def score():
    main, control = readings(NEW)
    print("  -> MAIN", "HELD" if main[2] < 0 and control[2] < 0 else "held, but the control does not" if main[2] < 0 else "not confirmed")
    for g, (y, n, unit, day) in read_atlantic().items():
        y, n = y.astype(float), n.astype(float)
        r = say(g, slope(y, n, unit, day, 98.33))
        print("  ->", "HELD" if r[2] < 0 else "THE OPPOSITE" if r[1] > 0 else "not confirmed")


def supply():
    _, _, _, n, once, apart, unit, day = gulf(NEW)
    print(f"Gulf of Mexico, new hours: {len(n)} whales on {len(set(day))} days, {(once == 0).sum()} with nobody else at the same time on {len(set(day[once == 0]))} days, others within half an hour {np.percentile(n, [10, 50, 90])}")
    for g, (_, n, unit, day) in read_atlantic().items():
        n = n.astype(int)
        print(f"{g}: {len(n)} whales on {len(set(day))} days, others in the recording {sorted(Counter(np.minimum(n, 7)).items())}".replace("np.int64", ""))


def power(reps=300):
    """interval of whole runs of whales given to other whales, then an effect planted"""
    _, _, y, n, once, _, unit, day = gulf(NEW)
    rng, x = np.random.default_rng(1), np.log2(1 + n)
    for e in (0.0, -0.01, -0.02, -0.03):
        h = np.zeros((reps, 2))
        for q in range(reps):
            z = np.roll(y, rng.integers(30, len(y) - 30)) + np.log1p(e) * x
            h[q] = [slope(z[m], n[m], unit[m], day[m], reps=300)[2] < 0 for m in (y < 9, once == 0)]
        print(f"planted {100 * e:+.0f}% for each doubling: all whales below 0 in {100 * h[:, 0].mean():.0f}%, both in {100 * h.all(1).mean():.0f}% of {reps} draws")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    what, *rest = sys.argv[1:]
    {"atlantic": atlantic, "supply": supply, "development": lambda: readings(["canyon2018"]), "power": power, "score": score}[what](*rest)
