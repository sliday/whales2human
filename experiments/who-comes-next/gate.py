"""Planted-data gate. Uses only the real dates, seasons and unit day shares.
usage: gate.py TABLE WORLD RUNS SEED"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import numpy as np
from common import *

dates, rows = load(sys.argv[1]); world, runs, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
real = [named(r) for r in rows]; seas = seasons(dates)
SR = [[i for i in range(len(dates)) if seas[i] == s] for s in range(seas[-1] + 1)]
RES = [sorted(set().union(*[real[i] for i in r])) for r in SR]
share = {u: min(.9, sum(u in x for x in real) / sum(len(SR[s]) for s in range(len(SR)) if u in RES[s]) / .6) for u in NAMED}
arrive = {u: min(.5, max(.01, share[u] * .4 / (1 - share[u]))) for u in NAMED}
four = {u: NAMED.index(u) // 4 for u in NAMED}
ODDS = {"PAIR3": 3, "PAIR5": 5, "PAIR10": 10}.get(world, 1)
KEEP = .9 if world == "IND-BOAT" else .6
block, trans = pairs(dates)


def simulate(rng):
    S = [frozenset()] * len(dates)
    for R, res in zip(SR, RES):
        n, L = len(R), max(1, round(len(R) / 2))
        win = [(a := int(rng.integers(0, n - L + 1)), a + L) for _ in range(3)]
        here = set() if world == "WINDOW" else {u for u in res if rng.random() < share[u]}
        prev = None
        for j, i in enumerate(R):
            for _ in range(0 if j == 0 else min(7, (dates[i] - dates[R[j - 1]]).days)):
                new = set()
                for u in res:
                    a = arrive[u]
                    if world == "WINDOW":
                        lo, hi = win[four[u]]; a = min(.9, 2 * a) if lo <= j < hi else 0
                    if ODDS > 1 and ((u == "A" and "FU" in here) or (u == "FU" and "A" in here)):
                        a = ODDS * a / (1 + (ODDS - 1) * a)
                    if rng.random() < (.6 if u in here else a):
                        new.add(u)
                here = new
            rec = set()
            if rng.random() >= .10:
                rec = {u for u in sorted(here) if rng.random() < .9}
                if len(rec) > 1 and rng.random() < KEEP:
                    rec = {prev} if prev in rec and rng.random() < .7 else {sorted(rec)[rng.integers(len(rec))]}
            prev = next(iter(rec)) if len(rec) == 1 else prev
            S[i] = frozenset(rec)
    return S


t1, t2, D = Counter(), Counter(), []
for r in range(runs):
    rng = np.random.default_rng([seed, r])
    S = simulate(rng)
    out = simple_rules(S, dates, block, trans, NAMED)
    p0 = max(np.mean([o[m] == S[o["b"]] for o in out]) for m in ("LAST_k", "MARKOV_k"))
    perm = rng.permutation(len(block)); cut = round(.8 * len(block))
    tr, te = [block[i] for i in perm[:cut]], [block[i] for i in perm[cut:]]
    pred = pair_k(S, tr, te, NAMED, Counter(s for a, _ in tr for s in S[a]))
    t1[t1_verdict(len(te), sum(p == S[b] for p, (_, b) in zip(pred, te)), p0)[0]] += 1
    ev = arrivals(S, dates); baseline(ev)
    d, lo, hi = interval(cases(ev, AFU), rng, 2000)
    t2[t2_verdict(d, lo, hi)] += 1; D.append(d)
print(f"{world:9s} seed {seed} runs {runs} | T1 {dict(t1)} | T2 {dict(t2)} | mean {np.mean(D):+.3f} sd {np.std(D):.3f}")
