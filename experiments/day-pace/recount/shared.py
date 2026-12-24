"""Stretches where both tags of a pair list the SAME clicks: K gaps in a row equal within TOL, lag within +-LAG s.
Chance level: the same search with B moved by +-60, +-90 s. Then the score without those minutes / hunts."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, recount as R
K, TOL, LAG = 8, .015, 3.
tags = R.used(); Z = np.load(R.P('minutes.npz')); M = {g: Z[g] for g in tags}
D = np.load(R.P('clicks.npz')); nm = list(D['names'])
CL = {}
def cl(g):
    if g not in CL:
        k = D['code'] == nm.index(g); CL[g] = R.clean(g, D['t'][k], D['z'][k])[0]
    return CL[g]
def match(ta, tb):
    """mark clicks of A and of B standing in a run of K+1 clicks with equal gaps"""
    ga, gb = np.diff(ta), np.diff(tb); ma = np.zeros(len(ta), bool); mb = np.zeros(len(tb), bool)
    WA = np.lib.stride_tricks.sliding_window_view(ga, K); WB = np.lib.stride_tricks.sliding_window_view(gb, K)
    lo = np.searchsorted(tb, ta[:len(WA)]-LAG); hi = np.searchsorted(tb, ta[:len(WA)]+LAG)
    for s in range(int((hi-lo).max())):
        i = np.flatnonzero(lo+s < np.minimum(hi, len(WB))); j = lo[i]+s
        ok = (np.abs(WA[i]-WB[j]) < TOL).all(1) & (WA[i].max(1) < 5)
        for q in range(K+1): ma[i[ok]+q] = True; mb[j[ok]+q] = True
    return ma, mb
bad = {g: np.zeros(0) for g in tags}   # tag times of clicks that also stand in the partner's list
for S in (R.SETA, R.SETB):
    for q in S:
        g = list(q)
        for i in range(len(g)):
            for j in range(i+1, len(g)):
                a, b = g[i], g[j]; ta, tb = cl(a)+q[a], cl(b)+q[b]
                ma, mb = match(ta, tb); ctl = np.mean([match(ta, tb+s)[0].sum() for s in (-90, -60, 60, 90)])
                bad[a] = np.union1d(bad[a], ta[ma]-q[a]); bad[b] = np.union1d(bad[b], tb[mb]-q[b])
                # minute since the start of the hunt of A
                rel = np.concatenate([(ta[x:y][ma[x:y]]-ta[x])/60 for x, y in R.hunts(ta)] or [np.zeros(0)])
                print('%s %s shared clicks %d (chance %.0f) of %d; by minute of the hunt <5: %d, 5-10: %d, later: %d' % (a, b, ma.sum(), ctl, ((ta > tb[0]) & (ta < tb[-1])).sum(), (rel < 5).sum(), ((rel >= 5) & (rel < 10)).sum(), (rel >= 10).sum()))
def drop(m, bt, lim):
    if not len(m): return m
    n = np.array([((bt >= t) & (bt < t+60)).sum() for t in m[:, 2]]); return m[n < lim]
H, bc, _ = R.hunt_table(M, tags)
for lim in (9, 25):
    M2 = {g: drop(M[g], bad[g], lim) for g in tags}
    print('minutes with %d+ shared clicks dropped: %d of %d in the listed whales' % (lim, sum(len(M[g])-len(M2[g]) for g in tags), sum(len(M[g]) for g in tags if len(bad[g]))))
    H2, bc2, _ = R.hunt_table(M2, tags, bc=bc)
    for s, S in (('A', R.SETA), ('B', R.SETB)): R.report(s, R.make_pairs(S, H2, verbose=False), H2, tags)
np.savez(R.P('shared.npz'), **{g: bad[g] for g in tags if len(bad[g])})
