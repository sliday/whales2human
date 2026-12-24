import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import *
d = load(); h = d["held"]; o = ~h
kind, n, tries, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); eff = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5; lam = float(sys.argv[6]) if len(sys.argv) > 6 else 10
rng = np.random.default_rng(seed*7919 + n); M = design(d, o); w, _ = fit(M["A"][o], d["y"][o], 10); eta = M["A"]@w[:-1]+w[-1]
z = scale(d["X"], o)[:, 4]; c = Counter(d["ctx"]); srt = sorted(c, key=lambda k: c[k]); sg = {k: (-1)**(i+1) for i, k in enumerate(srt)}
s = np.ones(len(z)) if kind == "same" else np.array([sg[x] for x in d["ctx"]]); io, ih = np.where(o)[0], np.where(h)[0]
P = []; lv = []
for _ in range(tries):
    y = (rng.random(len(eta)) < 1/(1+np.exp(-(eta + s*eff*z)))).astype(float)
    tr = np.zeros(len(y), bool); te = tr.copy(); tr[rng.choice(io, n, replace=False)] = 1; te[rng.choice(ih, min(n, len(ih)), replace=False)] = 1
    r = run(d, tr, te, y=y, fixed=lam, seed=int(rng.integers(1e9))); P.append((r["Q1"][1], r["both"][1], r["Q2"][1])); lv.append(y[tr].sum())
P = np.array(P); np.save(f"{os.path.dirname(os.path.abspath(__file__))}/plant_{kind}_{n}_{seed}_{eff}_{lam}.npy", P)
print(f"{kind:5s} n={n:5d} effect {eff} lam {lam} tries {tries}: B>A {np.sum(P[:,0]<=.05)}  C>A {np.sum(P[:,1]<=.05)}  C>B {np.sum(P[:,2]<=.05)}  mean leavings in training {np.mean(lv):.0f}", flush=True)
