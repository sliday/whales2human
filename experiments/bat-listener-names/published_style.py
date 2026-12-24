"""The test of the 2016 paper, rebuilt: 64 coefficients, a 16-part Gaussian mixture as background model,
its means adapted to every partner, one call left out at a time, labels dealt freely 100 times.
One caller in one situation at a time, its two commonest partners with 10 calls or more (their Table S5).

usage: published_style.py SELECTION.csv FEATURES.npz [toy|all]
  toy  labels dealt again freely before anything is scored (a check that chance is one half)
  all  situations together (for the adult female, where the outside re-test pooled them)
"""
import csv, sys
import numpy as np

rng = np.random.default_rng(5); K, REL = 16, 16.0


def load(sel, npz):
    rows = {int(r["file_id"]): r for r in csv.DictReader(open(sel))}; z = np.load(npz)
    r = [rows[int(i)] for i in z["file_id"]]; g = np.repeat(np.arange(len(r)), z["nv"]); V = z["V"].astype(float)
    ch = np.array([x["channel"] + x["treatment"] for x in r])
    for c in np.unique(ch): m = ch[g] == c; V[m] -= V[m].mean(0)
    return r, g, V


def logparts(V, w, mu, va):
    return np.log(w) - .5 * (np.log(2 * np.pi * va).sum(1) + (V ** 2 @ (1 / va).T - 2 * V @ (mu / va).T + (mu ** 2 / va).sum(1)))


def background(V, it=30):
    V = V[rng.permutation(len(V))[:20000]]; mu = V[rng.permutation(len(V))[:K]]; va = np.tile(V.var(0), (K, 1)); w = np.ones(K) / K
    for _ in range(it):
        L = logparts(V, w, mu, va); P = np.exp(L - np.logaddexp.reduce(L, 1, keepdims=True)); n = P.sum(0) + 1e-9
        mu = P.T @ V / n[:, None]; va = np.maximum(P.T @ V ** 2 / n[:, None] - mu ** 2, 1e-3 * V.var(0)); w = n / n.sum()
    return w, mu, va


class One:
    def __init__(self, V, g, ubm):
        self.w, self.mu, self.va = ubm; self.g = np.unique(g, return_inverse=True)[1]; self.V = V; n = self.g.max() + 1
        L = logparts(V, *ubm); P = np.exp(L - np.logaddexp.reduce(L, 1, keepdims=True))
        self.N = np.stack([np.bincount(self.g, P[:, k], n) for k in range(K)], 1)
        self.F = np.zeros((n, K, V.shape[1])); np.add.at(self.F, self.g, P[:, :, None] * V[:, None, :]); self.nf = np.bincount(self.g)

    def ll(self, V, mu):
        return np.logaddexp.reduce(logparts(V, self.w, mu, self.va), 1)

    def ba(self, y):
        S = np.zeros((len(y), 2))
        for c in (0, 1):
            N, F = self.N[y == c].sum(0), self.F[y == c].sum(0)
            S[:, c] = np.bincount(self.g, self.ll(self.V, (REL * self.mu + F) / (REL + N)[:, None])) / self.nf
            for i in np.flatnonzero(y == c):
                m = self.g == i; S[i, c] = self.ll(self.V[m], (REL * self.mu + F - self.F[i]) / (REL + N - self.N[i])[:, None]).mean()
        h = S.argmax(1) == y; return (h[y == 0].mean() + h[y == 1].mean()) / 2


r, g, V = load(sys.argv[1], sys.argv[2]); mode = sys.argv[3] if len(sys.argv) > 3 else ""
ubm = background(V); cal = np.array([x["caller"] for x in r]); ctx = np.array([x["context"] for x in r]); par = np.array([x["partner"] for x in r])
if mode == "all": ctx = np.array(["all"] * len(r))
tot = []
for c in np.unique(cal):
    for s in np.unique(ctx[cal == c]):
        v = np.flatnonzero((cal == c) & (ctx == s)); u, k = np.unique(par[v], return_counts=True); o = np.argsort(-k)[:2]
        if len(u) < 2 or k[o[1]] < 10: continue
        v = v[np.isin(par[v], u[o])]; y = (par[v] == u[o[1]]).astype(int)
        if mode == "toy": y = rng.permutation(y)
        m = np.isin(g, v); O = One(V[m], g[m], ubm); t = O.ba(y); n = np.array([O.ba(rng.permutation(y)) for _ in range(100)])
        tot.append((s, t)); print("bat %s situation %s: partners %s (%d) %s (%d), right %.0f%%, free deal %.0f%%, p %.2f" % (c, s, u[o[0]], (y == 0).sum(), u[o[1]], (y == 1).sum(), 100 * t, 100 * n.mean(), (1 + (n >= t).sum()) / 101), flush=True)
print("tests", len(tot), "mean right %.1f%%" % (100 * np.mean([t for s, t in tot])), "; sleeping cluster alone %.1f%%" % (100 * np.mean([t for s, t in tot if s in ("12", "all")])))
