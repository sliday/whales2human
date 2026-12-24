"""Do hunting whales swim towards a male that makes slow clicks, or away from him?

    python3 steer.py drifts FAR.pkl YEAR            one row for every whale of a recording: direction, drift and drift divided by its error (far.py of #1782)
    python3 steer.py supply YEAR [YEAR ...]         number of cases, no direction of a drift
    python3 steer.py score YEAR [YEAR ...]          the rule of steer-plan.md
    python3 steer.py plant YEAR [YEAR ...]          the same with whales that are made to swim towards the caller
    python3 steer.py noise YEAR [YEAR ...]          added after the score: planted drifts with an error of measurement on top"""
import csv
import pickle
import sys

import numpy as np

import slow as S

NEAR, FAR, SIDE = 15, 165, 20              # degrees between listener and caller, and between a listener and its stand-in
CUT = 3.0


def drift(w):
    """Degrees a minute, and divided by its error. As in far.py: windows overlap by half, hence the 2"""
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = (t @ w[:, 1]) / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return b, float(np.clip(b / np.sqrt(2 * max((r @ r) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t)), -CUT, CUT))


def drifts(path, year):
    with open(f"{year}-drifts.csv", "w") as f:
        f.write("recording,begin,end,bearing,degrees_per_minute,z\n")
        for (name, _), whales in pickle.load(open(path, "rb"))["found"][0].items():
            for w in whales:
                b, z = drift(w)
                f.write(f"{name},{w[0, 0]:.0f},{w[-1, 0]:.0f},{float(S.turn(w[:, 1].mean())):.1f},{b:.3f},{z:.2f}\n")


def read(years):
    T, B = [], {}
    for y in years:
        T += [(S.minute(r["recording"]), float(r["bearing"]), float(r["z"])) for r in csv.DictReader(open(f"{y}-drifts.csv"))]
        for r in csv.DictReader(open(f"{y}-bouts.csv")):
            B.setdefault(S.minute(r["recording"]), []).append((float(r["bearing"]), float(r["scatter"]), int(r["clicks"])))
    return np.array(T), B


def cases(T, B, lo=0, hi=0, clear=False):
    """week, side on which the caller is, drift, direction and minute of the listener"""
    out = []
    for t, callers in B.items():
        for m, b, z in T[(T[:, 0] - t >= lo) & (T[:, 0] - t <= hi)]:
            for c, scatter, n in callers:
                g = float(S.turn(c - b))
                if NEAR <= abs(g) <= FAR and (not clear or (scatter < 0.05 and n >= 7)):
                    out.append((t // 10080, np.sign(g), z, b, t))
    return np.array(out)


def score(o, reps=4000):
    """+1 if every whale drifts towards the caller's direction, -1 if every whale drifts away. Fast, certain drifts weigh more. Whole weeks drawn"""
    s, n = o[:, 1] * o[:, 2], abs(o[:, 2])
    i = np.unique(o[:, 0], return_inverse=True)[1]
    N, M = np.bincount(i, s), np.bincount(i, n)
    k = np.random.default_rng(0).integers(0, len(N), (reps, len(N)))
    return s.sum() / n.sum(), np.percentile(N[k].sum(1) / M[k].sum(1), [2.5, 97.5]), len(N)


def strangers(T, o, reps=2000):
    """Every listener is changed for a whale in a similar direction at least three days away: do whales there drift that way anyway?"""
    rng = np.random.default_rng(1)
    pool = [T[(abs(T[:, 0] - t) > 3 * 1440) & (abs(S.turn(T[:, 1] - b)) < SIDE), 2] for _, _, _, b, t in o]
    v = np.empty(reps)
    for r in range(reps):
        z = np.array([p[rng.integers(len(p))] for p in pool])
        v[r] = (o[:, 1] * z).sum() / abs(z).sum()
    return v


def line(name, T, o):
    s, c, w = score(o)
    print(f"  {name:44s} {s:+.2f}  95% [{c[0]:+.2f}, {c[1]:+.2f}]  {len(o)} cases, {w} weeks")
    return s, c


def main(years):
    T, B = read(years)
    print(", ".join(years))
    o = cases(T, B)
    s, c = line("same recording as the slow clicks", T, o)
    v = strangers(T, o)
    p = (1 + (abs(v - v.mean()) >= abs(s - v.mean())).sum()) / (1 + len(v))
    print(f"  {'whales of other days':44s} {v.mean():+.2f}  95% of draws {np.percentile(v, 2.5):+.2f} to {np.percentile(v, 97.5):+.2f}, two-sided p {p:.4f}")
    side = "TOWARDS THE CALLER" if s > 0 else "AWAY FROM THE CALLER"
    print("    ->", side if (c[0] > 0 or c[1] < 0) and p <= 0.05 else "NO STRONG STEERING" if c[0] > -0.25 and c[1] < 0.25 else "OPEN")
    print("Without a vote")
    line("clear bouts only", T, cases(T, B, clear=True))
    for name, lo, hi in (("15 to 45 minutes before", -45, -15), ("15 to 45 minutes after", 15, 45), ("1 to 3 hours before", -180, -46), ("1 to 3 hours after", 46, 180)):
        line(name, T, cases(T, B, lo, hi))


def plant(years, noise=0.0):
    T, B = read(years)
    o = cases(T, B)
    g = np.random.default_rng(3)
    for share in (0, 0.1, 0.2, 0.3):
        r = []
        for _ in range(300):
            q = o.copy()
            q[:, 1] = g.choice([-1, 1], len(q))                                          # the side of the caller is drawn by lot
            k = g.random(len(q)) < share
            q[k, 2] = abs(q[k, 2]) * q[k, 1]
            if noise:
                q[k, 2] = np.clip(q[k, 2] + g.normal(size=k.sum()), -CUT, CUT)
            s, c, _ = score(q, 500)
            r.append((s, c[0] > 0, c[0] > -0.25 and c[1] < 0.25))
        r = np.mean(r, 0)
        print(f"  {share:.0%} of the whales swim towards the caller: score {r[0]:+.2f}, interval above 0 in {r[1]:.0%}, within 0.25 in {r[2]:.0%}")


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "drifts":
        drifts(*a)
    elif what == "supply":
        T, B = read(a)
        o = cases(T, B)
        print(f"{len(o)} cases, {len(np.unique(o[:, 4]))} recordings, {len(np.unique(o[:, 0]))} weeks")
    else:
        {"score": main, "plant": plant, "noise": lambda y: plant(y, 1.0)}[what](a)
