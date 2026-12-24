"""Does a whale make slow clicks more often when more whales hunt around it?

    python3 audience.py plant WORK SEASON [...]     are slow clicks missed in a crowd? Real rows put into recordings without any (WORK, SEASON in turn)
    python3 audience.py score SEASON [...]          the rule of audience-plan.md
    python3 audience.py power SEASON [...]          the same score when an audience does matter, callers drawn by hand

Every recording with slow clicks is set against recordings without them, one or two hours before or after and at the same minute of the hour. Others are
whales with usual clicks from a direction more than FAR degrees from the caller, in all of these recordings. The odds of slow clicks for each other whale
come from a conditional logistic regression. Whole weeks are drawn for the interval."""
import csv
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import hours
from hours import HERE, slow

FAR = 90                      # degrees
GAP = (60, 120)               # minutes to a recording that serves as control
LIMIT = 1.25                  # odds for each other whale


def read(season):
    calls, long = {}, {}
    for r in csv.DictReader(open(slow.HERE / f"{season}-bouts.csv")):
        calls.setdefault(r["recording"], []).append(float(r["bearing"]))
    for r in csv.DictReader(open(slow.HERE / f"{season}-recordings.csv")):
        long[r["recording"]] = int(r["seconds"])
    out = []
    for r in csv.DictReader(open(HERE / f"{season}-around.csv")):
        n = r["recording"]
        minute = hours.hour(n) * 60 + int(re.search(r"T\d\d(\d\d)", n).group(1))
        out.append((n, minute, np.array(r["bearings"].split(), float), calls.get(n, []), long[n]))
    return out


def outside(b, callers, far):
    return sum(min(abs(slow.turn(x - c)) for c in callers) > far for x in b)


def sets(R, far=FAR, gap=GAP):
    """[(week, others in the recording with slow clicks, others in each control)]"""
    t = np.array([r[1] for r in R])
    out = []
    for n, m, b, callers, _ in R:
        if callers:
            g = abs(t - m)
            k = [j for j in np.flatnonzero((g >= gap[0]) & (g <= gap[1]) & (g % 60 == 0)) if not R[j][3]]
            if k:
                out.append((n.split(".")[0] + str(m // 10080), outside(b, callers, far), [outside(R[j][2], callers, far) for j in k]))
    return out


def odds(M, weight=None):
    """log odds of slow clicks for each other whale, sets padded to one length"""
    x = np.full((len(M), 1 + max(len(c) for _, _, c in M)), np.nan)
    for i, (_, a, c) in enumerate(M):
        x[i, :len(c) + 1] = [a, *c]
    ok, x = np.isfinite(x), np.nan_to_num(x)
    w = np.ones((1, len(M))) if weight is None else weight
    b = np.zeros(len(w))
    for _ in range(25):
        e = np.where(ok, np.exp(np.clip(b[:, None, None] * x, -30, 30)), 0)
        s = e.sum(2)
        mean = (e * x).sum(2) / s
        var = (e * x * x).sum(2) / s - mean ** 2
        b = b + np.clip((w * (x[:, 0] - mean)).sum(1) / np.maximum((w * var).sum(1), 1e-9), -1, 1)
    return b


def interval(M, draws=2000):
    week = np.unique([m[0] for m in M], return_inverse=True)[1]
    n = week.max() + 1
    rng = np.random.default_rng(0)
    b = np.concatenate([odds(M, np.array([np.bincount(rng.integers(n, size=n), minlength=n)[week] for _ in range(100)], float)) for _ in range(draws // 100)])
    return np.exp(odds(M)[0]), *np.exp(np.percentile(b, [2.5, 97.5])), n


def score(seasons):
    R = [read(s) for s in seasons]
    print(" and ".join(seasons))
    print("  whales with usual clicks in the recording, and the share of recordings with slow clicks")
    n = np.array([len(r[2]) for q in R for r in q if r[4] > 400])
    y = np.array([len(r[3]) > 0 for q in R for r in q if r[4] > 400])
    print("   " + "  ".join(f"{k}{'+' if k == 6 else ''}: {y[g].mean():.1%} of {g.sum()}" for k in range(1, 7) for g in [(n == k) | ((k == 6) & (n > 6))]))
    for name, far, gap in (("decides", FAR, GAP), ("60 degrees", 60, GAP), ("15 degrees", 15, GAP), ("1 hour only", FAR, (60, 60)), ("2 to 6 hours", FAR, (120, 360))):
        M = [m for q in R for m in sets(q, far, gap)]
        e, lo, hi, weeks = interval(M)
        verdict = "" if name != "decides" else "  NO AUDIENCE EFFECT" if hi < LIMIT and lo <= 1 else "  AUDIENCE EFFECT" if lo > 1 else "  undecided"
        print(f"  {name:12s} odds for each other whale x{e:.2f} ({lo:.2f} to {hi:.2f}), {len(M)} recordings with {np.mean([m[1] for m in M]):.2f} others, controls {np.mean([np.mean(m[2]) for m in M]):.2f}, {weeks} weeks{verdict}")


def power(seasons, trials=200):
    """In each set the caller is moved to one of its recordings, chosen with the given odds for each other whale"""
    M = [m for s in seasons for m in sets(read(s))]
    rng = np.random.default_rng(1)
    for true in (1.0, 1.15, 1.25, 1.5):
        out = []
        for _ in range(trials):
            Q = []
            for w, a, c in M:
                x = np.array([a, *c], float)
                p = true ** x
                i = rng.choice(len(x), p=p / p.sum())
                Q.append((w, x[i], list(np.delete(x, i))))
            out.append(interval(Q, 200)[:3])
        e, lo, hi = np.array(out).T
        print(f"  true odds x{true:.2f}: found x{np.median(e):.2f}, called no effect in {np.mean((hi < LIMIT) & (lo <= 1)):.0%}, effect in {np.mean(lo > 1):.0%}")


# ------------------------------------------------------------------ are slow clicks missed in a crowd?
def clicks(a):
    path, cal = a
    z = np.load(path)
    d, u = slow.lander.directions(z["d"], cal, 11.8)
    return np.stack([d[:, 0].astype(float), slow.lander.azel(u, cal["up"])[0], d[:, 1], d[:, 9]], 1), len(z["noise"])


def planted(a):
    path, cal, heard, rows, seed = a
    X, seconds = clicks((path, cal))
    rng, out = np.random.default_rng(seed), []
    for q, c in rows:
        q = q.copy()
        length = np.ptp(q[:, 0])
        q[:, 0] += rng.uniform(0, max(seconds - length - 1, 1)) - q[0, 0]
        Z = np.concatenate([X, q])
        Z = Z[np.argsort(Z[:, 0], kind="stable")]
        hit = any(abs(slow.turn(v[5] - c)) < 10 and v[0] < q[-1, 0] and v[1] > q[0, 0] for v in slow.bouts(*Z.T))
        out.append((outside(heard, [c], 15), hit))
    return out


def plant(args):
    for work, season in zip(args[::2], args[1::2]):
        cal = {k: np.array(v) for k, v in json.loads((slow.HERE / "array.json").read_text())[season].items()}
        at = lambda n: Path(work) / "clicks" / f"{n}.npz"
        R = [r for r in read(season) if len(r[2])]
        rng = np.random.default_rng(1)
        rows = []
        for r in csv.DictReader(open(slow.HERE / f"{season}-bouts.csv")):
            X, _ = clicks((at(r["recording"]), cal))
            k = (X[:, 0] > float(r["begin"]) - .1) & (X[:, 0] < float(r["end"]) + 1) & (abs(slow.turn(X[:, 1] - float(r["bearing"]))) < 6)
            rows.append((X[k], float(r["bearing"])))
        free = [r for r in R if not r[3]]
        jobs = [(at(free[i][0]), cal, free[i][2], [rows[j] for j in rng.integers(len(rows), size=6)], int(i)) for i in rng.permutation(len(free))[:900]]
        with Pool(4) as p:
            O = np.array([o for q in p.map(planted, jobs, chunksize=10) for o in q], float)
        print(f"{season}: {len(O)} rows of slow clicks planted, {O[:, 1].mean():.0%} found. By others in the recording: "
              + ", ".join(f"{k}{'+' if k == 6 else ''}: {O[g, 1].mean():.0%} of {g.sum()}" for k in range(7) for g in [(O[:, 0] == k) | ((k == 6) & (O[:, 0] > 6))]))


if __name__ == "__main__":
    {"plant": plant, "score": score, "power": power}[sys.argv[1]](sys.argv[2:])
