"""Do the killer whales of 2020 lie on their right side at depth too? See plan.md.

Usage: python3 -I score.py case_study_2_data.csv case_study_1_data.csv --count | --real      (NumPy)
"""
import csv
import datetime
import itertools
import sys

import numpy as np


def load(table, names):
    """rows (whale, dive, depth, roll in degrees). The name of the whale is that of the dive of the first table that begins within 5 s"""
    start = {}
    for x in csv.DictReader(open(names)):
        t = datetime.datetime.fromisoformat(x["stime"]).replace(tzinfo=datetime.timezone.utc).timestamp()
        start.setdefault(x["ID"].rstrip("ab"), []).append(t)
    dives = {}
    for x in csv.DictReader(open(table)):
        dives.setdefault(int(x["ID"]), []).append((float(x["stime"]), float(x["ad"]), float(x["rajp"])))
    near = {d: {w: min(abs(v[0][0] - t) for t in s) for w, s in start.items()} for d, v in dives.items()}
    sure = {d: min(m, key=m.get) for d, m in near.items() if sorted(m.values())[1] > 30}
    out = []
    for d, v in dives.items():
        # dives of a deployment are numbered in one run, so of the whales that fit an unsure one goes to the one with the nearest number
        fits = [w for w in near[d] if near[d][w] < 5]
        w = sure.get(d) or min(fits, key=lambda w: min([abs(e - d) for e in sure if sure[e] == w] or [1e9]))
        assert near[d][w] < 5, (d, w)
        out += [(w, d, z, np.degrees(r)) for _, z, r in v]
    return out


def shares(rows, lo=45, hi=135, deep=30, least=10):
    out = {}
    for w in sorted({r[0] for r in rows}):
        r = np.array([x[3] for x in rows if x[0] == w and x[2] > deep and lo < abs(x[3]) < hi])
        if len(r) >= least:
            out[w] = np.mean(r > 0), len(r)  # CATS tools: plus is the RIGHT side
    return out


def flips(x):
    x = np.array(x) - .5
    z = np.array(list(itertools.product((1, -1), repeat=len(x)))) @ x
    return np.mean(z >= x.sum() - 1e-12)


if __name__ == "__main__":
    rows = load(*sys.argv[1:3])
    n = shares(rows)
    print(f"{len({r[1] for r in rows})} dives of {len({r[0] for r in rows})} whales; with 10 windows or more on a side below 30 m: " + ", ".join(f"{w} {k}" for w, (_, k) in n.items()))
    if "--real" in sys.argv:
        for word, kw in (("THE VOTE, 45 to 135 degrees", {}), ("60 to 120 degrees", {"lo": 60, "hi": 120}), ("30 to 150 degrees", {"lo": 30, "hi": 150}), ("deeper than 100 m", {"deep": 100})):
            s = shares(rows, **kw)
            x = [v for v, _ in s.values()]
            print(f"{word}: on the RIGHT side {100 * np.mean(x):.0f}% ({len(x)} whales, over half in {sum(v > .5 for v in x)}), exact one-sided p {flips(x):.4f}; " + ", ".join(f"{w} {100 * v:.0f} ({k})" for w, (v, k) in s.items()))
