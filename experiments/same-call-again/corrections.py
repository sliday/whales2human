"""Corrections after the review of T-2637. Every line was chosen after the score. NumPy.
    python3 -I experiments/same-call-again/corrections.py TABLE

Uses score.py unchanged. The times at which a tag was on its whale come from
experiments/behaviour-labels/deployments.csv (T-1632).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as S  # noqa: E402

DRAWS = 2000
T13 = {14: 2.160, 13: 2.179, 12: 2.201, 11: 2.228, 10: 2.262}   # 97.5% points of Student t, by number of dates


def late(D, oth):
    """As score.py, but a call counts as an answer only if it starts after her first coda has ended."""
    X = D.design(oth)
    for col, (one, two) in enumerate((("a", "b"), ("p", "a"), ("b", "c"))):
        A, B = D.at[one], D.at[two]
        there = A[2] & B[2]
        for i in np.flatnonzero(there):
            t = oth[D.sess[i]][:, 0]
            X[i, col] = not np.any((t > A[1][i]) & (t < B[0][i] - S.JOINT))
    return X


def line(name, D, keep=None, design=None, full=False):
    rng = np.random.default_rng(S.SEED + 4)
    design = design or (lambda oth: D.design(oth))
    keep = np.ones(D.n, bool) if keep is None else keep
    X = design(D.oth)
    eff = D.weights(X, keep) @ D.y
    e, q = eff[0], eff[0] - eff[1:].mean()
    days = [d for d in D.days if (keep & (D.day == d)).any()]
    j = np.array([(D.weights(X, keep & (D.day != d)) @ D.y)[0] for d in days])
    m = len(j)
    se = np.sqrt((m - 1) / m * np.sum((j - j.mean()) ** 2))
    quiet = X[:, 0] == 1
    u, a = keep & quiet, keep & ~quiet
    print(f"{name}\n    {100 * e:+.1f} points, 95% by dates {100 * (e - T13[m] * se):+.1f} to {100 * (e + T13[m] * se):+.1f}"
          f" (Student t, {m} dates), with 1.96 {100 * (e - 1.96 * se):+.1f} to {100 * (e + 1.96 * se):+.1f}"
          f"; same type {int(D.y[u].sum())}/{u.sum()} unanswered, {int(D.y[a].sum())}/{a.sum()} answered")
    if full:
        null = np.array([D.weights(design(D.moved(rng)), keep) @ D.y for _ in range(DRAWS)])
        nq = null[:, 0] - null[:, 1:].mean(1)
        pe, pq, half = S.pvalue(null[:, 0], e), S.pvalue(nq, q), 1.96 * null[:, 0].std()
        e2 = (D.weights(X, keep & (D.day != S.BIG)) @ D.y)[0]
        print(f"    p {pe:.2f}; chance median {100 * np.median(null[:, 0]):+.1f}, half width {100 * half:.1f}"
              f"; neighbours {100 * eff[1]:+.1f} and {100 * eff[2]:+.1f}; beyond them {100 * q:+.1f}, p {pq:.2f}"
              f"; without 2 March {100 * e2:+.1f}; leaving out one date {100 * j.min():+.1f} to {100 * j.max():+.1f}"
              f"; the planned rule says: {S.verdict(e, q, pe, pq, e2, half)}")


D = S.Data(S.sessions(S.load(sys.argv[1])))
X = D.design(D.oth)
quiet, over = X[:, 0] == 1, X[:, 3:5].any(1)
line("as planned", D, full=True)

print("\n1. Was the tag on the whale?")
times = {r["tag"].replace("sw14_", "sw").replace("sw15_", "sw").replace("sw16_", "sw"): r
         for r in csv.DictReader(open(HERE.parent / "behaviour-labels" / "deployments.csv"))}
off = np.zeros(D.n, bool)
for tag in sorted({q[2].tag for q in D.pairs}):
    r = times.get(tag)
    if r is None:
        print("    no times for", tag)
        continue
    mine = np.array([q[2].tag == tag for q in D.pairs])
    bad = np.array([q[2].start < float(r["on_whale_s"] or 0) or q[3].start > float(r["off_whale_s"] or 1e9)
                    for q in D.pairs]) & mine
    if bad.any():
        print(f"    {tag}: {bad.sum()} of {mine.sum()} pairs outside {r['on_whale_s']} to {r['off_whale_s']} s"
              f"; unanswered {(bad & quiet).sum()}; same type {int(D.y[bad].sum())}")
    off |= bad
line(f"without these {off.sum()} pairs", D, ~off, full=True)

print("\n2. What counts as an answer?")
ends = late(D, D.oth)[:, 0] == 1
print(f"    answered pairs in which every such call began before her first coda had ended: {(~quiet & ends).sum()} of {(~quiet).sum()}")
o = [D.oth[k] for k in D.sess]
sound = np.array([np.any((z[:, 0] < q[3].start) & (z[:, 1] > q[2].start)) for z, q in zip(o, D.pairs)])
print(f"    unanswered pairs in which another whale's coda still sounds somewhere between her two starts: {(quiet & sound).sum()} of {quiet.sum()}")
line("answer = starts after the end of her first coda", D, design=lambda oth: late(D, oth), full=True)
line("the same, without the pairs of a loose tag", D, ~off, design=lambda oth: late(D, oth))

print("\n3. Where the 'no' does not hold")
line("only pairs without overlap", D, ~over, full=True)
line("first coda not 1+1+3", D, np.array([q[2].type != "1+1+3" for q in D.pairs]), full=True)

print("\n4. Could the test see 10 points there? (others moved in time, 2,000 trials a row)")
for name, keep in (("all pairs", np.ones(D.n, bool)), ("only pairs without overlap", None),
                   ("first coda not 1+1+3", np.array([q[2].type != "1+1+3" for q in D.pairs]))):
    # Overlap changes when the others are moved, so there the pairs are drawn at random to the same number.
    rng = np.random.default_rng(S.SEED + 5)
    W, W2, Q = [], [], []
    for _ in range(200):
        x = D.design(D.moved(rng))
        k = keep if keep is not None else ~x[:, 3:5].any(1)
        if keep is None:
            i = rng.permutation(np.flatnonzero(k))[:(~over).sum()]
            k = np.isin(np.arange(D.n), i)
        W.append(D.weights(x, k))
        W2.append(D.weights(x, k & (D.day != S.BIG)))
        Q.append(x[:, 0])
    W, W2 = np.array(W), np.array(W2)
    for d in (0, .10, -.10):
        r = []
        for _ in range(2000):
            j = rng.integers(200)
            r.append(S.judge(W, W2, j, S.plant(D.y, Q[j], d, rng)))
        print(f"    {name}, true {100 * d:+.0f}: {S.rates(r)}")
