"""Two tagged whales on one clock: when one hunts faster than it usually does, does the other too, in the hunt that overlaps?

    same_hunt.py CLALL TAGS --planted | --rehearse | --score
"""
import sys
import numpy as np
from itertools import combinations
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("day_pace", Path(__file__).with_name("day_pace.py")); d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)

# seconds to add to the time of each tag, from companion-stop of T-1229 (@gulldan)
CLOCK = [{"sw14_119a": 0, "sw14_119b": 1870.17}, {"sw15_061b": 0, "sw15_061c": 3833.84}, {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84}, {"sw15_078c": 2466.84, "sw15_078d": 3053.39},
         {"sw15_090a": 0, "sw15_090b": 1449.72}, {"sw15_091a": 0, "sw15_091b": 2011.47}, {"sw18_140a": 0, "sw18_140b": 2093.46}, {"sw21_215a": 0, "sw21_215b": 13570.05},
         {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055}]


def pairs(rows):
    """For every pair: (pace of the hunt of one, pace of the hunt of the other), hunts that share ten minutes or more, at equal depth."""
    who = np.array([r[0] for r in rows]); y, x = (np.array([r[i] for r in rows]) for i in (2, 3)); X = np.c_[x - 6, (x - 6) ** 2]
    tags = np.unique(who); at = np.searchsorted(tags, who); m = lambda V: V - np.array([V[at == i].mean(0) for i in range(len(tags))])[at]
    e = y - X @ np.linalg.lstsq(m(X), m(y), rcond=None)[0]
    hunts = {}
    for r, v in zip(rows, e):
        hunts.setdefault(r[0], {}).setdefault(r[1], []).append((r[4], v))
    out = []
    for g in CLOCK:
        for a, b in combinations(g, 2):
            got = []
            for h in hunts.get(a, {}).values():
                for k in hunts.get(b, {}).values():
                    p, q = np.array(h) + [g[a], 0], np.array(k) + [g[b], 0]; lo, hi = max(p[0, 0], q[0, 0]), min(p[-1, 0], q[-1, 0])
                    if hi - lo >= 600:
                        u, w = p[(p[:, 0] >= lo - 30) & (p[:, 0] <= hi + 30), 1], q[(q[:, 0] >= lo - 30) & (q[:, 0] <= hi + 30), 1]
                        if len(u) >= 8 and len(w) >= 8:
                            got.append((u.mean(), w.mean()))
            if len(got) >= 4:
                out.append((a, b, np.array(got)))
    return out


def score(P, order=None):
    num = da = db = 0
    for i, (_, _, v) in enumerate(P):
        a, b = v[:, 0] - v[:, 0].mean(), v[:, 1] - v[:, 1].mean()
        b = b if order is None else b[order[i]]
        num += a @ b; da += a @ a; db += b @ b
    return num / np.sqrt(da * db)


def test(P, rng, n=999):
    got = score(P); null = np.array([score(P, [rng.permutation(len(v)) for _, _, v in P]) for _ in range(n)])
    return got, (1 + (null >= got - 1e-12).sum()) / (n + 1)


if __name__ == "__main__":
    P = pairs(d.minutes(*sys.argv[1:3])[0]); rng = np.random.default_rng(3)
    print(len(P), "pairs on", len({a[:-1] for a, _, _ in P}), "days,", sum(len(v) for *_, v in P), "hunts that overlap:", [(a, b[-1], len(v)) for a, b, v in P])
    if "--planted" in sys.argv:
        for r in (0, .3, .5, .7):
            hit = []
            for _ in range(200):
                Q = []
                for a, b, v in P:
                    c = np.c_[v[:, 0] - v[:, 0].mean(), (v[:, 1] - v[:, 1].mean())[rng.permutation(len(v))]]; s = c.std(0) + 1e-9; z = rng.standard_normal(len(v))[:, None]
                    Q.append((a, b, (np.sqrt(1 - r) * c / s + np.sqrt(r) * z) * s))
                hit.append(test(Q, rng, 199)[1] <= .05)
            print(f"  a shared part of {r}: found in {np.mean(hit):.0%}", flush=True)
    if "--rehearse" in sys.argv or "--score" in sys.argv:
        if "--rehearse" in sys.argv:
            P = [(a, b, np.c_[v[:, 0], v[rng.permutation(len(v)), 1]]) for a, b, v in P]; print("REHEARSAL, the hunts are shuffled")
        got, p = test(P, rng, 4999); print(f"NO VOTE. Paces of two whales from hunt to hunt: r {got:+.2f}, one-sided p {p:.4f}")
        print("    pair by pair:", ", ".join(f"{a}/{b[-1]} {np.corrcoef(v.T)[0, 1]:+.2f}" for a, b, v in P))
