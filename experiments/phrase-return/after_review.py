"""Checks asked for in review of #2358, after the score was known. Not part of the plan's rule. stretch.py holds the third one.

Usage: python3 -I after_review.py S19A.csv S02.csv dominica | conversation | overwrite RUNS_PER_PHRASE      (needs numpy and pandas)
"""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collections import Counter, defaultdict
import numpy as np
import pandas as pd
import score as S


def catch(reader, path):
    """The reader's own runs, before triples are taken: (calls, date, group)."""
    keep, old = [], S.triples
    S.triples = lambda run, day, group: keep.append((list(run), day, group)) or []
    try: reader(path)
    finally: S.triples = old
    return keep


def show(name, T, near, apart, seed=1, draws=1000):
    r, null, p, *_ = S.test(T, near, apart, seed, draws); print(f"{name}: {len(T)} runs, returns {r}, shuffled {null.mean():.1f} ({np.quantile(null, .025):.0f} to {np.quantile(null, .975):.0f}), p {p:.4f}", flush=True)


what = sys.argv[3]
if what == "conversation":   # caller numbers start again in each conversation (#2595): file and number both get the column Bout
    d = pd.read_csv(sys.argv[1], low_memory=False); talk = ":" + d.Bout.astype(str); d["REC"] = d.REC.astype(str) + talk; d["Whale"] = (d.Whale.astype(str) + talk).where(d.Whale.notna())
    sys.argv[1] = str(Path(tempfile.mkdtemp()) / "by-conversation.csv"); d.to_csv(sys.argv[1], index=False); what = "dominica"
if what == "dominica":
    T, near, _ = S.dominica(sys.argv[1]); show("any other day, callers mixed (as first published)", T, near, 0); show("over 30 days, callers mixed", T, near, 30)
    d = pd.read_csv(sys.argv[1], low_memory=False)
    U = []   # the same runs, with the caller in the cell: codas trade only inside one caller's calls of one recording
    old = S.triples; tag = [0]
    def named(run, day, group):
        tag[0] += 1; return [dict(t, who=who_of[t["pos"], t["date"]]) for t in old(run, day, group)]
    q = d.assign(day=d.Date.map(S.day_of)); who_of = {(t, x.toordinal()): str(w) for t, x, w in zip(q.TsTo, q.day, q.Whale)}
    S.triples = named; U = S.dominica(sys.argv[1])[0]; S.triples = old
    base = S.cells
    def own(T, near):
        g = defaultdict(list)
        for i, t in enumerate(T): g[t["group"], t["date"], t["who"], t["b"], int(t["pos"] // near)].append(i)
        return [v for v in g.values() if len(v) > 1]
    S.cells = own; show("any other day, inside one caller", U, near, 0); show("over 30 days, inside one caller", U, near, 30); S.cells = base
else:
    R = catch(S.pacific, sys.argv[2]); every = sys.argv[4]; n0 = sum(len(S.triples(*r)) for r in R); hit, ps = 0, []
    for s in range(20):
        rng = np.random.default_rng(500 + s); runs = [(list(r), d, g) for r, d, g in R]; types = defaultdict(Counter); clicks = {}
        for r, d, g in runs:
            for _, k, m in r: types[g][k] += 1; clicks[k] = m
        phrase = {g: [str(x) for x in rng.choice([k for k, _ in v.most_common(10)], 3, replace=False)] for g, v in types.items()}
        places = [(i, j) for i, (r, _, _) in enumerate(runs) for j in range(len(r) - 2)]
        if every == "date":
            by = defaultdict(list); [by[runs[i][2], runs[i][1]].append((i, j)) for i, j in places]; take = [v[rng.integers(len(v))] for v in by.values()]
        else: take = [places[i] for i in rng.choice(len(places), round(n0 / int(every)), replace=False)]
        for i, j in take:
            r, _, g = runs[i]
            for k in range(3): r[j + k] = (r[j + k][0], phrase[g][k], clicks[phrase[g][k]])
        T = [t for r in runs for t in S.triples(*r)]; p = S.test(T, S.NEAR_N, 30, s, 99)[2]; ps.append(p); hit += p <= .025
    print(f"one fixed phrase a clan written over three neighbouring calls, {'once every clan date' if every == 'date' else 'one per ' + every + ' runs'}: {len(take)} places, found {hit} of 20, median p {np.median(ps):.2f}")
