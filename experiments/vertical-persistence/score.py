"""Compare fixed-minute predictions with their rivals on exactly the same risk sets."""

import sys
from pathlib import Path
from itertools import product
from collections import Counter
from scipy.optimize import linear_sum_assignment
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import landmarks as lm


def future(tr, t):
    i = int(t * 10)
    p = tr[0][i - 1 : i + 600]
    if len(p) != 601 or not np.isfinite(p).all() or np.max(abs(np.diff(p))) > 5:
        return
    z = np.median(p[1:].reshape(60, 10), axis=1)
    return np.lib.stride_tricks.sliding_window_view(z, 5).mean(1)


def result(data, repo, key="roles.csv", clean=False, slip=0, phase=0):
    marks, bad = lm.listing(data, key)
    lost = Counter()
    out = []
    for r in lm.rows(data, repo, key, clean, slip, phase):
        t, a, b = r["t"], r["a"], r["b"]
        u = t + r["off"]
        X = future(lm.sensor(data, repo, a), u)
        Y = future(lm.sensor(data, repo, b), t)
        if X is None or Y is None:
            lost[a] += 1
            continue
        x, y = r["x"][0], r["y"][0]
        r["decoy"] = int(bool(lm.coda(marks[a], u + 30, u + 59, bad if clean else set())))
        A = (X >= 30) & (X - x >= 20)
        B = (Y >= 30) & (Y - y >= 20)
        lag = A.argmax() - B.argmax()
        cut = 2 if r["primary"] else 10
        r["moves"] = int(A[-1]) + int(B[-1])
        r["lead"] = (
            ("A" if lag < -cut else "B" if lag > cut else "tie")
            if r["moves"] == 2
            else ("Aonly" if A[-1] else "Bonly" if B[-1] else "none")
        )
        gap = abs(X[-1] - Y[-1])
        r["change"] = gap - abs(x - y)
        r["out"] = {
            "shallow": int(r["moves"] == 2),
            "safe": int(r["moves"] == 2),
            "near": int(gap >= 30),
            "apart": int(gap <= 10),
        }
        out.append(r)
    return out, lost


def match(R):
    def scale(r):
        return np.r_[r["x"][:4], r["y"][:4]] / np.tile([10, 0.25, 10, 10], 2)

    s = [r for r in R if r["mark"]]
    j = [r for r in R if not r["mark"]]
    if not s or not j:
        return []
    dist = np.array(
        [
            [
                np.mean((scale(x) - scale(y)) ** 2) ** 0.5
                if abs(x["t"] - y["t"]) >= 120
                else np.inf
                for y in j
            ]
            for x in s
        ]
    )
    ix, jx = linear_sum_assignment(np.where(dist <= 1.5, dist, 10000.0))
    return [(s[i], j[k], dist[i, k]) for i, k in zip(ix, jx) if dist[i, k] <= 1.5]


def paircheck(z, rule):
    return [int(z[0]["out"][rule]), int(z[1]["out"][rule]), z[2]]


def tally(R, rule, col="mark"):
    return tuple(
        (sum(r["out"][rule] for r in R if r[col] == state), sum(r[col] == state for r in R))
        for state in (1, 0)
    )


def rot(R, rule, rng):
    m = np.array([r["mark"] for r in R])
    y = np.array([r["out"][rule] for r in R])
    if len(set(m)) < 2:
        return
    starts = np.r_[0, rng.integers(len(m), size=999)]
    mm = m[(np.arange(len(m))[None, :] + starts[:, None]) % len(m)]
    return mm @ y / m.sum() - (1 - mm) @ y / (len(m) - m.sum())


def report(data, rule, primary):
    z = [r for r in data if r["primary"] == primary and r[rule]]
    print("risk", rule, "primary", primary, "overall", tally(z, rule))
    rng = np.random.default_rng(2028)
    rotas = []
    matches = []
    for a in lm.clocks:
        R = [r for r in z if r["a"] == a]
        if not R:
            continue
        u = rot(R, rule, rng)
        if u is not None:
            rotas.append((a, u))
        M = match(R)
        x = np.array([paircheck(pair, rule) for pair in M]).reshape(-1, 3)
        print(a, tally(R, rule), "match n and sums", len(M), x.sum(0).round(3))
        if M:
            matches.append((a, x))
    print("earlier, later, wearer", *(tally(z, rule, c) for c in ["early", "decoy", "own"]))
    for k in [1, 0]:
        sub = [r for r in z if r["mark"] == k]
        if not sub:
            continue
        print(
            "mark",
            k,
            "lead",
            dict(Counter(r["lead"] for r in sub)),
            "mean, median change",
            np.round(
                [np.mean([r["change"] for r in sub]), np.median([r["change"] for r in sub])], 3
            ),
        )
    for key in ["agree", "fast", "early", "own"]:
        q = [r for r in z if r["mark"] and r[key] >= 0]
        print(key, tally(q, rule, key))
    if rotas:
        obs = np.mean([v for a, v in rotas], 0)
        print(
            "date avg, shifted abs tail >=",
            obs[0],
            np.sum(abs(obs[1:]) >= abs(obs[0])),
            "ties within 1e-12",
            np.sum(abs(obs[1:]) + 1e-12 >= abs(obs[0])),
            np.quantile(obs[1:], [0.025, 0.5, 0.975]),
        )
        for a, u in rotas:
            print(
                "date",
                a,
                u[0],
                "omit",
                np.mean([v[0] for b, v in rotas if a != b]) if len(rotas) > 1 else "NA",
            )
        for names in [("119a", "091a"), ("114a", "100a")]:
            other = [v[0] for a, v in rotas if a not in names]
            if other:
                print("drop repeated group", names, np.mean(other))
    if matches:
        xy = np.vstack([v for a, v in matches])
        d = np.array([np.mean(v[:, 0] - v[:, 1]) for a, v in matches])
        flips = np.array(list(product([-1, 1], repeat=len(d)))) @ d
        print(
            "matched n, counts, distance, pooled, equal-day, sign tail",
            len(xy),
            xy[:, :2].sum(0),
            np.median(xy[:, 2]),
            np.mean(xy[:, 0] - xy[:, 1]),
            d.mean(),
            np.sum(abs(flips) >= abs(sum(d))),
            len(flips),
        )
        for a, v in matches:
            print(
                "omit match",
                a,
                np.mean([np.mean(q[:, 0] - q[:, 1]) for b, q in matches if b != a])
                if len(matches) > 1
                else "NA",
            )
    else:
        print("no matches")


def sensitivity(R, name):
    for primary in [True, False]:
        z = [r for r in R if r["primary"] == primary]
        print(
            name,
            primary,
            *(
                tally([r for r in z if r[rule]], rule)
                for rule in ["safe", "shallow", "near", "apart"]
            ),
        )


if __name__ == "__main__":
    d, repo = map(Path, sys.argv[1:3])
    R, lost = result(d, repo)
    print("censored", lost)
    for primary in [True, False]:
        for rule in ["safe", "shallow", "near", "apart"]:
            report(R, rule, primary)
    sensitivity(R, "main")
    sensitivity(
        [dict(r, mark=max(r["mark"], r["bmark"])) for r in R if r["a"] != "061b"], "either"
    )
    sensitivity(
        [dict(r, mark=min(r["mark"], r["bmark"])) for r in R if r["a"] != "061b"], "both"
    )
    for opt in (
        [{"phase": p} for p in [15, 30, 45]]
        + [{"key": "dialogues.csv"}, {"clean": True}]
        + [{"slip": s} for s in [-10, -5, -1, 1, 5, 10]]
    ):
        Z, c = result(d, repo, **opt)
        sensitivity(Z, str(opt))
