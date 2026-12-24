"""Do the others add to a whale's own past? Exploratory, not part of plan.md. Needs the tracks.

    python3 own_past.py table OUT.csv NAME=tracks.pkl [...]     moments of whales that are followed for some minutes
    python3 own_past.py score TABLE.csv

At a moment T a whale has been heard for the last 150 s. We ask for its depth 5 minutes later (4.5 to 5.5). Its own past: depth in the first and the
second half of the 150 s, its vertical speed, its range. The others: mean depth of whales at least 15 degrees away in the same 150 s of the same recording."""
import csv
import pickle
import re
import sys

import numpy as np

BACK, AHEAD, HALF, STEP = 150.0, 300.0, 30.0, 60.0
APART = 15.0
REPS = 2000


def look(w, a, b, n):
    m = (w["t"] >= a) & (w["t"] < b)
    if m.sum() < n:
        return None
    t, z = w["t"][m], w["z"][m]
    return t, z, np.median(w["x"][m]), np.median(w["y"][m])


def table(out, sources):
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(["deployment", "file", "moment", "whale", "range", "before", "now", "speed", "others", "near", "far", "later"])
        for s in sources:
            name, path = s.split("=")
            files = pickle.load(open(path, "rb"))["files"]
            for k in sorted(files):
                W = []
                for w in files[k][0]:
                    p = w["paired"]
                    if p.sum() >= 12 and np.median(w["r"][p]) < 5000:
                        a, r = np.radians(w["az"][p]), w["r"][p]
                        W.append(dict(t=w["t"][p], x=r * np.cos(a), y=r * np.sin(a), z=w["dep"][p]))
                if len(W) < 2:
                    continue
                for T in np.arange(BACK, max(w["t"][-1] for w in W) - AHEAD + HALF, STEP):
                    now = [look(w, T - BACK, T, 6) for w in W]
                    for q, v in enumerate(now):
                        if v is None or np.ptp(v[0]) < 40:
                            continue
                        late = look(W[q], T + AHEAD - HALF, T + AHEAD + HALF, 3)
                        e, l = v[0] < T - BACK / 2, v[0] >= T - BACK / 2
                        if late is None or e.sum() < 3 or l.sum() < 3:
                            continue
                        c = [u for p, u in enumerate(now) if p != q and u is not None and np.degrees(abs(np.angle((v[2] + 1j * v[3]) / (u[2] + 1j * u[3])))) >= APART]
                        if c:
                            far = np.array([np.hypot(u[2] - v[2], u[3] - v[3]) for u in c])
                            z = np.array([np.median(u[1]) for u in c])
                            mean = lambda m: f"{z[m].mean():.0f}" if m.any() else ""
                            o.writerow([name, re.search(r"\d{8}T\d{6}", k).group(), f"{T:.0f}", q, f"{np.hypot(v[2], v[3]):.0f}", f"{np.median(v[1][e]):.0f}", f"{np.median(v[1][l]):.0f}",
                                        f"{np.polyfit(v[0], v[1], 1)[0]:.3f}", f"{z.mean():.0f}", mean(far < 2000), mean(far >= 2000), f"{np.median(late[1]):.0f}"])


def fit(X, y, w):
    s = np.sqrt(w)
    return np.linalg.lstsq(X * s[:, None], y * s, rcond=None)[0]


def judge(r, other, say, need=40):
    """what other (m) adds to the own past: coefficient and share of the squared error, days left out in turn"""
    m = np.isfinite(other)
    if m.sum() < need:
        return print(f"  {say}: only {m.sum()} moments")
    g = lambda c: np.array([float(q[c]) for q in r])[m] / 200
    a, b, s, y, R = g("before") - 2.5, g("now") - 2.5, np.clip(g("speed") * 200, -1.5, 1.5), g("later") - 2.5, g("range") * 0.2 - 2
    day = np.unique([q["deployment"] + q["file"][:8] for q in np.array(r)[m]], return_inverse=True)[1]
    whale = np.unique([q["deployment"] + q["file"] + q["whale"] for q in np.array(r)[m]], return_inverse=True)[1]
    w = 1 / np.bincount(whale)[whale]
    d = np.array([q["deployment"] for q in r])[m]
    own = np.column_stack([*[(d == v) * 1.0 for v in dict.fromkeys(d)], a, b, s, s * b, b ** 2, R])
    X, n = np.column_stack([own, other[m] / 200 - 2.5]), day.max() + 1
    rng = np.random.default_rng(0)
    c = [fit(X, y, w * np.bincount(rng.integers(n, size=n), minlength=n)[day])[-1] for _ in range(REPS)]
    e = np.zeros((2, len(y)))
    for q in range(n):
        t = day == q
        for k, Z in enumerate((own, X)):
            e[k, t] = (y[t] - Z[t] @ fit(Z[~t], y[~t], w[~t])) ** 2
    E = np.array([np.bincount(day, w * v) for v in e])
    i = rng.integers(n, size=(REPS, n))
    gain = np.percentile(1 - E[1][i].sum(1) / E[0][i].sum(1), [2.5, 97.5])
    lo, hi = np.percentile(c, [2.5, 97.5])
    print(f"  {say}: {fit(X, y, w)[-1]:+.2f} ({lo:+.2f} to {hi:+.2f}), takes off {1 - E[1].sum() / E[0].sum():.0%} ({gain[0]:.0%} to {gain[1]:.0%}) of the error left, {m.sum()} moments, {whale.max() + 1} whales, {n} days")


def swapped(r, low, high, seed=0):
    """the others of another recording of the same day, low to high minutes away"""
    from datetime import datetime
    t = np.array([datetime.strptime(q["file"], "%Y%m%dT%H%M%S").timestamp() for q in r]) / 60
    d = np.array([q["deployment"] for q in r])
    z = np.array([float(q["others"]) for q in r])
    out = np.full(len(r), np.nan)
    for i in range(len(r)):
        m = (d == d[i]) & (abs(t - t[i]) >= low) & (abs(t - t[i]) <= high)
        if m.any():
            out[i] = z[m].mean()
    return out


def score(path):
    rows = list(csv.DictReader(open(path)))
    f = lambda r, c: np.array([float(q[c]) if q[c] else np.nan for q in r])
    for s in (*dict.fromkeys(q["deployment"] for q in rows), None):
        r = [q for q in rows if s in (None, q["deployment"])]
        print(s or "together")
        judge(r, f(r, "others"), "the others now")
        if s is None:
            v = abs(f(r, "speed"))
            judge([q for q, u in zip(r, v) if u >= 0.4], f([q for q, u in zip(r, v) if u >= 0.4], "others"), "  whales on their way up or down")
            judge([q for q, u in zip(r, v) if u < 0.4], f([q for q, u in zip(r, v) if u < 0.4], "others"), "  whales that keep their depth")
            judge(r, f(r, "near"), "  others nearer than 2 km")
            judge(r, f(r, "far"), "  others farther than 2 km")
            for a, b in ((15, 45), (45, 130), (1400, 1500)):
                judge(r, swapped(r, a, b), f"  others of recordings {a} to {b} min away")
            v = swapped(r, 15, 45)
            k = np.isfinite(v)
            judge([q for q, u in zip(r, k) if u], (f(r, "others") - v)[k] + 500, "  the others now less those 15 to 45 min away")
            k = np.array([q["deployment"] + q["file"][:8] not in ("ble50820180910", "ble50820180911") for q in r])
            judge([q for q, u in zip(r, k) if u], f(r, "others")[k], "  without 10 and 11 September 2018")


if __name__ == "__main__":
    table(sys.argv[2], sys.argv[3:]) if sys.argv[1] == "table" else score(sys.argv[2])
