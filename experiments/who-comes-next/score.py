"""T1 and T2 with sensitivity checks. usage: score.py TABLE"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import numpy as np
from common import *

dates, rows = load(sys.argv[1]); RULES = ["LAST", "ZERO", "FREQ_k", "LAST_k", "MARKOV_k"]
S = [states(r) for r in rows]; block, trans = pairs(dates)
print("state counts per day", sorted(Counter(map(len, S)).items()), "| block", len(block), "transitions", len(trans))


def t1(S, block, trans, names, label, show=True, **kw):
    res = {}
    for tag, use in (("block", block), ("all", trans)):
        out = simple_rules(S, dates, use, trans, names, **kw)
        ok = {m: np.array([o[m] == S[o["b"]] for o in out]) for m in RULES}
        hard = np.array([S[o["b"]] != S[o["a"]] and len(S[o["b"]]) > 0 for o in out])
        p0 = max(ok["LAST_k"].mean(), ok["MARKOV_k"].mean())
        ph = max(ok["LAST_k"][hard].mean(), ok["MARKOV_k"][hard].mean())
        res[tag] = (out, ok, hard, p0)
        print(f"\nT1 {label} / {tag}: " + " ".join(f"{m} {v.sum()}/{len(v)}={v.mean():.3f}" for m, v in ok.items()))
        print("   p0 %.3f -> %s q1 %.4f q10 %.4f q200 %.4f" % (p0, *t1_verdict(72, 49, p0)))
        print("   hard %d: " % hard.sum() + " ".join(f"{m} {v[hard].sum()}" for m, v in ok.items())
              + " | ph %.3f -> %s q1 %.4f q10 %.4f q200 %.4f" % (ph, *t1_verdict(33, 8, ph)))
    return res


R = t1(S, block, trans, STATES, "main")
out, ok, hard, p0 = R["block"]
for k in range(7):
    m = np.array([len(S[o["b"]]) == k for o in out])
    if m.any():
        print(f"   k={k} n={m.sum()} " + " ".join(f"{r} {ok[r][m].sum()}" for r in RULES))
print("network for comparison: train .521, all 358 .553, test .681")
rng = np.random.default_rng(1)
best = max(("LAST_k", "MARKOV_k"), key=lambda r: ok[r].mean())
sub = np.array([ok[best][rng.choice(len(out), 72, replace=False)].sum() for _ in range(10000)])
print(f"random 72 of the block pairs, {best}: median {np.median(sub)/72:.3f}, range 2.5-97.5% {np.percentile(sub,[2.5,97.5])/72}, share >= 49: {(sub>=49).mean():.4f}")
yr = np.array([dates[o["b"]].year for o in out])
loo = [ok[best][yr != y].mean() for y in sorted(set(yr))]
print(f"leave one year out: {min(loo):.3f} to {max(loo):.3f}")
t1(S, block, trans, STATES, "k from today", k_from="today")
t1([states(r, unk_only=True) for r in rows], block, trans, STATES, "UNK column only")
t1([states(r, merge=True) for r in rows], block, trans, sorted(set(STATES) - {"F", "U", "F&U"} | {"FU"}), "F,U merged")
t1(S, *pairs(dates, 2), STATES, "gap of two days")
kr = np.random.default_rng(2)
t1(S, block, trans, STATES, "k wrong by 1 on a fifth of days",
   kfun=lambda k: max(0, k + (0 if kr.random() >= .2 else kr.choice([-1, 1]))))

n = 0; tot = 0; mk = 0
for Y in sorted(set(yr)):
    tr = [(a, b) for a, b in trans if dates[b].year != Y]; te = [(a, b) for a, b in block if dates[b].year == Y]
    days = Counter(s for i in range(len(S)) if dates[i].year != Y for s in S[i])
    n += sum(p == S[b] for p, (_, b) in zip(pair_k(S, tr, te, STATES, days), te)); tot += len(te)
print(f"\nPAIR_k (cross-unit learner), held-out years: {n}/{tot}={n/tot:.3f}; MARKOV_k {ok['MARKOV_k'].mean():.3f} LAST_k {ok['LAST_k'].mean():.3f}")

# ---- T2: the gate failed (results/gate.txt), so the plan forbids scoring it.
sys.exit()
N = [named(r) for r in rows]


def t2(ev, links, label, filt=None):
    cs = [c for c in cases(ev, links) if filt is None or filt(c)]
    if len({c[0] for c in cs}) < 2:
        print(f"{label}: {len(cs)} cases"); return
    d, lo, hi = interval(cs, np.random.default_rng(3))
    print(f"{label}: n {len(cs)}, {len({c[0] for c in cs})} years, arrived {sum(c[4]['y'][c[4]['cand'].index(c[3])]>0 for c in cs)}, excess {d:+.3f} [{lo:+.3f}, {hi:+.3f}] {t2_verdict(d, lo, hi)}")
    return cs


ev = arrivals(N, dates); baseline(ev)
print(f"\nT2 arrival transitions {len(ev)}, arrivals {sum(len(e['arr']) for e in ev)}, with a named unit today {sum(bool(e['x']) for e in ev)}")
cs = t2(ev, AFU, "A<->FU")
t2(ev, AFU[:1], "A->FU"); t2(ev, AFU[1:], "FU->A")
v = [np.mean([c[1] for c in cs if c[0] != y]) for y in sorted({c[0] for c in cs})]
print(f"leave one year out {min(v):+.3f} to {max(v):+.3f}")
t2(ev, AFU, "partner also absent the day before", lambda c: c[4]["i"] > 0 and (dates[c[4]["i"]] - dates[c[4]["i"] - 1]).days == 1 and c[3] not in N[c[4]["i"] - 1])
for X in ("A", "FU"):
    for Q in NAMED:
        if Q not in ("A", "FU"):
            t2(ev, [(X, Q)], f"decoy {X}->{Q}")
rd = [dates[0] + (dates[-1] - d) for d in reversed(dates)]
re_ = arrivals(N[::-1], rd); baseline(re_)
t2(re_, AFU, "time reversed (years are mirrored)")
