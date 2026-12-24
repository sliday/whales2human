"""Reviewer's attacks on the study, with the study's own functions. Chosen after its score.

python3 -I review_attacks.py TABLES SMALL      (numpy only, about two minutes)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calls as C     # noqa: E402
import planted as L   # noqa: E402
import reply as R     # noqa: E402

tables, small = sys.argv[1:3]
Q = L.load(tables, small)                       # group, name, A, B, length
bc = [(n, A, B, 0.0, T) for g, n, A, B, T in Q if g in "BC"]
rng = np.random.default_rng(3)
pct = lambda r: "%.2f (%.2f to %.2f)" % (np.nanmedian(r), *np.nanpercentile(r, [2.5, 97.5]))   # noqa: E731

print("1. The study's own model of wrong labels, group by group: strangers, a share of calls given to the wrong one, 300 trials")
print("   'measured' = the share of labels that the study's level measure contradicts")
for g, err in (("B", .09), ("C", .04), ("D", .10), ("E", .43)):
    real = R.score([(n, A, B, 0.0, T) for h, n, A, B, T in Q if h == g], rng, draws=50)["ratio"]
    for name, e in (("no wrong labels", 0.0), ("2% wrong", .02), ("measured, %d%%" % round(100 * err), err)):
        r = []
        for _ in range(300):
            ps = []
            for n, A, B, lo, hi in L.strangers(Q, g, rng):
                a, b = rng.random(len(A)) < e, rng.random(len(B)) < e
                ps.append((n, L.order(np.vstack([A[~a], B[b]])), L.order(np.vstack([B[~b], A[a]])), lo, hi))
            r.append(R.score(ps, rng, draws=5)["ratio"])
        print("   %s  %-16s ratio %s   real %.2f, trials at or below it %.2f" % (g, name, pct(r), real, np.mean(np.array(r) <= real)))

print("\n2. Clear marks turned along each whale's own calls, so that they keep their runs. B and C, 1000 draws")
real = R.score(bc, rng, L.clear, draws=5)["ratio"]
r = []
for _ in range(1000):
    ps = []
    for n, A, B, lo, hi in bc:
        A, B = A.copy(), B.copy()
        for Z in (A, B):
            Z[:, 2] = np.roll(Z[:, 2], rng.integers(len(Z)))
        ps.append((n, A, B, lo, hi))
    r.append(R.score(ps, rng, L.clear, draws=5)["ratio"])
print("   ratio %s, at or below the real clear ratio %.2f: %.3f" % (pct(r), real, np.mean(np.array(r) <= real)))

print("\n3. Replies planted on top of the REAL shared minutes. B and C, one whale first moved by 8 to 16 s, 400 trials")
for p in (0, .05, .1, .2):
    z = []
    for _ in range(400):
        ps = []
        for n, A, B, lo, hi in bc:
            A = A.copy()
            A[:, :2] += rng.choice(R.shifts())
            if p:
                A, B = (lambda b: (L.answer(A, b, p, rng), b))(L.answer(B, A, p, rng))
            ps.append((n, A, B, lo, hi))
        s = R.score(ps, rng, L.clear, 200)
        z.append((s["ratio"], s["p"]))
    z = np.array(z)
    print("   %2d%% replies: ratio %s, the plan would say 'no reply seen' in %.2f of trials" % (
        100 * p, pct(z[:, 0]), ((z[:, 1] > .05) & (z[:, 0] < 1.19)).mean()))
