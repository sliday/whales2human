import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, recount as R
tags = R.used(); Z = np.load(R.P('minutes.npz')); M = {g: Z[g] for g in tags}
H, bc, _ = R.hunt_table(M, tags); SETS = (('A', R.SETA), ('B', R.SETB))
print('== sw15_078 a,b,c,d as one group')
SB = [q for q in R.SETB if 'sw15_078c' not in q] + [{'sw15_078a':0,'sw15_078b':1224.22,'sw15_078c':2466.84,'sw15_078d':3053.39}]
R.report('B', R.make_pairs(SB, H, verbose=False), H, tags)
print('== right hunt against neighbouring hunt, same pairs and same couples of both')
for s, S in SETS:
    for sh in (-1, 1):
        r0, r1, w = [], [], []
        for a, b, c in R.make_pairs(S, H, verbose=False):
            k = (c[:,1]+sh >= 0) & (c[:,1]+sh < len(H[b]))
            if k.sum() < 4: continue
            x = H[a][c[k,0],2]; r0.append(R.corr(x, H[b][c[k,1],2])); r1.append(R.corr(x, H[b][c[k,1]+sh,2])); w.append(k.sum()-1)
        print('   %s shift %+d, %d pairs: right hunt %.3f, neighbour %.3f' % (s, sh, len(w), np.average(r0, weights=w), np.average(r1, weights=w)))
print('== change from one couple to the next (couples in a row, no repeated hunt)')
def dscore(H):
    pass
for s, S in SETS:
    X, Y = [], []
    for a, b, c in R.make_pairs(S, H, verbose=False):
        k = (np.diff(c[:,0]) > 0) & (np.diff(c[:,1]) > 0)
        X += list(np.diff(H[a][c[:,0],2])[k]); Y += list(np.diff(H[b][c[:,1],2])[k])
    X, Y = np.array(X), np.array(Y); rng = np.random.default_rng(5); r = R.corr(X, Y)
    nul = np.array([R.corr(X, rng.permutation(Y)) for _ in range(5000)])
    print('   %s: %d changes, correlation %.3f, one-sided p by shuffling %.3f, same sign %d' % (s, len(X), r, (1+(nul >= r).sum())/5001, (X*Y > 0).sum()))
print('== every whale of the set swapped for a stranger, the same stranger in all pairs of a group')
for s, S in SETS:
    prs = R.make_pairs(S, H, verbose=False); rng = np.random.default_rng(7); N = 10000
    r, w, sc = R.real_score(prs, H); tot = np.zeros(N); who = {}
    for q, side in [(p, 0) for p in prs] + [(p, 1) for p in prs]:
        g = q[side]; ix = q[2][:, side]; lo, hi = who.get(g, (99, -1)); who[g] = (min(lo, ix.min()), max(hi, ix.max()))
    X = {}
    for g, (lo, hi) in who.items():
        n = hi-lo+1; Rr = np.concatenate([np.lib.stride_tricks.sliding_window_view(H[v][:,2], n) for v in tags if len(H[v]) >= n and R.day(v) != R.day(g)])
        X[g] = Rr[rng.integers(len(Rr), size=N)]
    for (a, b, c), ww in zip(prs, w): tot += ww*R.corr(X[a][:, c[:,0]-who[a][0]], X[b][:, c[:,1]-who[b][0]])
    tot /= w.sum(); print('   %s: p %.4f mean %.3f sd %.3f 95%% %.3f' % (s, (1+(tot >= sc).sum())/(1+N), tot.mean(), tot.std(), np.quantile(tot, .95)))
print('== score with each day as one vote (mean over pairs in a day, days equal)')
for s, S in SETS:
    prs = R.make_pairs(S, H, verbose=False); r, w, sc = R.real_score(prs, H); d = np.array([R.day(p[0]) for p in prs])
    v = np.array([np.average(r[d == x], weights=w[d == x]) for x in np.unique(d)]); print('   %s days %d mean %.3f positive %d:' % (s, len(v), v.mean(), (v > 0).sum()), dict(zip(np.unique(d).tolist(), np.round(v, 2).tolist())))
print('== are the two tags on two animals? depth of counted minutes at the same time')
for s, S in SETS:
    for q in S:
        for a, b, c in R.make_pairs([q], H, verbose=False):
            A, B = M[a], M[b]; j = np.searchsorted(B[:,2]+q[b], A[:,2]+q[a]); j = np.clip(j, 0, len(B)-1); k = np.abs(B[j,2]+q[b]-A[:,2]-q[a]) < 60
            dz = np.abs(np.exp(A[k,4])-np.exp(B[j[k],4])); print('   %s %s common minutes %d, median depth difference %.0f m' % (a, b, k.sum(), np.median(dz)))
print('== hunt pace against hunt depth inside whales, listed whales')
for s, S in SETS:
    g = sorted({x for p in R.make_pairs(S, H, verbose=False) for x in p[:2]}); print('  ', s, [(x, round(float(R.corr(H[x][:,2], H[x][:,3])), 2)) for x in g])
