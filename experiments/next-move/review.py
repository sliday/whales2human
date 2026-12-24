"""After the review of #1577 by @yesetsissenov, with the last depth held through the gap of sw15_091a. review.py S06 retag.csv"""
import json
import sys
from pathlib import Path

import numpy as np

import gap  # noqa: F401  repairs next_move.Whale
import checks
import next_move as m
import whose as w

WIDTH = 60


def listeners(D, C, model):
    """each whale once: every 10 s of its rests while a tagged companion is on record"""
    T = m.table(D, model, "leave")
    out = []
    for x in sorted({r["pair"][0] for r in T}):
        seen = np.unique(np.concatenate([r["t"] for r in T if r["pair"][0] == x]))
        X, y, t, n = m.rows(D[x], "leave")
        k = np.isin(t, seen)
        z = np.nan_to_num(D[x].z)
        i = np.arange(len(z))
        under = i - np.maximum.accumulate(np.where(z >= m.SURFACE, i, -10**6))      # seconds since the whale was last at 10 m or deeper
        out.append({"tag": x, "date": x[:8], "y": y[k], "t": t[k], "age": np.exp(X[k, 1]), "z": z[t[k] - D[x].t0], "under": under[t[k] - D[x].t0], "coda": m.heard(C[x[:8]], t[k])})
    return out


def expected(L, joint=True, depth=False):
    """departures after a coda at the rate of all rests of the same date and age, and the chance of none"""
    go = [(r["date"], r["tag"], t) for r in L for t in r["t"][r["y"] > 0]]
    pair = {(x, t) for d, x, t in go if any(d == e and x != u and abs(t - s) < 60 for e, u, s in go)}
    mean, none = 0, 1.
    for d in {r["date"] for r in L}:
        R = [r for r in L if r["date"] == d]
        key = np.concatenate([r["age"] // WIDTH + (1000 * np.digitize(r["under"], [1, 60, 180, 420]) if depth else 0) for r in R])
        y = np.concatenate([r["y"] * np.array([joint or (r["tag"], t) not in pair for t in r["t"]]) for r in R])
        h = np.concatenate([r["coda"] for r in R]) > 0
        for b in set(key[h]):
            rate, k = y[key == b].mean(), (h & (key == b)).sum()
            mean, none = mean + rate * k, none * (1 - rate) ** k
    return f"{mean:.1f} expected, 0 seen, chance of none {none:.3f}"


def main():
    model = json.loads(Path(m.__file__).with_name("model.json").read_text())
    D = m.dominica(sys.argv[1])
    C = m.codas(sys.argv[2], D)
    L = listeners(D, C, model)
    print("moments within a minute after a coda, by date:", {d: int(sum(r["coda"].sum() for r in L if r["date"] == d)) for d in sorted(C)})
    print(f"  of these the whale was at 10 m or deeper in {int(sum((r['coda'] * (r['z'] >= 10)).sum() for r in L))} of {int(sum(r['coda'].sum() for r in L))}; departures in any {int(sum((r['coda'] * r['y']).sum() for r in L))}")
    print("rests of the same date and age:", expected(L))
    print("  without joint departures:", expected(L, False))
    print("  also alike in the time since last at 10 m or deeper:", expected(L, True, True))
    w.start(*sys.argv[1:3])
    print("another whale's coda while the wearer is silent, without 061c, whose own codas are unknown")
    for r in w.G["T"]:
        if r["pair"][0] == "sw15_061c":                                # never counted as silent
            r["codas"] = r["codas"] | {"the whale's own": np.sort(r["t"]).astype(float)}
    for a in ((60, "slid"), (60, "inside the rest"), (120, "slid"), (120, "inside the rest")):
        print(checks.silent(a))


if __name__ == "__main__":
    main()
