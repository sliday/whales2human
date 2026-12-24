import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# After-the-fact look (uses all 250 days, so it is not a held-out test): five folds of days, signs against shuffled signs
from recount import *
import time; t0 = time.time()
d = load(); y = d["y"]; al = np.ones(len(y), bool); fold = cvfolds(d["day"], al, np.random.default_rng(77)); mode, seed = sys.argv[1], int(sys.argv[2]); rg = np.random.default_rng(seed)
cells = {"daycontext": [d["day"], d["ctx"]], "paircontext": [d["em"], d["ad"], d["ctx"]]}[mode]
g = np.unique(["|".join(map(str, t)) for t in zip(*cells)], return_inverse=True)[1]; bo = np.argsort(g, kind="stable")
LA = {}
def stat(X):
    q = dict(d); q["X"] = X; out = np.zeros(4)
    for k in range(5):
        tr, te = fold != k, fold == k
        for lam in (3, 10):
            if (k, lam) not in LA: M = base(q); w, _ = fit(M[tr], y[tr], lam); LA[k, lam] = loss(w, M[te], y[te]).sum()
        M = design(q, tr)["B"]; w, _ = fit(M[tr], y[tr], 3); out[0] += LA[k,3] - loss(w, M[te], y[te]).sum()
        M = design(q, tr, (6,7))["B"]; w, _ = fit(M[tr], y[tr], 3); out[1] += LA[k,3] - loss(w, M[te], y[te]).sum()
        M = design(q, tr, (0,1))["B"]; w, _ = fit(M[tr], y[tr], 3); out[2] += LA[k,3] - loss(w, M[te], y[te]).sum()
        M = design(q, tr); wb, _ = fit(M["B"][tr], y[tr], 10); wc, _ = fit(M["C"][tr], y[tr], 10); out[3] += (loss(wb, M["B"][te], y[te]) - loss(wc, M["C"][te], y[te])).sum()
    return out
N = [stat(d["X"])]
while time.time()-t0 < 150:
    X = d["X"].copy(); X[bo] = d["X"][np.lexsort((rg.random(len(g)), g))]; N.append(stat(X))
np.save(f"{D}/pool_{mode}_{seed}.npy", np.array(N))
