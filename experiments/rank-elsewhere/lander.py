"""The published score of the lander, rebuilt from the committed 30 s table, beside made-up whales without a rank.

    python3 -I lander.py ../adeon/heading-windows.csv [worlds]

Rebuild: own code, from sideways speed, bearing, horizontal range and depth per whale and 30 s. The table lacks the minutes without a
usable speed, so it holds fewer pair-minutes than the 781 of the page.
Made-up whales: the real recordings, days, numbers of whales and windows. Each whale has a true place and a true velocity (a course of the
day at 0.6 m/s plus its own 0.6 m/s). The lander sees the bearing with an error of 0.85 degrees that lasts 20 s, and the range with an
error of 15%. The shape of the group is one of three: new in each recording, one for the whole day, or the real places."""
import collections
import csv
import sys

import numpy as np

FLOOR = dict(ble=868., sav=790., wil=460., chb=401.)


def load(path):
    f = collections.OrderedDict()
    for r in csv.DictReader(open(path)):
        g = f.setdefault(r["recording"], (r["station_day"], collections.defaultdict(list)))
        g[1][int(r["whale"])].append([float(r[k]) for k in ("window", "speed", "bearing", "range", "depth")])
    return [(d, {w: np.array(v) for w, v in g.items()}) for d, g in f.values()]


def rows(files):
    """station-day, squared speed of the course, cos 2(angle) for each pair and minute"""
    out = []
    for day, whales in files:
        m, b, place = np.eye(2), np.zeros(2), {}
        for w, v in whales.items():
            if len(v) >= 2:                                                 # each whale once, no course counts as one half
                q = np.c_[-np.sin(v[:, 2]), np.cos(v[:, 2])]
                m, b = m + 2 * q.T @ q / len(v), b + 2 * (q * v[:, 1:2]).sum(0) / len(v)
            for k in np.unique(v[:, 0] // 2):
                x = v[v[:, 0] // 2 == k]
                place[w, k] = np.median(x[:, 2]), np.median(x[:, 3]), np.median(x[:, 4])
        c = np.linalg.solve(m, b)
        for (w, k), (a, r, d) in place.items():
            for w2 in range(w + 1, 40):
                if (w2, k) in place:
                    a2, r2, d2 = place[w2, k]
                    if max(np.hypot(r, FLOOR[day[:3]] - d), np.hypot(r2, FLOOR[day[:3]] - d2)) > 2500 or abs(np.angle(np.exp(1j * (a - a2)))) < np.radians(5):
                        continue
                    line = r * np.exp(1j * a) - r2 * np.exp(1j * a2)
                    out.append((day, c @ c, np.cos(2 * (np.angle(line) - np.arctan2(c[1], c[0])))))
    return out


def summary(r):
    d, w, z = np.array([x[0] for x in r]), np.array([x[1] for x in r]), np.array([x[2] for x in r])
    e = [((w * z)[d == x].sum() / w[d == x].sum(), w[d == x].sum()) for x in np.unique(d) if w[d == x].sum() > 0]
    e, s = np.array(e).T
    fast = w >= .16
    return (w * z).sum() / w.sum(), z[fast].mean() if fast.any() else np.nan, e.mean(), s.sum() ** 2 / (s ** 2).sum()


def made_up(files, rng, shape):
    out, way, form = [], {}, {}
    for day, whales in files:
        th = way.setdefault(day, rng.uniform(0, 2 * np.pi))
        if day not in form or shape == "recording":
            form[day] = rng.normal(0, 700, (40, 2)), rng.normal(0, 900, 2)  # places in the group, place of the group, m
        f = {}
        for w, v in whales.items():
            vel = .6 * np.array([np.cos(th), np.sin(th)]) + rng.normal(0, .6, 2)
            t = (v[:, 0] + .5) * 30
            if shape == "real":
                p0 = v[:, 3:4] * np.c_[np.cos(v[:, 2]), np.sin(v[:, 2])]
            else:
                p0 = form[day][0][w] + form[day][1] + (t - 150)[:, None] * vel
            r, a = np.hypot(*p0.T), np.arctan2(p0[:, 1], p0[:, 0])
            q = np.c_[-np.sin(a), np.cos(a)]
            n = int(t.max() + 60)                                           # bearing error each second, lasting 20 s
            e, x, k = rng.normal(0, np.radians(.85), n), np.zeros(n), np.exp(-1 / 20)
            for i in range(1, n):
                x[i] = k * x[i - 1] + np.sqrt(1 - k * k) * e[i]
            s = np.arange(30) - 14.5
            slope = np.array([(s * x[int(u - 15):int(u - 15) + 30]).sum() / (s * s).sum() for u in t])
            wrong = np.exp(rng.normal(0, .15)) if shape != "real" else 1
            f[w] = np.c_[v[:, 0], (q @ vel + slope * r) * wrong, a, r * wrong, v[:, 4]]
        out.append((day, f))
    return out


def main():
    files = load(sys.argv[1])
    worlds = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    r = rows(files)
    real = summary(r)
    print(f"rebuilt from the table: {len(r)} pair-minutes, {len({x[0] for x in r})} station-days, score {real[0]:+.3f}, "
          f"fast recordings unweighted {real[1]:+.3f}, each day once {real[2]:+.3f}, the weights equal {real[3]:.1f} full days")
    for shape in ("recording", "day", "real"):
        rng = np.random.default_rng(1)
        s = np.array([summary(rows(made_up(files, rng, shape))) for _ in range(worlds)])
        print(f"no rank, shape {shape:9s}: score {s[:, 0].mean():+.3f} sd {s[:, 0].std():.3f}, as low as the real one in {(s[:, 0] <= real[0]).mean():.1%}; "
              f"fast unweighted {s[:, 1].mean():+.3f} sd {s[:, 1].std():.3f}, {(s[:, 1] <= real[1]).mean():.1%}", flush=True)


if __name__ == "__main__":
    main()
