import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import *
from main import show
import datetime as dt
d = load(); h = d["held"]; o = ~h; part = sys.argv[1] if __name__ == "__main__" else ""; y = d["y"]; ctx = d["ctx"]; rng = np.random.default_rng(6)
T = np.array([dt.datetime.fromisoformat(w.replace("/", "-")).timestamp() for w in d["when"]])
dd = np.unique(d["day"]); e1 = d["day"] < dd[125]; e2 = ~e1
def shufsigns(rg):
    g = np.unique([f"{a}-{b}" for a,b in zip(d["day"], ctx)], return_inverse=True)[1]; bo = np.argsort(g, kind="stable"); X = d["X"].copy(); X[bo] = d["X"][np.lexsort((rg.random(len(g)), g))]; q = dict(d); q["X"] = X; return q
if part == "split":
    print("== first half of the calendar trains, second half tests: why does Q1 look so good? ==")
    for lam in (1, 3, 10, 30, 100): show(f"early->late, eight, lam {lam}", run(d, e1, e2, fixed=lam))
    show("early->late, opening only", run(d, e1, e2, cols=(6,7)))
    r = run(d, e1, e2, fixed=1); s = r["ls"]["A"]-r["ls"]["B"]
    for nm, v in (("context", ctx[e2]), ("addressee", d["ad"][e2]), ("emitter", d["em"][e2]), ("day", d["day"][e2])):
        c = Counter(); [c.update({str(k): x}) for k, x in zip(v, s)]; print("  Q1 by", nm, [(k, round(x,2)) for k, x in sorted(c.items(), key=lambda t: -abs(t[1]))[:5]])
    pa = {}
    for m in "AB":
        M = design(d, e1); e = M[m]@r["w"+m][:-1]+r["w"+m][-1]; q = 1/(1+np.exp(-e)); pa[m] = e; print(f"  model {m}: expected leavings late {q[e2].sum():.0f}, real {int(y[e2].sum())}; loss leavings part {(np.logaddexp(0,e)-y*e)[e2&(y==1)].sum():.1f}, stays part {(np.logaddexp(0,e)-y*e)[e2&(y==0)].sum():.1f}")
    # give both models the right overall level and slope in the late half, then compare again
    L = []
    for m in "AB":
        X = pa[m][e2][:, None]; w, _ = fit(X, y[e2], 0.0); L.append(loss(w, X, y[e2]))
    f = flip(L[0]-L[1], d["day"][e2], rng); print(f"  after giving both the right level and slope: Q1 {f[0]:+.2f} p {f[1]:.4f}")
    N = [run(shufsigns(rng), e1, e2, fixed=1, models="AB")["Q1"][0] for _ in range(40)]; print(f"  Q1 with signs shuffled inside day and context, 40 times: mean {np.mean(N):+.2f} sd {np.std(N):.2f} max {np.max(N):+.2f} (real {s.sum():+.2f})")
if part == "perm":
    lam = float(sys.argv[2]); seed = int(sys.argv[3]); rg = np.random.default_rng(seed); r = run(d, o, h, fixed=lam); N = [[r[q][0] for q in ("Q1","Q2","both")]]; import time; t0 = time.time()
    while time.time()-t0 < 75: q_ = run(shufsigns(rg), o, h, fixed=lam); N.append([q_[q][0] for q in ("Q1","Q2","both")])
    np.save(f"{D}/perm_{lam}_{seed}.npy", np.array(N))
if part == "males":
    two = np.isin(d["ad"], [233, 218])
    print(f"addressees 233 and 218: cases {two.sum()} ({two.mean():.2f}), leavings {int(y[two].sum())} of {int(y.sum())}; open {int(y[two&o].sum())} held {int(y[two&h].sum())}; last day {max(d['day'][two].tolist())}; their cases in context 11: {int((two&(ctx==11)).sum())}")
    show("without these two addressees", run(d, o & ~two, h & ~two)); show("these two addressees only", run(d, o & two, h & two)); show("without them, opening only", run(d, o & ~two, h & ~two, cols=(6,7)))
    k = ctx == 11; show("context 11 only", run(d, o & k, h & k, models="AB") | {"Q2": (0,1), "both": (0,1)})
    key = np.array([f"{min(a,b)}-{max(a,b)}" for a,b in zip(d["em"], d["ad"])]); oo = np.lexsort((d["file"], T, key)); first = np.ones(len(y), bool); first[oo[1:]] = ~((key[oo][1:] == key[oo][:-1]) & (np.diff(T[oo]) <= 60)); print("first case of each bout (pair silent 60 s before):", first.sum(), "leavings", int(y[first].sum())); show("first case of each bout", run(d, o & first, h & first))
    show("one case per file", run(d, o & (np.unique(d["file"], return_index=True)[1][np.unique(d["file"], return_inverse=True)[1]] == np.arange(len(y))), h & (np.unique(d["file"], return_index=True)[1][np.unique(d["file"], return_inverse=True)[1]] == np.arange(len(y)))))
if part == "section":
    B = base(d); w, _ = fit(B, y, 3); e = B@w[:-1]+w[-1]; q = 1/(1+np.exp(-e)); W = q*(1-q); day = np.unique(d["day"], return_inverse=True)[1]; nd = day.max()+1
    print("== beside the base, slope per sd of things the annotator set, spread by day ==")
    for nm, v in (("ln annotated section", np.log(d["sect"])), ("ln gap from last end to section end (>=1 ms)", np.log(np.maximum(d["tail"], 1e-3))), ("ln segments in whole file", np.log(d["nfile"])), ("ln segments in section", d["X"][:,0])):
        for cn, k in (("all", np.ones(len(y), bool)), ("context 11", ctx==11)):
            z = np.clip((v-v[k].mean())/v[k].std(), -4, 4)[k]; X = np.hstack([B[k], np.ones((k.sum(),1))]); G = (X*W[k][:,None]).T@X+1e-6*np.eye(X.shape[1]); zr = z-X@np.linalg.solve(G, (X*W[k][:,None]).T@z); I = np.sum(W[k]*zr**2); sc = np.bincount(day[k], weights=zr*(y-q)[k], minlength=nd); print(f"  {nm:46s} {cn:10s} {sc.sum()/I:+.3f} +- {np.sqrt((sc**2).sum())/I:.3f}")
    ob = np.bincount(day, weights=y); ex = np.bincount(day, weights=q); va = np.bincount(day, weights=W); print(f"  clustering of leavings by day beyond the base: mean (obs-exp)^2/var = {np.sum((ob-ex)**2)/np.sum(va):.2f} (1 = independent); correlation with section length n/a")
    whole = d["sect"]*FS; full = (d["s0"] <= 1); print(f"  sections that start at sample 1: {full.mean():.3f}")
    show("base + ln annotated section + gap (are they informative?)", run(d, o, h, extra=scale(np.c_[np.log(d['sect']), np.log(np.maximum(d['tail'],1e-3))], o)))
    r0 = run(d, o, h, fixed=3, models="A"); r1 = run(d, o, h, fixed=3, models="A", extra=scale(np.c_[np.log(d['sect']), np.log(np.maximum(d['tail'],1e-3))], o)); f = flip(r0["ls"]["A"]-r1["ls"]["A"], d["day"][h], rng); print(f"  gain on held-out days from section length and gap alone: {f[0]:+.2f} p {f[1]:.4f}")
if part == "q4":
    from q4 import share, weights, q4
    day = np.unique(d["day"], return_inverse=True)[1]; Z = scale(d["X"], o); C = np.unique(ctx); V = Z[h]@weights(Z[o], ctx[o], C).T; dh = day[h]; S = []; 
    for g in np.unique(dh):
        k = dh == g; t, den, _ = share(V[k], ctx[h][k], dh[k], C) if len(np.unique(ctx[h][k])) > 1 else (np.nan, 0, 0); S.append((t, den))
    S = np.array(S); S = S[S[:,1] > 0]; b = [np.sum(S[i,0]*S[i,1])/S[i,1].sum() for i in (rng.integers(0, len(S), len(S)) for _ in range(5000))]
    print(f"== Q4 by day: {len(S)} days with two contexts, share above half on {np.mean(S[:,0]>.5):.2f} of them, spread by resampling days {np.std(b):.4f}, 95% {np.quantile(b,.025):.3f}-{np.quantile(b,.975):.3f}")
    for nm, dr in (("without mating protest (9)", [9]), ("without 9 and fighting (4)", [9,4]), ("only 11 against 12", [2,3,4,5,6,9,10])):
        k = ~np.isin(ctx, dr); q4(d["X"], o&k, h&k, day, nm="Q4 "+nm)
    q4(d["X"][:, [2,3,4,6,7]], o, h, day, nm="Q4 without number, total time and spread")
if part == "cut":
    nseg = np.exp(d["X"][:,0]).round(); print(f"  cases where the annotated section leaves out some segments of the file: {np.mean(nseg < d['nfile']):.3f}; leavings among them {y[nseg<d['nfile']].mean():.4f}, among the rest {y[nseg==d['nfile']].mean():.4f}")
    k = nseg == d["nfile"]; show("only cases whose section holds the whole file", run(d, o & k, h & k))
    print("  leavings per context, distinct addressees who ever leave:", {int(c): (int(y[ctx==c].sum()), len(np.unique(d["ad"][(ctx==c)&(y==1)]))) for c in np.unique(ctx)})
if part == "dayplant":
    # planted reactions with a day-to-day swing in leaving, sized to match the real clustering
    eff = float(sys.argv[2]); kind = sys.argv[3]; seed = int(sys.argv[4]); rg = np.random.default_rng(100+seed); M = design(d, o); w, _ = fit(M["A"][o], y[o], 10); eta = M["A"]@w[:-1]+w[-1]; z = scale(d["X"], o)[:,4]; di = np.unique(d["day"], return_inverse=True)[1]
    c = Counter(ctx); srt = sorted(c, key=lambda k: c[k]); sg = {k: (-1)**(i+1) for i, k in enumerate(srt)}; s = np.ones(len(z)) if kind == "same" else np.array([sg[x] for x in ctx]); sd = 1.0; P = []; disp = []
    B = base(d)
    for _ in range(25):
        y2 = (rg.random(len(eta)) < 1/(1+np.exp(-(eta + s*eff*z + rg.normal(0, sd, di.max()+1)[di])))).astype(float)
        w2, _ = fit(B, y2, 3); e = B@w2[:-1]+w2[-1]; q = 1/(1+np.exp(-e)); disp.append(np.sum((np.bincount(di, weights=y2-q))**2)/np.sum(q*(1-q)))
        r = run(d, o, h, y=y2, fixed=10, seed=int(rg.integers(1e9))); P.append((r["Q1"][1], r["both"][1], r["Q2"][1]))
    P = np.array(P); print(f"{kind:5s} full size, effect {eff}, day swing sd {sd} (clustering {np.mean(disp):.2f}), 25 tries: B>A {np.sum(P[:,0]<=.05)}  C>A {np.sum(P[:,1]<=.05)}  C>B {np.sum(P[:,2]<=.05)}")
