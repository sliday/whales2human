"""Does the tide carry the whales? See plan.md.

    python3 carried.py plant tides.json TRACKS [TRACKS ...]     drifts shuffled among the whales, the current of the model planted
    python3 carried.py score tides.json TRACKS [TRACKS ...]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "aeon"))
import aeon
from water import HOURS

F = aeon.F
MIRROR = dict(AMAR700=1, AMAR511=-1, AMAR370=1)      # sense of the bearings of each fit, relative to the others
M2 = HOURS["M2"]
LATE = np.arange(0, 6.2, .1)
SEASON = dict(AMAR511="2022", AMAR700="2023", AMAR370="2024")


def table(paths):
    W = []
    for path in paths:
        for (name, day), whales in F.read(path)[0].items():
            unit, s = name.split(".")
            if unit in MIRROR and day.startswith("aeon1"):
                hour = (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")
                W += [(unit, hour + w[:, 0].mean() / 3600, w[:, 1].mean(), F.drift(w)[0]) for w in whales if len(w) >= 4]
    u, h, b, z = (np.array(v) for v in zip(*W))
    m = np.array([MIRROR[k] for k in u])
    return u, h, m * b, m * z


def across(b, vx, vy):
    """Current across the line of sight, for the turn of the array 0 and 90 degrees."""
    b = np.radians(b)
    return np.stack([vy * np.cos(b) - vx * np.sin(b), vx * np.cos(b) + vy * np.sin(b)], 1)


def columns(h, b):
    """Constant, steady current, a recorder that turns with the tide, then the four parts of any current with the period M2."""
    r, p = np.radians(b), 2 * np.pi * h / M2
    c, s, C, X = np.cos(r), np.sin(r), np.cos(p), np.sin(p)
    return np.stack([np.ones(len(h)), c, s, C, X, c * C, c * X, s * C, s * X], 1)


def shape(tides, late, mirror):
    """The model's M2 current, late by some hours, as weights of the last four columns. Two rows: turn 0 and 90 degrees."""
    a = 2 * np.pi * late / M2
    (uc, us), (vc, vs) = tides["u"]["M2"], tides["v"]["M2"]
    vc, vs = mirror * vc, mirror * vs
    uc, us, vc, vs = uc * np.cos(a) - us * np.sin(a), uc * np.sin(a) + us * np.cos(a), vc * np.cos(a) - vs * np.sin(a), vc * np.sin(a) + vs * np.cos(a)
    return np.array([[vc, vs, -uc, -us], [uc, us, vc, vs]])


class Sums:
    """Sums of products for every week of a deployment, so that weeks can be drawn quickly."""

    def __init__(self, u, h, b, z):
        self.units = [k for k in SEASON if (u == k).any()]
        self.part = []
        for k in self.units:
            m = u == k
            X, y, w = columns(h[m], b[m]), z[m], np.unique(h[m] // 168, return_inverse=True)[1]
            Z = np.column_stack([X, y])
            self.part.append(np.stack([Z[w == i].T @ Z[w == i] for i in range(w.max() + 1)]))

    def explained(self, G, basis):
        """Fall of the squared error through the given shapes of current, beyond the first five columns, over the whole."""
        T = np.zeros((10, 5 + len(basis) + 1))
        T[range(5), range(5)] = 1
        T[5:9, 5:5 + len(basis)] = np.asarray(basis).T
        T[9, -1] = 1
        A = T.T @ G @ T
        n = 5 + len(basis)
        full = A[:n, -1] @ np.linalg.solve(A[:n, :n], A[:n, -1])
        return full - A[:5, -1] @ np.linalg.solve(A[:5, :5], A[:5, -1])

    def curve(self, shapes, draw=None):
        """Explained by the model at each delay, for both senses. Rows: sense, delay, deployment."""
        out = np.zeros((2, len(LATE), len(self.part)))
        for k, p in enumerate(self.part):
            G = p.sum(0) if draw is None else p[draw[k]].sum(0)
            for i in range(2):
                for j in range(len(LATE)):
                    out[i, j, k] = self.explained(G, shapes[i][j])
        return out


def best(curve):
    e = curve.sum(2)
    i, j = np.unravel_index(e.argmax(), e.shape)
    return i, LATE[j]


def wrap(x):
    return (x + M2 / 4) % (M2 / 2) - M2 / 4


def late(sums, shapes, reps, seed=0):
    i, at = best(sums.curve(shapes))
    rng = np.random.default_rng(seed)
    d = np.array([wrap(best(sums.curve(shapes, [rng.integers(len(p), size=len(p)) for p in sums.part]))[1] - at) for _ in range(reps)])
    return i, wrap(at), wrap(at) + np.percentile(d, [2.5, 97.5])


def flow(tides, names, h, mirror):
    p = [2 * np.pi * h / HOURS[k] for k in names]
    x, y = (sum(tides[n][k][0] * np.cos(q) + tides[n][k][1] * np.sin(q) for k, q in zip(names, p)) for n in "uv")
    return x, mirror * y


def others(u, h, b, z, tides, mirror, reps=2000, seed=0):
    """Gain from N2, S2, K1 and O1 with the turn and scale of M2, and the same after a common random shift in time of these four."""
    rng, gain, null, names = np.random.default_rng(seed), 0, np.zeros(reps), [k for k in HOURS if k != "M2"]
    for k in SEASON:
        m = u == k
        X = columns(h[m], b[m])[:, :5]
        q = np.linalg.qr(X)[0]
        clean = lambda v: v - q @ (q.T @ v)
        y, a = clean(z[m]), clean(across(b[m], *flow(tides, ["M2"], h[m], mirror)))
        w = np.linalg.lstsq(a, y, rcond=None)[0]
        rest = y - a @ w

        def fall(shift):
            f = clean(across(b[m], *flow(tides, names, h[m] + shift, mirror))) @ w
            return rest @ rest - ((rest - f) ** 2).sum()

        gain += fall(0)
        null += [fall(s) for s in rng.uniform(0, 7200, reps)]
    return gain, null


def report(u, h, b, z, tides, reps):
    shapes = [[shape(tides, d, m) for d in LATE] for m in (1, -1)]
    sums = Sums(u, h, b, z)
    i, at, ci = late(sums, shapes, reps)
    return sums, shapes, i, at, ci


if __name__ == "__main__":
    tides, (u, h, b, z) = json.load(open(sys.argv[2])), table(sys.argv[3:])
    if sys.argv[1] == "plant":
        rng = np.random.default_rng(1)
        for size in (.5, .75, 1.):
            for delay in (0, 2):
                got = []
                for _ in range(12):
                    y = rng.permutation(z)
                    for k in SEASON:
                        m, a = u == k, rng.uniform(0, 2 * np.pi)
                        f = across(b[m], *flow(tides, list(HOURS), h[m] - delay, 1))
                        y[m] += size * (f @ [np.cos(a), np.sin(a)]) / f.std()
                    y = np.clip(y, -F.CUT, F.CUT)
                    sums, shapes, i, at, ci = report(u, h, b, y, tides, 100)
                    free = sum(sums.explained(p.sum(0), np.eye(4)) for p in sums.part) / sum(((y[u == k] - y[u == k].mean()) ** 2).sum() for k in SEASON)
                    g, null = others(u, h, b, y, tides, [1, -1][i], 200)
                    got.append((at, *ci, free, (null >= g).mean()))
                g = np.array(got)
                print(f"planted {size} errors of a drift, {delay} h late: M2 explains {100 * g[:, 3].mean():.1f}%, found late by {g[:, 0].mean():+.2f} h ({g[:, 0].min():+.1f} to {g[:, 0].max():+.1f}), "
                      f"width of interval {np.mean(g[:, 2] - g[:, 1]):.1f} h, second rule held in {(g[:, 4] <= .05).mean():.0%}", flush=True)
        sys.exit()
    sums, shapes, i, at, ci = report(u, h, b, z, tides, 2000)
    print(f"{len(z)} whales, " + ", ".join(f"{SEASON[k]}: {(u == k).sum()} in {len(p)} weeks" for k, p in zip(sums.units, sums.part)))
    print(f"MAIN  whales late against the model by {at:+.1f} h (95% {ci[0]:+.1f} to {ci[1]:+.1f}), sense {'as measured' if i == 0 else 'mirrored'}")
    g, null = others(u, h, b, z, tides, [1, -1][i])
    print(f"SECOND  N2, S2, K1 and O1 explain {g:+.1f} more, moved in time {null.mean():+.1f}, 95% below {np.percentile(null, 95):+.1f}, p {(null >= g).mean():.4f}")
    e = sums.curve(shapes)
    for k, unit in enumerate(sums.units):
        m = u == unit
        tot = ((z[m] - z[m].mean()) ** 2).sum()
        j = e[i, :, k].argmax()
        print(f"{SEASON[unit]}  best {wrap(LATE[j]):+.1f} h late. Share explained: model on time {100 * e[i, 0, k] / tot:.2f}%, at its best {100 * e[i, j, k] / tot:.2f}%, "
              f"free shape {100 * sums.explained(sums.part[k].sum(0), np.eye(4)) / tot:.2f}%")
    t = e.sum(2)
    print("explained by delay, every 0.6 h, as measured:", " ".join(f"{v:.0f}" for v in t[0, ::6]), "| mirrored:", " ".join(f"{v:.0f}" for v in t[1, ::6]))
