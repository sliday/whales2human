"""Do neighbours still help once we know where the group was heading in the last hour and a half?

    python3 earlier.py tracks.pkl [tracks.pkl ...] [--fit]

The course of the group comes from earlier recordings of the same site only. A window that also looks ahead would contain the same whale
after it has made the move."""
import argparse

import numpy as np

from heading import PRIOR, axis, boot, evidence, line, read

BEFORE = 1.5  # h
# frozen on 2018-2019 data, order: own last 30 s, own mean of 4 min, neighbours, earlier course
MODELS = {"own": (0.023, 0.476), "own + neighbours": (0.011, 0.422, 0.488), "own + earlier course": (0.028, 0.352, 0.618),
          "all": (0.02, 0.333, 0.329, 0.533)}
COLUMNS = {"own": [0, 1], "own + neighbours": [0, 1, 2], "own + earlier course": [0, 1, 3], "all": [0, 1, 2, 3]}


def velocity(parts):
    m, b = np.eye(2) * PRIOR, np.zeros(2)
    for mi, bi, n in parts:
        if n >= 2:
            m, b = m + mi / n, b + bi / n
    return np.linalg.solve(m, b)


def widely(files, angle):
    """Keep only pairs of whales whose bearings from the lander differ by at least this many degrees."""
    for f in files:
        for i, j in np.argwhere(f["apart"]):
            a, b = f["whales"][i], f["whales"][j]
            t = np.linspace(max(a["t"][0], b["t"][0]), min(a["t"][-1], b["t"][-1]), 25)
            d = np.radians(np.interp(t, a["t"], a["az"]) - np.interp(t, b["t"], b["az"]))
            f["apart"][i, j] = np.degrees(np.median(abs(np.arctan2(np.sin(d), np.cos(d))))) >= angle
    return files


def rows(files):
    known = [[evidence(v) for v in f["v"]] for f in files]
    out = []
    for f in files:
        old = [e for g, w in zip(files, known) if g["station"] == f["station"] and 0 < f["hour"] - g["hour"] <= BEFORE for e in w]
        if not any(e[2] >= 2 for e in old):
            continue
        course = velocity(old)
        for j, vj in enumerate(f["v"]):
            for k in range(4, len(vj) - 3, 4):
                past, after = vj[max(0, k - 8):k], vj[k:k + 4, 0]
                past = past[np.isfinite(past[:, 0])]
                if len(past) < 2 or np.isfinite(after).sum() < 2:
                    continue
                near = [evidence(vi[max(0, k - 8):k]) for i, vi in enumerate(f["v"]) if f["apart"][i, j]]
                q = axis(past[-1, 2])
                now = velocity(near) @ q if any(e[2] >= 2 for e in near) else np.nan
                out.append((f["day"], past[-1, 0], past[:, 0].mean(), now, course @ q, np.nanmean(after), np.nanmean(vj[:k, 0])))
    return np.array([r[0] for r in out]), np.clip(np.array([r[1:] for r in out], float).reshape(-1, 6), -2.5, 2.5)


def partial(label, day, x, y, q):
    a = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    b = q - x @ np.linalg.lstsq(x, q, rcond=None)[0]
    line(label, day, a * b, np.full(len(a), a.std() * b.std()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--fit", action="store_true")
    p.add_argument("--wide", type=float, default=0, help="only pairs at least this many degrees of bearing apart")
    a = p.parse_args()
    day, z = rows(widely([f for path in a.tracks for f in read(path)], a.wide))
    alone = np.isnan(z[:, 2])
    d, x, y = day[~alone], z[~alone, :4], z[~alone, 4]
    models = dict(MODELS)
    if a.fit:
        models = {k: np.linalg.lstsq(x[:, c], y, rcond=None)[0].round(3) for k, c in COLUMNS.items()}
        print({k: tuple(map(float, v)) for k, v in models.items()})
    error = {k: (y - x[:, c] @ np.array(models[k])) ** 2 for k, c in COLUMNS.items()}
    print("whales with neighbours, frozen coefficients, part of the squared error removed")
    line("neighbours", d, error["own"] - error["own + neighbours"], error["own"])
    line("earlier course", d, error["own"] - error["own + earlier course"], error["own"])
    line("both", d, error["own"] - error["all"], error["own"])
    line("neighbours after earlier", d, error["own + earlier course"] - error["all"], error["own + earlier course"])
    print("partial correlation with the next two minutes, given the whale's own movement")
    partial("neighbours", d, x[:, :2], y, x[:, 2])
    partial("earlier course", d, x[:, :2], y, x[:, 3])
    partial("neighbours, given earlier", d, x[:, [0, 1, 3]], y, x[:, 2])
    partial("earlier, given neighbours", d, x[:, :3], y, x[:, 3])
    partial("neighbours, given earlier and the whale's whole track", d, np.c_[x[:, [0, 1, 3]], z[~alone, 5]], y, x[:, 2])
    if a.wide:
        return
    for s in sorted({q[:3] for q in d}):
        m = np.array([q[:3] == s for q in d])
        if m.sum() > 20:
            partial(f"  {s}", d[m], x[m][:, [0, 1, 3]], y[m], x[m, 2])
    top = max(set(d), key=lambda q: (d == q).sum())
    partial(f"  without {top}", d[d != top], x[d != top][:, [0, 1, 3]], y[d != top], x[d != top, 2])
    if alone.sum() > 30:
        partial("lone whales, earlier", day[alone], z[alone, :2], z[alone, 4], z[alone, 3])


if __name__ == "__main__":
    main()
