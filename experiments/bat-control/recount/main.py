import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import *
import time
d = load(); h = d["held"]; o = ~h
part = sys.argv[1] if len(sys.argv) > 1 else ''
def show(nm, r):
    print(f"{nm:42s} lam {r.get('lamA')}/{r.get('lamB')}/{r.get('lamC')}  Q1 {r['Q1'][0]:+8.2f} p={r['Q1'][1]:.4f}  Q2 {r['Q2'][0]:+8.2f} p={r['Q2'][1]:.4f}  both {r['both'][0]:+8.2f} p={r['both'][1]:.4f}  maxgrad {r['grad']:.1e}", flush=True)
if part == "check":
    # known-answer test of optimiser against scipy, and against a second start
    from scipy.optimize import minimize
    rng = np.random.default_rng(0); M = design(d, o)
    for m in "ABC":
        for lam in (1, 100):
            X, y = M[m][o], d["y"][o]
            w, g = fit(X, y, lam)
            def fg(w):
                e = X@w[:-1]+w[-1]; q = 1/(1+np.exp(-e)); r = q-y
                return np.sum(np.logaddexp(0,e)-y*e)+.5*lam*np.sum(w[:-1]**2), np.append(X.T@r+lam*w[:-1], r.sum())
            s = minimize(fg, np.zeros(len(w)), jac=True, method="L-BFGS-B", options=dict(maxiter=20000, maxfun=50000, ftol=1e-15, gtol=1e-7))
            print(m, lam, "grad", f"{g:.1e}", "objective newton-lbfgs", f"{fg(w)[0]-s.fun:.2e}", "max pred diff", f"{np.abs(X@(w-s.x)[:-1]+w[-1]-s.x[-1]).max():.1e}", flush=True)
if part == "main":
    show("all eight", run(d, o, h, seed=1))
    show("opening only", run(d, o, h, cols=(6,7), seed=1))
    r = run(d, o, h, seed=1)
    print("cv loss table per model (lams", LAMS, ")"); [print(" ", m, np.round(r["cv"][m],1)) for m in "ABC"]
    print("held-out loss sums", {m: round(v.sum(),2) for m,v in r["ls"].items()}, "constant-only", round(loss(np.array([0.0]*1+[np.log(d['y'][o].mean()/(1-d['y'][o].mean()))]), np.zeros((h.sum(),1)), d["y"][h]).sum(),2))
    print("B sign coefs", dict(zip(NAMES, np.round(r["wB"][-9:-1],3))))
if part == "folds":
    for s in range(2, 8): show(f"all eight, folds seed {s}", run(d, o, h, seed=s)); show(f"opening, folds seed {s}", run(d, o, h, cols=(6,7), seed=s))
if part == "lam":
    for lam in LAMS: show(f"all eight, lam {lam} for all", run(d, o, h, fixed=lam)); show(f"opening, lam {lam} for all", run(d, o, h, cols=(6,7), fixed=lam))
if part == "swap":
    show("train held, test open, eight", run(d, h, o)); show("train held, test open, opening", run(d, h, o, cols=(6,7)))
