import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recount import *
from main import show
d = load(); h = d["held"]; o = ~h; part = sys.argv[1]; y = d["y"]; ctx = d["ctx"]; rng = np.random.default_rng(5)
import datetime as dt
T = np.array([dt.datetime.fromisoformat(w.replace("/", "-")).timestamp() for w in d["when"]])
def top(v, s, n=5):
    c = Counter(); [c.update({k: 0}) for k in ()]
    for k, x in zip(v, s): c[k] += x
    return [(str(k), round(float(x), 2)) for k, x in sorted(c.items(), key=lambda t: -abs(t[1]))[:n]]
if part == "known":
    print("== is a sign known only after the outcome? ==")
    k11 = ctx == 11
    for nm, v in (("annotated section, s", d["sect"]), ("segments", np.exp(d["X"][:,0])), ("time first start-last end, s", np.exp(d["X"][:,1])), ("gap last end to section end, s", d["tail"]), ("segments in whole file", d["nfile"]), ("first segment, s", np.exp(d["X"][:,6])), ("first pause, s", np.exp(d["X"][:,7]))):
        a = v[k11 & (y==1)]; b = v[k11 & (y==0)]; from scipy.stats import mannwhitneyu
        u = mannwhitneyu(a, b); print(f"  context 11: {nm:32s} median leave {np.median(a):.3f} stay {np.median(b):.3f}  AUC {u.statistic/len(a)/len(b):.3f} p(naive) {u.pvalue:.3g}")
    # signs cut to the first K segments
    for K in (2, 3, 4):
        import csv as _c
        X = d["X"].copy(); X2 = first_k(K); dd = dict(d); dd["X"] = X2; show(f"signs from first {K} segments only (no count)", run(dd, o, h, cols=(1,2,3,4,5,6,7), seed=1))
    ns = Counter(np.exp(d["X"][:,0]).round().astype(int)); print("  cases with 2 segments:", ns[2], "3:", ns[3], "of", len(y))
    print("== context is labelled after watching the whole scene ==")
    show("base without context", run(d, o, h, seed=1, drop=("ctx",), models="ABC"))
    show("base without actions before", run(d, o, h, seed=1, drop=("epre","apre")))
    show("base without bats", run(d, o, h, seed=1, drop=("em","ad")))
if part == "conc":
    for nm, fx in (("chosen lam", dict(A=1,B=1,C=10)), ("lam 30 everywhere", 30), ("lam 100 everywhere", 100)):
        r = run(d, o, h, fixed=fx); print("== who carries it,", nm, "==")
        for q, a, b in (("Q1","A","B"),("Q2","B","C")):
            s = r["ls"][a]-r["ls"][b]; pr = [f"{e}->{a_}" for e, a_ in zip(d["em"][h], d["ad"][h])]
            print(f"  {q} sum {s.sum():+.2f}: by context {top(ctx[h], s, 9)}\n     by addressee {top(d['ad'][h], s)}\n     by emitter {top(d['em'][h], s)}\n     by pair {top(pr, s)}\n     by day {top(d['day'][h], s)}; days positive {np.mean(r[q+'_days']>0):.2f}")
            sd = np.sort(np.abs(r[q+"_days"]))[::-1]; big = np.argsort(-np.abs(r[q+"_days"])); p2 = flip(np.delete(r[q+"_days"], big[:3]), np.arange(len(sd)-3), rng); print(f"     without the 3 largest days {p2[0]:+.2f} p {p2[1]:.3f}")
            for c in (11, 12):
                k = ctx[h] == c; f = flip(s[k], d["day"][h][k], rng); print(f"     context {c} alone {f[0]:+.2f} p {f[1]:.3f}")
if part == "sep":
    print("== is a held-out day separate? ==")
    od = set(d["day"][o]); ordn = lambda s: dt.date.fromisoformat(s).toordinal(); O = {ordn(x) for x in od}
    hd = np.unique(d["day"][h]); nb = np.array([min(abs(ordn(x)-q) for q in O) for x in hd]); print("  held-out days with an open day next to them:", (nb==1).sum(), "of", len(hd), "; within 7 days:", (nb<=7).sum())
    hr = d["hour"]; am = hr < 12; print(f"  cases at hour<12: {am.mean():.3f}; hours", dict(sorted(Counter(hr.tolist()).items())))
    prev = np.array([(dt.date.fromisoformat(x)-dt.timedelta(1)).isoformat() in od for x in d["day"][h]]); nxt = np.array([(dt.date.fromisoformat(x)+dt.timedelta(1)).isoformat() in od for x in d["day"][h]])
    split = (am[h] & prev) | (~am[h] & nxt); print(f"  held-out cases whose night also has an open half: {split.sum()} of {h.sum()} ({split.mean():.2f}); leavings {int(y[h][split].sum())}")
    op = {(e,a) for e,a in zip(d["em"][o], d["ad"][o])}; print("  held-out cases from pairs seen in open days:", round(np.mean([(e,a) in op for e,a in zip(d["em"][h], d["ad"][h])]), 4), " addressees seen:", round(np.isin(d["ad"][h], d["ad"][o]).mean(), 4))
    to = np.sort(T[o]); th = T[h]; i = np.clip(np.searchsorted(to, th), 1, len(to)-1); gap = np.minimum(np.abs(th-to[i-1]), np.abs(th-to[i])); print("  minutes to nearest open case: median", round(np.median(gap)/60, 1), "share under 60 min", round(np.mean(gap < 3600), 3), "under 10 min", round(np.mean(gap < 600), 3))
    # by calendar blocks: first part trains, last part tests, and the reverse
    dd = np.unique(d["day"]); n = d["day"]; cut = dd[int(len(dd)*.5)]; e1 = n < cut; e2 = ~e1
    show(f"train before {cut}, test after ({int(y[e1].sum())}/{int(y[e2].sum())} leave)", run(d, e1, e2, seed=1)); show("train after, test before", run(d, e2, e1, seed=1))
    show("held-out nights without an open half", run(d, o, h & ~np.isin(np.arange(len(y)), np.where(h)[0][split]), seed=1))
if part == "extra":
    hr = onehot(d["hour"]); show("base + hour of day", run(d, o, h, seed=1, extra=hr))
    # share of leaving among earlier cases of the same day, shrunk to the open rate (causal: only earlier files)
    p0 = y[o].mean(); ordr = np.lexsort((d["file"], T, d["day"])); e = np.zeros(len(y)); last = None; s = n = 0
    for i in ordr:
        if d["day"][i] != last: last, s, n = d["day"][i], 0, 0
        e[i] = (s + 5*p0)/(n + 5); s += y[i]; n += 1
    ex = np.log(e/(1-e))[:, None]; ex = (ex-ex[o].mean())/ex[o].std(); show("base + day's own rate of leaving so far", run(d, o, h, seed=1, extra=ex)); show("base + hour + rate so far", run(d, o, h, seed=1, extra=np.hstack([hr, ex])))
    # same with the lam where Q2 looked small
    for lam in (30, 100): show(f"base + hour + rate so far, lam {lam}", run(d, o, h, fixed=lam, extra=np.hstack([hr, ex])))
    r0, r1 = run(d, o, h, fixed=3), run(d, o, h, fixed=3, extra=np.hstack([hr, ex])); print("  held-out loss of base:", round(r0["ls"]["A"].sum(), 1), "with hour and rate so far:", round(r1["ls"]["A"].sum(), 1))
    print("  days with 0 leavings:", sum(y[d["day"]==x].sum()==0 for x in np.unique(d["day"])), " leavings on the 10 richest days:", int(sorted([y[d["day"]==x].sum() for x in np.unique(d["day"])])[-10:].__iter__().__length_hint__() and sum(sorted([y[d["day"]==x].sum() for x in np.unique(d["day"])])[-10:])))
if part == "outcome":
    print("== how the outcome is recorded ==")
    print("  addressee action after, all kept cases:", dict(Counter(d["apost"].tolist())), " emitter after among leavings:", dict(Counter(d["epost"][y==1].tolist())), " among stays:", dict(Counter(d["epost"][y==0].tolist())))
    print("  addressee before among leavings:", dict(Counter(d["apre"][y==1].tolist())), " among stays:", dict(Counter(d["apre"][y==0].tolist())))
    print("  leavings by addressee (top):", top(d["ad"][y==1], y[y==1]), " by pair:", top([f"{a}->{b}" for a,b in zip(d["em"][y==1], d["ad"][y==1])], y[y==1]))
    A = np.array([[int(float(x)) for x in r[:10]] for r in list(csv.reader(open(f"{D}/in/Annotations.csv")))[1:]])
    for nm, k in (("both roles sure", (A[:,1]>0)&(A[:,2]>0)), ("a minus sign or zero", ~((A[:,1]>0)&(A[:,2]>0)))):
        k = k & (A[:,3]>=2) & (A[:,5]!=0) & (A[:,7]!=0); print(f"  {nm}: rows {k.sum()}, addressee leaves {np.isin(A[k,7],[2,4]).mean():.4f}; in context 11 {np.isin(A[k&(A[:,3]==11),7],[2,4]).mean():.4f}; in context 12 {np.isin(A[k&(A[:,3]==12),7],[2,4]).mean():.4f}")
    key = np.array([f"{min(a,b)}-{max(a,b)}-{x}" for a,b,x in zip(d["em"], d["ad"], d["day"])]); oo = np.lexsort((d["file"], T, key)); g = np.diff(T[oo]); same = key[oo][1:] == key[oo][:-1]
    nxt = np.full(len(y), np.inf); nxt[oo[:-1]] = np.where(same, g, np.inf)
    for s in (10, 30, 60): print(f"  same two bats call again within {s} s: {np.mean(nxt<=s):.3f} of cases; leavings among those {y[nxt<=s].mean():.4f}, among the rest {y[nxt>s].mean():.4f}")
    dup = Counter(d["file"].tolist()); print("  cases sharing a file with another case:", sum(v for v in dup.values() if v > 1))
    print("  leave with a new call of the pair within 30 s (did it really leave?):", int(y[nxt<=30].sum()), "of", int(y.sum()))
if part == "slopes":
    print("== one sign at a time beside the base, all days, lam 1 on base; slope in log odds per sd, spread by resampling days ==")
    Z = scale(d["X"], o); B = base(d); w, _ = fit(B, y, 3); e = B@w[:-1]+w[-1]; day = np.unique(d["day"], return_inverse=True)[1]; nd = day.max()+1
    q = 1/(1+np.exp(-e)); W = q*(1-q)
    for nm, k in (("all", np.ones(len(y), bool)), ("context 11", ctx==11), ("context 12", ctx==12), ("others", ~np.isin(ctx,[11,12]))):
        out = []
        for j in range(8):
            # residualise the sign on the base, one-step score estimate, day-clustered error
            X = np.hstack([B[k], np.ones((k.sum(),1))]); z = Z[k, j]; G = (X*W[k][:,None]).T@X + 1e-6*np.eye(X.shape[1]); zr = z - X@np.linalg.solve(G, (X*W[k][:,None]).T@z); I = np.sum(W[k]*zr**2); sc = np.bincount(day[k], weights=zr*(y-q)[k], minlength=nd); out.append(f"{NAMES[j]} {sc.sum()/I:+.2f}+-{np.sqrt((sc**2).sum())/I:.2f}")
        print(f"  {nm} ({int(y[k].sum())} leavings):", "; ".join(out))
if part == "perm":
    # signs shuffled among cases of the same context and day: keeps context, bats' base, day; breaks only the sign-outcome link
    lam = float(sys.argv[2]); seed = int(sys.argv[3]); rg = np.random.default_rng(seed); import time; t0 = time.time(); r = run(d, o, h, fixed=lam); obs = (r["Q1"][0], r["Q2"][0], r["both"][0]); N = []; g = np.unique([f"{a}-{b}" for a,b in zip(d["day"], ctx)], return_inverse=True)[1]; bo = np.argsort(g, kind="stable")
    while time.time()-t0 < 100:
        dd = dict(d); X = d["X"].copy(); X[bo] = d["X"][np.lexsort((rg.random(len(g)), g))]; dd["X"] = X; q = run(dd, o, h, fixed=lam); N.append((q["Q1"][0], q["Q2"][0], q["both"][0]))
    np.save(f"{D}/perm_{lam}_{seed}.npy", np.array([obs]+N))
if part == "centre":
    # signs centred within context (means of open days), so the products cannot act as extra context columns
    Z = d["X"].copy()
    for c in np.unique(ctx): Z[ctx==c] -= Z[(ctx==c)&o].mean(0)
    dd = dict(d); dd["X"] = Z
    for fx in (None, 10, 30, 100): show(f"signs centred within context, lam {fx or 'by folds'}", run(dd, o, h, seed=1, fixed=fx))
