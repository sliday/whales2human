import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import recount as R
tags = R.used(); Z = np.load(R.P('minutes.npz')); M = {g: Z[g] for g in tags}
H, bc, n = R.hunt_table(M, tags)
D = np.load(R.P('clicks.npz')); nm = list(D['names'])
C = {}
place = {l.split()[1].strip('"'): l.split()[2] for l in open(R.P('ListOfTagsUsed.txt')).read().split('\n')[1:] if l.strip()}
SETS = (('A', R.SETA), ('B', R.SETB))
Q = lambda *a, **k: R.report(*a, show=False, N=10000, **k)
print('== seeds / draws'); 
for s, S in SETS:
    prs = R.make_pairs(S, H, verbose=False)
    for sd in (2, 3): Q(s+' seed %d' % sd, prs, H, tags, seed=sd)
print('== strangers put in place of own hunts, repeats kept')
for s, S in SETS: Q(s, R.make_pairs(S, H, verbose=False), H, tags, keepstruct=True)
print('== strangers from the same place only')
for s, S in SETS: Q(s, R.make_pairs(S, H, verbose=False), H, tags, sameplace=place)
print('== strangers that are not in any of the listed pairs')
inp = {g for S in (R.SETA, R.SETB) for q in S for g in q}
for s, S in SETS: Q(s, R.make_pairs(S, H, verbose=False), H, [g for g in tags if g not in inp])
print('== depth itself (mean log depth of the hunt)')
for s, S in SETS: Q(s, R.make_pairs(S, H, verbose=False), H, tags, col=3)
print('== raw log gap, no depth correction')
for s, S in SETS: Q(s, R.make_pairs(S, H, verbose=False), H, tags, col=5)
print('== number of counted minutes in the hunt')
for s, S in SETS: Q(s, R.make_pairs(S, H, verbose=False), H, tags, col=4)

def modified(f):
    G = {}
    for g in tags:
        h = H[g].copy()
        if len(h): h = f(g, h)
        G[g] = h
    return G
def resid(y, X):
    X = np.c_[np.ones(len(y)), X]; return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
def f_trend(g, h):
    if len(h) >= 4: h[:, 2] = resid(h[:, 2], np.arange(len(h)))
    else: h[:, 2] = h[:, 2] + 0
    return h
print('== straight line over hunt order taken out of every whale (all its usable hunts)')
Ht = modified(f_trend)
for s, S in SETS: Q(s, R.make_pairs(S, Ht, verbose=False), Ht, tags)
print('== depth slope fitted for each whale by itself (minutes)')
def own(g):
    m = M[g]; rows = []
    if not len(m): return np.zeros((0, 6))
    u = m[:, 4]-6
    hh = m[:, 0]
    X = np.c_[u, u*u]; Xd = X - X.mean(0); r = m[:, 3] - X @ np.linalg.lstsq(Xd, m[:, 3]-m[:, 3].mean(), rcond=None)[0]
    for h in np.unique(hh):
        s = hh == h
        if s.sum() >= 10: rows.append((m[s, 2].min(), m[s, 2].max(), r[s].mean(), m[s, 4].mean(), s.sum(), m[s, 3].mean()))
    return np.array(rows).reshape(-1, 6)
Ho = {g: own(g) for g in tags}
for s, S in SETS: Q(s, R.make_pairs(S, Ho, verbose=False), Ho, tags)
print('== time trend of pace inside whales: mean correlation of pace with hunt order')
q = [(R.corr(h[:, 2], np.arange(len(h))*1.), len(h)-1) for h in H.values() if len(h) >= 4]
q = np.array(q); print('   whales %d weighted mean %.3f, share negative %.2f; first-neighbour autocorr after own mean:' % (len(q), (q[:,0]*q[:,1]).sum()/q[:,1].sum(), (q[:,0]<0).mean()),
  round(float(np.mean([R.corr(h[:-1,2], h[1:,2]) for h in H.values() if len(h) >= 6])), 3))
print('== other settings: share seconds / min couples / min minutes')
for sh in (60, 300, 600, 900):
    for s, S in SETS: Q(s+' share %d' % sh, R.make_pairs(S, H, verbose=False, share=sh), H, tags)
for mc in (5,):
    for s, S in SETS: Q(s+' mincouples %d' % mc, R.make_pairs(S, H, verbose=False, mincouples=mc), H, tags)
print('== partner hunt matched, then partner shifted by one hunt (same two whales, wrong hunt)')
for s, S in SETS:
    prs = R.make_pairs(S, H, verbose=False)
    for sh in (-2, -1, 0, 1, 2):
        r = []; w = []
        for a, b, c in prs:
            k = (c[:, 1]+sh >= 0) & (c[:, 1]+sh < len(H[b])); 
            if k.sum() >= 4: r.append(R.corr(H[a][c[k, 0], 2], H[b][c[k, 1]+sh, 2])); w.append(k.sum()-1)
        print('   %s shift %+d pairs %d score %+.3f' % (s, sh, len(r), np.average(r, weights=w)))
print('== leave one pair out, both sets')
for s, S in SETS:
    prs = R.make_pairs(S, H, verbose=False)
    for i in range(len(prs)): Q('%s without %s %s' % (s, *prs[i][:2]), prs[:i]+prs[i+1:], H, tags)
print('== both sets together')
prs = [p for s, S in SETS for p in R.make_pairs(S, H, verbose=False)]
Q('A+B', prs, H, tags); Q('A+B detrended', [p for s, S in SETS for p in R.make_pairs(S, Ht, verbose=False)], Ht, tags)
Q('A+B own slope', [p for s, S in SETS for p in R.make_pairs(S, Ho, verbose=False)], Ho, tags)
print('== couples by hand')
for a, b, c in prs:
    off = {k: v for S in (R.SETA, R.SETB) for q in S if a in q and b in q for k, v in q.items()}
    print(a, b, [(int(i), int(j)) for i, j in c], 'median start difference %.0f s' % np.median((H[a][c[:,0],0]+off[a])-(H[b][c[:,1],0]+off[b])), 'r depth %.2f' % R.corr(H[a][c[:,0],3], H[b][c[:,1],3]))
    print('    ', np.round(H[a][c[:,0],2], 3), np.round(H[b][c[:,1],2], 3))
