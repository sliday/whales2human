"""Does the main tide set the depth at which whales hunt? See tide-depth-plan.md.

    python3 tide_depth.py table out.csv NAME=tracks.pkl [...]    hunting depth of every whale, from the tracks of scan.py
    python3 tide_depth.py development tide-depth-development.csv
    python3 tide_depth.py score tide-depth-test.csv              the planned score, once"""
import csv
import datetime as dt
import pickle
import re
import sys

import numpy as np

M2, DAY, PHASE = 12.4206012, 24.0, 9.1                 # hours. PHASE: deepest, hours after a multiple of M2 since 1970, from the development season
WHALE, HOURS, TAU, READ = 100.0, 150.0, 1.4, 20.0      # m, m, hours, m: spread between whales, of the hours, how long it lasts, error of one depth
STEP, LEAST, SHALLOW, FAR = 20.0, 3, 250.0, 4000.0


def hunting(w):
    """middle depth of a whale after its way down, steps of 20 s with three clicks with an echo. None if above 250 m, beyond 4 km or too short"""
    p = w["paired"]
    t, z = w["t"][p], w["dep"][p]
    if len(t) < 15 or np.median(w["r"][p]) >= FAR:
        return None
    b = np.floor(t / STEP)
    u, n = np.unique(b, return_counts=True)
    u = u[n >= LEAST]
    T, Z = np.array([t[b == q].mean() for q in u]), np.array([np.median(z[b == q]) for q in u])
    for e in range(len(T), 3, -1):                     # the way down: a line of 0.6 to 2.2 m/s, 60 s and 60 m or more, from above 650 m
        a, c = np.polyfit(T[:e], Z[:e], 1)
        if 0.6 <= a <= 2.2 and np.median(abs(Z[:e] - a * T[:e] - c)) < 20 and T[e - 1] - T[0] >= 60 and Z[e - 1] - Z[0] >= 60 and Z[0] < 650:
            Z = Z[e:]
            break
    return float(np.median(Z)) if len(Z) >= LEAST and np.median(Z) > SHALLOW else None


def table(out, sources):
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(["deployment", "file", "hours", "depth"])
        for s in sources:
            name, path = s.split("=")
            files = pickle.load(open(path, "rb"))["files"]
            for k in sorted(files):
                m = re.search(r"\d{8}T\d{6}", k).group()
                h = dt.datetime.strptime(m, "%Y%m%dT%H%M%S").replace(tzinfo=dt.timezone.utc).timestamp() / 3600
                for w in files[k][0]:
                    z = hunting(w)
                    if z is not None:
                        o.writerow([name, m, f"{h:.4f}", f"{z:.0f}"])


def load(path):
    """one value per recording: time, mean depth, number of whales, recorder"""
    g = {}
    for r in csv.DictReader(open(path)):
        g.setdefault((r["deployment"], float(r["hours"])), []).append(float(r["depth"]))
    k = sorted(g)
    return np.array([q[1] for q in k]), np.array([np.mean(g[q]) for q in k]), np.array([len(g[q]) for q in k]), np.array([q[0] for q in k])


def fit(t, z, n, name, period=M2, extra=0.0, phase=PHASE):
    """least squares with whales of the same hours alike: [deepest at the phase of the development season, a quarter later], its covariance"""
    same = name[:, None] == name
    C = np.diag(WHALE**2 / n + READ**2) + HOURS**2 * same * np.exp(-abs(t[:, None] - t) / TAU)
    L = np.linalg.inv(np.linalg.cholesky(C))
    a, d = 2 * np.pi * (t - phase) / period, 2 * np.pi * t / DAY
    A = np.c_[np.cos(a), np.sin(a), *[(name == s) * 1.0 for s in dict.fromkeys(name)], np.cos(d), np.sin(d)]
    B, y = L @ A, L @ (z + extra * np.cos(a))
    V = np.linalg.inv(B.T @ B)
    return (V @ B.T @ y)[:2], V[:2, :2]


def say(label, t, z, n, name, **k):
    b, V = fit(t, z, n, name, **k)
    e = np.sqrt(V[0, 0])
    # largest swing of any phase that is still allowed: 95% of the draws around the fit
    s = np.quantile(np.hypot(*np.random.default_rng(0).multivariate_normal(b, V, 20000).T), 0.95)
    print(f"  {label:34s} {b[0]:+5.0f} m ({b[0] - 1.96 * e:+.0f} to {b[0] + 1.96 * e:+.0f}) at the foretold phase, {b[1]:+4.0f} m a quarter later. Any phase: swing below {s:.0f} m. {len(t)} recordings, {n.sum()} whales, {len(set(zip(name, np.floor(t / 24))))} days")
    return b, V, s


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2], sys.argv[3:])
    else:
        t, z, n, name = load(sys.argv[2])
        b, V, s = say("M2, 12.42 h", t, z, n, name)
        if sys.argv[1] == "score":
            low = b[0] - 1.96 * np.sqrt(V[0, 0])
            print("  ->", "THE TIDE MOVES THEM" if low > 0 else "no tide seen" + (", less than a tenth of the common depth" if s**2 / 2 < 0.1 * HOURS**2 else ""))
        for q in dict.fromkeys(name):
            m = name == q
            say(q, t[m], z[m], n[m], name[m])
        for p in (12.0, 12.6583, 23.9345, 25.8193, 10.7, 14.3):
            c, W = fit(t, z, n, name, period=p)
            print(f"  other period {p:7.3f} h: swing {np.hypot(*c):3.0f} m, chance alone gives this or more in {np.exp(-c @ np.linalg.solve(W, c) / 2):.0%}")
        if sys.argv[1] == "development":
            rng = np.random.default_rng(1)
            for q in (30, 40, 50, 60):
                print(f"  a swing of {q} m in a sample like this: found in {np.mean(rng.normal(q, np.sqrt(V[0, 0]), 20000) > 1.96 * np.sqrt(V[0, 0])):.0%}")
