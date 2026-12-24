"""Does the whale behind copy the dive of the whale ahead, more than the other way round?

    python3 -I experiments/front-rear/front_rear.py design   counts and power, with random front labels only
    python3 -I experiments/front-rear/front_rear.py score    the planned score, once
    python3 -I experiments/front-rear/front_rear.py after    checks added after the score, they decide nothing

Reads six committed tables of experiments/adeon. Needs NumPy. Rules and constants are in plan.md."""
import csv
import datetime as dt
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ADEON = Path(__file__).resolve().parent.parent / "adeon"
SEASONS = (("2019-2020", "heading", "vertical", 30), ("2017-2018", "season", "season", 60))  # name, windows, minutes, window s
SHA = {
    "heading-windows": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "season-windows": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8",
    "heading-pairs": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "season-pairs": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
    "vertical-minutes": "329478cc4f76296885aff414c4cf6d55b6eb172a6563cec455a87f876c177d93",
    "season-minutes": "c3492c8f3610004604cc1155e1c5f10f5e621cc0d1e376d9d884de3857884b70",
}
LANDER = dict(ble=868.0, sav=790.0, wil=460.0, chb=401.0)  # m, depth of the recorder
SPREAD = 0.7       # m/s, wandering added to each speed error, as in heading.py
BEFORE = 1.5       # h, earlier recordings that help to fix the course
QUIET = 60         # s, course and places use only windows that end this long before the forecast
COURSE = 0.3       # m/s, slowest usable group course
ALONG = 200.0      # m, least distance along the course
CONE = 0.5         # least share of the distance that lies along the course
REPS = 4000
SHARES = (0, .1, .2, .3, .4, .5, .7, 1)


def table(name):
    raw = (ADEON / f"{name}.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        sys.exit(f"{name}.csv is not the version of the plan")
    return csv.DictReader(raw.decode().splitlines())


def load():
    out = []
    for season, win, minute, step in SEASONS:
        files = {}
        for r in table(f"{win}-windows"):
            stamp = dt.datetime.strptime(r["recording"].split(".")[-2][:15], "%Y%m%dT%H%M%S")
            f = files.setdefault(r["recording"], dict(name=r["recording"], season=season, day=r["station_day"], site=r["station_day"][:3],
                                                      hour=stamp.timestamp() / 3600, v=defaultdict(list), z=defaultdict(dict), pairs=[]))
            h, dep = float(r["range"]), float(r["depth"])
            true = np.hypot(h, LANDER[f["site"]] - dep)  # the table took the depth out of the range twice, see #2272
            a = float(r["bearing"])
            f["v"][int(r["whale"])].append(((int(r["window"]) + 1) * step, float(r["speed"]) * true / h, float(r["error"]) * true / h, a, true))
        for r in table(f"{minute}-minutes"):
            if r["recording"] in files:
                files[r["recording"]]["z"][int(r["whale"])][int(r["minute"])] = float(r["depth"])
        for r in table(f"{win}-pairs"):
            if r["recording"] in files:
                files[r["recording"]]["pairs"].append((int(r["whale_a"]), int(r["whale_b"])))
        out += files.values()
    return out


def evidence(rows):
    m, b = np.zeros((2, 2)), np.zeros(2)
    for _, v, e, a, _ in rows:
        q, w = np.array([-np.sin(a), np.cos(a)]), 1 / (e * e + SPREAD ** 2)
        m, b = m + w * np.outer(q, q), b + w * v * q
    return m / len(rows), b / len(rows)


def cases(files, steps=(-3, -1, 0, 2)):
    """One row per unordered pair and minute: past and next rates of both, and how far the second is ahead of the first."""
    whole = [[evidence(v) for v in f["v"].values() if len(v) >= 2] for f in files]
    out = []
    for n, f in enumerate(files):
        old = [e for g, w in zip(files, whole) if g["site"] == f["site"] and 0 < f["hour"] - g["hour"] <= BEFORE for e in w]
        last = max((k for z in f["z"].values() for k in z), default=0)
        for k in range(3, last - 1):
            seen = {w: [x for x in v if x[0] <= 60 * k - QUIET] for w, v in f["v"].items()}
            m, b = np.eye(2), np.zeros(2)
            for mi, bi in old + [evidence(v) for v in seen.values() if len(v) >= 2]:
                m, b = m + mi, b + bi
            u = np.linalg.solve(m, b)
            speed = np.hypot(*u)
            for i, j in f["pairs"]:
                zi, zj = f["z"].get(i, {}), f["z"].get(j, {})
                if not all(x in z for z in (zi, zj) for x in (k + s for s in steps)) or not seen.get(i) or not seen.get(j):
                    continue
                place = [seen[w][-1][4] * np.array([np.cos(seen[w][-1][3]), np.sin(seen[w][-1][3])]) for w in (i, j)]
                d = place[1] - place[0]
                rate = [(z[k + b] - z[k + a]) / (60 * (b - a)) for z in (zi, zj) for a, b in (steps[:2], steps[2:])]
                out.append((n, i, j, k, *rate, d @ u / max(speed, 1e-9), np.hypot(*d), speed))
    return np.array(out, float)


def usable(c):
    return (c[:, 10] >= COURSE) & (abs(c[:, 8]) >= ALONG) & (abs(c[:, 8]) >= CONE * c[:, 9])


def terms(c, ahead):
    """Rear's next times front's last, less front's next times rear's last. A shared or a constant movement drops out."""
    pi, fi, pj, fj = c[:, 4:8].T
    return ahead * (fi * pj - fj * pi), (pi ** 2 + pj ** 2) / 2


def days(day, num, den):
    u, i = np.unique(day, return_inverse=True)
    return u, np.bincount(i, num), np.bincount(i, den)


def flips(n, seed=1):
    """Every way to turn the course of whole station-days round, or a fixed random sample of them. The first row turns none."""
    if n <= 13:
        return 1.0 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1)
    return np.r_[np.ones((1, n)), np.random.default_rng(seed).choice([-1.0, 1.0], (REPS, n))]


GRID = np.arange(-2, 2.0001, .01)


def interval(n, d, turn):
    """Index, two-sided p, and the values of the index that turning the days round does not reject at 5%."""
    e = n[None] - GRID[:, None] * d[None]                       # one row for each value on trial
    p = (abs(e @ turn.T) >= abs(e.sum(1))[:, None] - 1e-9).mean(1)
    keep = GRID[p > .05]
    return n.sum() / d.sum(), (abs(turn @ n) >= abs(n.sum()) - 1e-9).mean(), keep.min(), keep.max()


def judge(day, num, den):
    _, n, d = days(day, num, den)
    return interval(n, d, flips(len(n)))


def plant(c, ahead, share):
    """The rear whale's next rate becomes a mixture of its own and the front whale's last one."""
    c = c.copy()
    rear_i = ahead > 0
    c[rear_i, 5] += share * (c[rear_i, 6] - c[rear_i, 5])
    c[~rear_i, 7] += share * (c[~rear_i, 4] - c[~rear_i, 7])
    return c


def pair_signs(c, rng):
    _, i = np.unique(c[:, :3], axis=0, return_inverse=True)
    return rng.choice([-1.0, 1.0], i.max() + 1)[i.ravel()]


def design(files, c, day):
    m = usable(c)
    print(f"{len(c)} pair-minutes with both depths, {m.sum()} usable, {len(np.unique(c[m, :3], axis=0))} pairs, "
          f"{len(set(c[m, 0]))} recordings, {len(set(day[m]))} station-days")
    for s, *_ in SEASONS:
        k = m & np.array([files[int(x)]["season"] == s for x in c[:, 0]])
        print(f"  {s}: {k.sum()} pair-minutes, {len(set(day[k]))} station-days")
    u, n = np.unique(day[m], return_counts=True)
    print("  largest days:", ", ".join(f"{u[i]} {n[i] / n.sum():.0%}" for i in np.argsort(-n)[:4]))
    print("random front label for each pair, 200 worlds. Share of the front's movement copied: mean index, seen, seen the wrong way, true index inside")
    c, day = c[m], day[m]
    for share in SHARES:
        rng, got = np.random.default_rng(7), []
        for _ in range(200):
            s = pair_signs(c, rng)
            got.append(judge(day, *terms(plant(c, s, share), s)))
        got = np.array(got)
        t = got[:, 0].mean()
        print(f"  {share:.1f}: {t:+.3f} (sd {got[:, 0].std():.3f}), seen {np.mean(got[:, 2] > 0):.1%}, wrong way {np.mean(got[:, 3] < 0):.1%}, "
              f"inside {np.mean((got[:, 2] <= t) & (got[:, 3] >= t)):.1%}")


def show(label, c, day, m, ahead=None):
    s = np.sign(c[:, 8]) if ahead is None else ahead
    if len(set(day[m])) < 5:
        num, den = terms(c[m], s[m])
        return print(f"  {label:38s} {num.sum() / den.sum():+.3f}  {m.sum()} pair-minutes, {len(set(day[m]))} station-days, too few for an interval")
    t, p, lo, hi = judge(day[m], *terms(c[m], s[m]))
    print(f"  {label:38s} {t:+.3f} ({lo:+.2f} to {hi:+.2f}), p {p:.3f}  {m.sum()} pair-minutes, {len(set(day[m]))} station-days")
    return t, p, lo, hi


def score(files, c, day):
    m = usable(c)
    season = np.array([files[int(x)]["season"] for x in c[:, 0]])
    t, p, lo, hi = show("rear copies front", c, day, m)
    u, n, d = days(day[m], *terms(c[m], np.sign(c[m, 8])))
    top = u[d.argmax()]
    parts = [show(f"  {s}", c, day, m & (season == s)) for s, *_ in SEASONS]
    each = [np.divide(*map(np.sum, terms(c[k], np.sign(c[k, 8])))) for s, *_ in SEASONS for k in [m & (season == s)]]
    show(f"  without {top}", c, day, m & (day != top))
    left = np.divide(*map(np.sum, terms(c[m & (day != top)], np.sign(c[m & (day != top), 8]))))
    for a, x, y in zip(u, n, d):
        print(f"    {a} {x / y:+.3f}  weight {y / d.sum():.0%}")
    ref = np.mean([terms(plant(c[m], s, .5), s)[0].sum() / terms(plant(c[m], s, .5), s)[1].sum()
                   for rng in [np.random.default_rng(7)] for _ in range(200) for s in [pair_signs(c[m], rng)]])
    same = min(each + [left]) > 0 if lo > 0 else max(each + [left]) < 0
    verdict = ("the rear whale follows" if lo > 0 else "the front whale follows") if (lo > 0 or hi < 0) and same else \
        "undetermined" if lo > 0 or hi < 0 or hi >= ref else "not shown, copying of half is excluded"
    print(f"  index of a rear whale that copies half: {ref:+.3f}\nverdict: {verdict}")


def sideways(files, c):
    """The same rows with the mean sideways speed of the two minutes before and after, and the cosine between the two bearings."""
    out = []
    for r in c:
        f, k = files[int(r[0])], r[3]
        got = []
        for w in (int(r[1]), int(r[2])):
            for a, b in ((k - 2, k), (k, k + 2)):
                x = [v[1] for v in f["v"][w] if 60 * a < v[0] <= 60 * b]
                got.append(np.mean(x) if len(x) >= (4 if f["season"] == "2019-2020" else 2) / 2 else np.nan)
        last = [[v[3] for v in f["v"][int(w)] if v[0] <= 60 * k - QUIET][-1] for w in r[1:3]]
        out.append(np.r_[r[:4], got, r[8:], np.cos(last[0] - last[1])])
    out = np.array(out)
    return out, np.isfinite(out[:, 4:8]).all(1)


def after(files, c, day):
    m, far, along, speed = usable(c), c[:, 9], abs(c[:, 8]), c[:, 10]
    show("planned", c, day, m)
    show("beside each other, not in the plan's cone", c, day, (speed >= COURSE) & (along < CONE * far))
    show("within 1,500 m", c, day, m & (far <= 1500))
    show("beyond 1,500 m", c, day, m & (far > 1500))
    show("nearly in line, within 45 degrees", c, day, m & (along >= .707 * far))
    show("any pair at least 200 m ahead", c, day, (speed >= COURSE) & (along >= 200))
    show("at least 400 m ahead", c, day, m & (along >= 400))
    show("course at least 0.2 m/s", c, day, (speed >= .2) & (along >= ALONG) & (along >= CONE * far))
    show("course at least 0.5 m/s", c, day, m & (speed >= .5))
    for label, steps in (("no gap between last and next", (-3, -1, -1, 1)), ("one minute later", (-3, -1, 1, 3)), ("two minutes later", (-3, -1, 2, 4)), ("one-minute rates", (-2, -1, 0, 1))):
        x = cases(files, steps)
        show(label, x, np.array([files[int(n)]["day"] for n in x[:, 0]]), usable(x))
    x, ok = sideways(files, c)
    k = ok & m
    s = np.sign(x[k, 8])
    pi, fi, pj, fj = x[k, 4:8].T
    t, p, lo, hi = judge(day[k], s * x[k, 11] * (fi * pj - fj * pi), x[k, 11] ** 2 * (pi ** 2 + pj ** 2) / 2)
    print(f"  {'sideways movement instead of depth':38s} {t:+.3f} ({lo:+.2f} to {hi:+.2f}), p {p:.3f}  {k.sum()} pair-minutes, {len(set(day[k]))} station-days")
    u, n, d = days(day[m], *terms(c[m], np.sign(c[m, 8])))
    left = [n.sum() - a for a in n] / (d.sum() - d)
    print(f"  each station-day left out: {left.min():+.3f} to {left.max():+.3f}. Days above 0: {(n > 0).sum()} of {len(n)}. "
          f"Equal days: {np.mean(n / d):+.3f}. Days that would weigh as much if equal: {d.sum() ** 2 / (d ** 2).sum():.1f}")
    print("more station-days like these, front label at random: copied share seen")
    base, names = c[m], day[m]
    for times in (1, 2, 3):
        x, y = np.tile(base, (times, 1)), np.concatenate([np.char.add(names, f"-{r}") for r in range(times)])
        x[:, 0] += np.repeat(np.arange(times), len(base)) * 10000
        for share in (.2, .3, .5):
            rng = np.random.default_rng(7)
            seen = [judge(y, *terms(plant(x, s, share), s))[2] > 0 for _ in range(100) for s in [pair_signs(x, rng)]]
            print(f"  {times * len(set(names))} station-days, {share:.1f}: {np.mean(seen):.0%}")


if __name__ == "__main__":
    FILES = load()
    C = cases(FILES)
    DAY = np.array([FILES[int(x)]["day"] for x in C[:, 0]])
    dict(design=design, score=score, after=after)[sys.argv[1]](FILES, C, DAY)
