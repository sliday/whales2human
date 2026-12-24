"""How sure is it that near pairs lack the difference? Chosen after check.py, which had tried 120 s first.

usage: gap.py young.csv young.npz [tries]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bat_names as bn

d = bn.load(sys.argv[1], sys.argv[2]); TRIES = int(sys.argv[3]) if len(sys.argv) > 3 else 200
CUTS = (60, 120, 180, 300); X = d["X"]; sd = bn.centre(X, d["b"]).std(0); base = bn.Strict(d, bn.whiten(X, d["b"]))
i, j = base.i, base.j; sec = np.abs(d["time"][i] - d["time"][j]); lg = np.log(np.maximum(sec, 1))


def share(S, lab, use):
    """the score of the strict test on the chosen pairs only"""
    S.i, S.j = i[use], j[use]; o = np.nanmean(S.scores(lab)[0]); S.i, S.j = i, j; return o


def slope(S, lab):
    """correlation of a pair being right with the log of the time between its calls, no cut"""
    K = np.searchsorted(S.cls, lab); Y = np.eye(len(S.cls))[K]; s = S.H @ bn.centre(Y, S.b); a, b = K[i], K[j]; ok = a != b
    m = (s[i, a] - s[i, b] - s[j, a] + s[j, b])[ok] > 0; return np.corrcoef(m, lg[ok])[0, 1]


def look(S, lab): return np.array([[share(S, lab, sec < c), share(S, lab, sec >= c)] for c in CUTS]), slope(S, lab)


real, rs = look(base, d["partner"]); gap = real[:, 1] - real[:, 0]
rng = np.random.default_rng(41); print("a planted sign that is there at any distance, %d tries for each size" % TRIES)
for size in (.045, .055):
    G, R = [], []
    for _ in range(TRIES):
        lab = base.shuffle(d["partner"], rng); k = np.unique(d["caller"] * 1000 + lab, return_inverse=True)[1]
        o, r = look(bn.Strict(d, bn.whiten(X + (rng.standard_normal((k.max() + 1, 2 * bn.NC)) * size)[k] * sd, d["b"])), lab); G.append(o[:, 1] - o[:, 0]); R.append(r)
    G, R = np.array(G), np.array(R); m, s = G.mean(0), G.std(0); print("size %.3f" % size)
    for c, (a, b), g, x, y, n in zip(CUTS, real, gap, m, s, (G >= gap).sum(0)): print("   cut %3d s: real near %.3f, far %.3f, gap %.3f; planted gap %.3f (sd %.3f), as large in %d of %d" % (c, a, b, g, x, y, n, TRIES))
    z, Z = ((gap - m) / s).max(), ((G - m) / s).max(1); print("   the largest of the four gaps, in chance spreads: real %.2f, planted as large in %d of %d" % (z, (Z >= z).sum(), TRIES))
    print("   no cut, correlation of right with log time apart: real %.3f, planted %.3f (sd %.3f), as large in %d of %d" % (rs, R.mean(), R.std(), (R >= rs).sum(), TRIES), flush=True)
