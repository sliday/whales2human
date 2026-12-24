#!/usr/bin/env python3
"""Do neighbours go with a whale's next two minutes when every day counts alike? Plan: plan.md. Needs numpy.

python3 -I forecast.py --check            coverage, published numbers again, made-up outcomes. No new score
python3 -I forecast.py --score [FOLDER]   FOLDER: the corrected tables of #2272 in place of the published ones"""
import csv, hashlib, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
FILES = ("season-forecasts.csv", "later-forecasts.csv")
SHA = {"b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa", "700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b",
       "9a90e3dc78a134748a40a9ef3e5cd25016cc86c50685350acfd10a9b9d0f5b80", "a238a7747636e27d14cb66abcebf91c1c350020c5eae53505e62d53e1f5c1835"}
LEAST = 5                                              # forecasts a day needs for a vote
clip = lambda v: np.clip(v, -2.5, 2.5)                 # as in season_tables.py


def load(folder=ADEON):
    rows = []
    for name in FILES:
        data = (pathlib.Path(folder) / name).read_bytes()
        if hashlib.sha256(data).hexdigest() not in SHA:
            raise SystemExit(name + ": input digest differs")
        rows += csv.DictReader(data.decode().splitlines())
    c = lambda k: np.array([float(r[k]) for r in rows])
    names, day = np.unique([r["station_day"] for r in rows], return_inverse=True)
    near = clip(c("neighbours_x") * c("axis_x") + c("neighbours_y") * c("axis_y"))
    own, older = clip(np.c_[c("own_last"), c("own_mean")]), clip(c("older"))
    return names, day, {"own movement": own, "own and older course": np.c_[own, older]}, near, clip(c("next"))


def left(x, v):
    return v - x @ np.linalg.lstsq(x, v, rcond=None)[0]


def slope_parts(day, x, near, y):
    """Per day: mean product of what is left of the next and of the neighbours' movement, and mean square of the latter"""
    a, b, n = left(x, y), left(x, near), np.bincount(day)
    return np.bincount(day, a * b) / n, np.bincount(day, b * b) / n


def error_parts(day, x, near, y):
    """Per day: mean squared error taken away by the neighbours and mean squared error without them, fit on all other days"""
    out = []
    for a in (x, np.c_[x, near]):
        g = np.array([a[day == d].T @ a[day == d] for d in range(day.max() + 1)])
        h = np.array([a[day == d].T @ y[day == d] for d in range(day.max() + 1)])
        b = np.linalg.solve(g.sum(0) - g, (h.sum(0) - h)[:, :, None])[:, :, 0]
        out.append(np.bincount(day, (y - (a * b[day]).sum(1)) ** 2) / np.bincount(day))
    return out[0] - out[1], out[0]


def ratio(top, low, keep, draws=10_000):
    top, low = top[keep], low[keep]
    k = np.random.default_rng(0).integers(len(top), size=(draws, len(top)))
    return top.sum() / low.sum(), *np.percentile(top[k].sum(1) / low[k].sum(1), [2.5, 97.5])


def groups(names, day):
    n = np.bincount(day)
    heavy = np.argsort(-n, kind="stable")[:2]
    return n, n >= LEAST, (n >= LEAST) & ~np.isin(np.arange(len(n)), heavy), heavy


def worlds(job):
    """The next movement made up: the fit on x, a link to the neighbours of partial correlation r, and the real leftovers
    with the sign of whole days drawn at random"""
    given, r, seed, runs = job
    names, day, xs, near, y = load()
    x, rng = xs[given], np.random.default_rng(seed)
    rest, base, m = left(np.c_[x, near], y), y - left(x, y), left(x, near)
    c = r / np.sqrt(1 - r * r) * rest.std() / m.std()
    n, keep, light, _ = groups(names, day)
    hit = np.zeros(3, int)
    for _ in range(runs):
        z = clip(base + c * m + rest * rng.choice((-1, 1), size=len(names))[day])
        s = slope_parts(day, x, near, z)
        hit += [ratio(*s, keep, 1000)[1] > 0, ratio(*s, light, 1000)[1] > 0, ratio(*error_parts(day, x, near, z), keep, 1000)[1] > 0]
    return hit


def score(folder):
    names, day, xs, near, y = load(folder)
    n, keep, light, heavy = groups(names, day)
    print(f"{len(y)} forecasts, {len(names)} station-days, {keep.sum()} with {LEAST} or more. Most: " + ", ".join(f"{names[i]} ({n[i]})" for i in heavy))
    show = lambda label, v, k=1, u="": print(f"  {label:44s}{{:+.{3 if k == 1 else 1}f}}{u} ({{:+.{3 if k == 1 else 1}f}} to {{:+.{3 if k == 1 else 1}f}})".format(*(k * q for q in v)))
    for given, x in xs.items():
        s, e = slope_parts(day, x, near, y), error_parts(day, x, near, y)
        print(f"Beside {given}: m/s in the next two minutes for each m/s of the neighbours")
        show("EVERY DAY ALIKE", ratio(*s, keep))
        show("  without the two days with most forecasts", ratio(*s, light))
        for label, a, b in (("2017-2018", "2017", "201811"), ("2018-2019", "201811", "201911"), ("2019-2020", "201911", "2021")):
            m = keep & np.array([a <= d[3:] < b for d in names])
            show(f"  {label}, {m.sum()} days", ratio(*s, m))
        show("  all days", ratio(*s, n > 0))
        show("every forecast alike", ratio(s[0] * n, s[1] * n, n > 0))
        show("error taken away on days left out of the fit", ratio(*e, keep), 100, "%")
        print(f"  days with a positive product {(s[0][keep] > 0).sum()} of {keep.sum()}, with less error {(e[0][keep] > 0).sum()}")


def main():
    if "--score" in sys.argv:
        return score((sys.argv + [ADEON])[sys.argv.index("--score") + 1])
    names, day, xs, near, y = load()
    n, keep, light, heavy = groups(names, day)
    print(f"{len(y)} forecasts, {len(names)} station-days, {keep.sum()} with {LEAST} or more, {light.sum()} without the two heaviest ({n[heavy[0]]} and {n[heavy[1]]})")
    r = {g: (left(x, y) * left(x, near)).mean() / left(x, y).std() / left(x, near).std() for g, x in xs.items()}
    print("published partial r again:", ", ".join(f"beside {g} {v:+.4f}" for g, v in r.items()))
    print("Made-up outcomes, 400 each: how often the lower end lies above 0")
    print("  beside                planted r  every day alike  no heavy days  error on left-out days")
    jobs = [(g, r) for g in xs for r in (0, .05, .1, .15, .2, .25)]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(worlds, [(g, r, 100 * i + j, 50) for i, (g, r) in enumerate(jobs) for j in range(8)]))
    for i, (g, r) in enumerate(jobs):
        h = sum(res[8 * i:8 * i + 8])
        print(f"  {g:22s}{r:8.2f}{h[0]:17d}{h[1]:15d}{h[2]:20d}")


if __name__ == "__main__":
    main()
