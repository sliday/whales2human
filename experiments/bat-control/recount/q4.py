import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import *
from scipy.stats import rankdata
d = load(); h = d["held"]; o = ~h
def weights(Z, c, C):
    mu = np.array([Z[c==k].mean(0) for k in C]); R = Z - mu[np.searchsorted(C, c)]
    S = R.T@R/len(Z); p = S.shape[0]; return np.linalg.solve(.5*S + .5*np.eye(p)*np.trace(S)/p, mu.T).T
def share(V, c, grp, C, pairs=None):
    """V: value of each case for each context. AUC per group and context pair, averaged with na*nb/(na+nb)."""
    num = den = 0.0; per = {}
    order = np.argsort(grp, kind="stable"); u, st = np.unique(grp[order], return_index=True); st = np.append(st, len(order))
    for g in range(len(u)):
        ix = order[st[g]:st[g+1]]; cg = c[ix]; P = np.unique(cg)
        for i in range(len(P)):
            for j in range(i+1, len(P)):
                a = cg == P[i]; b = cg == P[j]; na, nb = a.sum(), b.sum()
                v = V[ix][:, np.searchsorted(C, P[i])] - V[ix][:, np.searchsorted(C, P[j])]
                r = rankdata(np.concatenate([v[a], v[b]])); auc = (r[:na].sum() - na*(na+1)/2)/(na*nb)
                w = na*nb/(na+nb); num += w*auc; den += w
                q = per.setdefault((int(P[i]), int(P[j])), [0., 0.]); q[0] += w*auc; q[1] += w
    return num/den, den, per
def shuf(c, grp, rng):
    out = c.copy(); o_ = np.lexsort((rng.random(len(c)), grp)); base_ = np.argsort(grp, kind="stable"); out[base_] = c[o_]; return out
def q4(X, tr, te, grp, sgrp=None, nm="", n=99, both=False, seed=0):
    rng = np.random.default_rng(seed); Z = scale(X, tr); c = d["ctx"]; C = np.unique(c)
    W = weights(Z[tr], c[tr], C); V = Z[te]@W.T; T, den, per = share(V, c[te], grp[te], C)
    sg = grp if sgrp is None else sgrp; N = []
    for _ in range(n):
        if both:
            c2 = c.copy(); c2[tr] = shuf(c[tr], sg[tr], rng); W2 = weights(Z[tr], c2[tr], C); N.append(share(Z[te]@W2.T, shuf(c[te], sg[te], rng), grp[te], C)[0])
        else: N.append(share(V, shuf(c[te], sg[te], rng), grp[te], C)[0])
    N = np.array(N); print(f"{nm:62s} share {T:.4f}  chance mean {N.mean():.4f} sd {N.std():.4f} max {N.max():.4f}  p {(1+(N>=T).sum())/(n+1):.3f}  weight {den:.0f}", flush=True); return per, T
if __name__ == "__main__":
    day = np.unique(d["day"], return_inverse=True)[1]; em = d["em"]; de = day*1000 + em; dea = day*1000000 + em*1000 + d["ad"]
    per, _ = q4(d["X"], o, h, day, nm="Q4 eight signs, same day")
    print("   by pair of contexts (share, weight):", {k: (round(v[0]/v[1],3), round(v[1])) for k, v in sorted(per.items(), key=lambda t: -t[1][1])[:10]})
    q4(d["X"], o, h, day, nm="   shuffling also in training", both=True)
    q4(d["X"][:, 6:], o, h, day, nm="Q4 opening only")
    q4(d["X"], h, o, day, nm="Q4 trained on held-out, tested on open")
    q4(d["X"], o, h, de, nm="Q4 same day AND same emitter")
    q4(d["X"], o, h, dea, nm="Q4 same day, same emitter and addressee")
    for i, n in enumerate(NAMES): q4(d["X"][:, [i]], o, h, day, nm="   one sign: "+n)
