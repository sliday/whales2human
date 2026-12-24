"""Independent recount from METHOD.md. Data building, models, tests."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("OMP_NUM_THREADS","1")
import csv, sys, numpy as np
from collections import Counter
D = os.path.dirname(os.path.abspath(__file__))
FS = 250000.0
LAMS = [1,3,10,30,100,300]
NAMES = ["ln_n","ln_total","ln_med_seg","ln_med_pause","ln_rate","sd_ln_seg","ln_first_seg","ln_first_pause"]

def load(min_ctx=100, clip=False, addr_mode="strict"):
    held = set(open(f"{D}/in/held_out_days.txt").read().split())
    ann = []
    funnel = Counter()
    with open(f"{D}/in/Annotations.csv") as f:
        r = csv.reader(f); next(r)
        for row in r:
            v = [int(float(x)) for x in row[:10]]
            funnel["rows"] += 1
            if v[1] <= 0 or v[2] <= 0: continue
            funnel["emitter>0 & addressee>0"] += 1
            if not 2 <= v[3] <= 12: continue
            funnel["context 2-12"] += 1
            if v[5] == 0 or v[7] == 0: continue
            funnel["addressee action before & after known"] += 1
            ann.append(v)
    need = {a[0] for a in ann}
    info = {}
    with open(f"{D}/in/FileInfo.csv") as f:
        r = csv.reader(f); next(r)
        for row in r:
            fid = int(row[0])
            if fid in need:
                s = [float(x) for x in row[6:] if x.strip() != ""]
                info[fid] = (int(row[1]), row[5].strip(), np.array(s))
    cases = []
    for a in ann:
        if a[0] not in info: funnel["no file info"] += 1; continue
        tr, when, s = info[a[0]]
        if len(s) % 2: funnel["odd number of marks"] += 1; s = s[:-1]
        st, en = s[0::2], s[1::2]
        k = (en > a[8]) & (st < a[9])
        st, en = st[k], en[k]
        if len(st) < 2: funnel["under 2 segments"] += 1; continue
        if clip: st = np.maximum(st, a[8]); en = np.minimum(en, a[9])
        o = np.argsort(st, kind="stable"); st, en = st[o], en[o]
        dur = (en - st)/FS
        pau = np.maximum((st[1:] - en[:-1])/FS, 1e-3)
        if (dur <= 0).any(): funnel["non-positive duration"] += 1; dur = np.maximum(dur, 1/FS)
        tot = (en[-1] - st[0])/FS     # last end = end of the last segment
        n = len(st)
        x = [np.log(n), np.log(tot), np.log(np.median(dur)), np.log(np.median(pau)), np.log(n/tot),
             np.std(np.log(dur)), np.log(dur[0]), np.log(pau[0])]
        cases.append((a, tr, when, x, (a[9]-a[8])/FS, (a[9]-(en[-1]))/FS, len(s)//2))
    funnel[">=2 segments"] = len(cases)
    cc = Counter(c[0][3] for c in cases)
    keep = {c for c, m in cc.items() if m >= min_ctx}
    funnel["contexts dropped"] = str({c: m for c, m in cc.items() if c not in keep})
    cases = [c for c in cases if c[0][3] in keep]
    funnel["cases"] = len(cases)
    A = np.array([c[0] for c in cases])
    d = dict(file=A[:,0], em=A[:,1], ad=A[:,2], ctx=A[:,3], epre=A[:,4], apre=A[:,5], s0=A[:,8], s1=A[:,9], epost=A[:,6], apost=A[:,7],
             treat=np.array([c[1] for c in cases]), when=np.array([c[2] for c in cases]),
             X=np.array([c[3] for c in cases]), sect=np.array([c[4] for c in cases]), tail=np.array([c[5] for c in cases]),
             nfile=np.array([c[6] for c in cases]))
    d["y"] = np.isin(d["apost"], [2,4]).astype(float)
    d["day"] = np.array([w[:10] for w in d["when"]])
    d["hour"] = np.array([int(w[11:13]) for w in d["when"]])
    d["held"] = np.array([x in held for x in d["day"]])
    d["funnel"] = funnel; d["heldlist"] = held
    return d

def first_k(K, min_ctx=100):
    """The eight signs recomputed from the first K segments of each case (same case order as load())."""
    d = load(min_ctx); need = set(d["file"].tolist()); info = {}
    with open(f"{D}/in/FileInfo.csv") as f:
        r = csv.reader(f); next(r)
        for row in r:
            if int(row[0]) in need: info[int(row[0])] = np.array([float(x) for x in row[6:] if x.strip() != ""])
    out = []
    for f_, a, b in zip(d["file"], d["s0"], d["s1"]):
        s = info[f_]; s = s[:len(s)//2*2]; st, en = s[0::2], s[1::2]; k = (en > a) & (st < b); o = np.argsort(st[k], kind="stable")[:K]; st, en = st[k][o], en[k][o]
        dur = np.maximum((en-st)/FS, 1/FS); pau = np.maximum((st[1:]-en[:-1])/FS, 1e-3); tot = (en[-1]-st[0])/FS; n = len(st)
        out.append([np.log(n), np.log(tot), np.log(np.median(dur)), np.log(np.median(pau)), np.log(n/tot), np.std(np.log(dur)), np.log(dur[0]), np.log(pau[0])])
    return np.array(out)

def onehot(v, levels=None):
    if levels is None: levels = np.unique(v)
    return (v[:,None] == levels[None,:]).astype(float)

def base(d, drop=()):
    return np.hstack([onehot(d[k]) for k in ("ctx","epre","apre","em","ad") if k not in drop])

def scale(X, tr):
    m, s = X[tr].mean(0), X[tr].std(0)
    return np.clip((X - m)/np.where(s > 0, s, 1), -4, 4)

def fit(X, y, lam, w0=None, tol=1e-8, maxit=60, offset=None):
    """Newton with step halving. Returns coefficients (constant last), and final gradient size."""
    n, p = X.shape
    X1 = np.hstack([X, np.ones((n,1))]); R = np.full(p+1, float(lam)); R[-1] = 0
    w = np.zeros(p+1) if w0 is None else w0.copy()
    if w0 is None:
        m = np.clip(y.mean(), 1e-6, 1-1e-6); w[-1] = np.log(m/(1-m))
    def obj(w):
        e = X1 @ w
        return np.sum(np.logaddexp(0, e) - y*e) + 0.5*np.sum(R*w*w)
    f = obj(w); g = None
    for it in range(maxit):
        e = X1 @ w; q = 1/(1+np.exp(-e))
        g = X1.T @ (q - y) + R*w
        if np.abs(g).max() < tol*max(1, n**.5): break
        H = (X1*(q*(1-q))[:,None]).T @ X1; H[np.arange(p+1), np.arange(p+1)] += R + 1e-10
        step = np.linalg.solve(H, g); t = 1.0
        while True:
            w2 = w - t*step; f2 = obj(w2)
            if f2 <= f + 1e-9*abs(f) or t < 1e-6: break
            t /= 2
        w, f = w2, f2
    return w, np.abs(g).max()

def loss(w, X, y):
    e = X @ w[:-1] + w[-1]
    return np.logaddexp(0, e) - y*e

def flip(diff, day, rng, B=10000):
    u, inv = np.unique(day, return_inverse=True)
    s = np.bincount(inv, weights=diff)
    T = s.sum()
    t = (rng.integers(0, 2, (B, len(s)))*2.0 - 1) @ s
    return T, (1 + np.sum(t >= T - 1e-12))/(B+1), s

def design(d, tr, cols=range(8), extra=None, drop=()):
    """A, B, C matrices, signs scaled on tr."""
    b = base(d, drop)
    if extra is not None: b = np.hstack([b, extra])
    Z = scale(d["X"][:, list(cols)], tr); K = onehot(d["ctx"])
    I = (Z[:,:,None]*K[:,None,:]).reshape(len(Z), -1)
    return {"A": b, "B": np.hstack([b, Z]), "C": np.hstack([b, Z, I])}

def cvfolds(day, tr, rng, k=5):
    u = np.unique(day[tr]); f = rng.permutation(len(u)) % k
    m = dict(zip(u, f)); return np.array([m.get(x, -1) for x in day])

def run(d, tr, te, cols=range(8), seed=1, extra=None, drop=(), lams=LAMS, fixed=None, y=None, models="ABC", full=False):
    y = d["y"] if y is None else y
    rng = np.random.default_rng(seed); fold = cvfolds(d["day"], tr, rng); out = {}; ls = {}; M = design(d, tr, cols, extra, drop)
    gm = 0; cvtab = {}
    for m in models:
        if fixed is None:
            tot = np.zeros(len(lams))
            for k in range(5):
                itr = tr & (fold != k); iva = tr & (fold == k)
                Mk = design(d, itr, cols, extra, drop)[m]; w = None
                for i in range(len(lams)-1, -1, -1):
                    w, g = fit(Mk[itr], y[itr], lams[i], w); gm = max(gm, g)
                    tot[i] += loss(w, Mk[iva], y[iva]).sum()
            lam = lams[int(np.argmin(tot))]; cvtab[m] = tot
        else: lam = fixed[m] if isinstance(fixed, dict) else fixed
        w, g = fit(M[m][tr], y[tr], lam); gm = max(gm, g)
        ls[m] = loss(w, M[m][te], y[te]); out["lam"+m] = lam; out["w"+m] = w
    day = d["day"][te]; r2 = np.random.default_rng(seed+1000)
    pairs = [("Q1","A","B"),("Q2","B","C"),("both","A","C")]
    for q, a, b in pairs:
        if a in ls and b in ls:
            T, p, s = flip(ls[a]-ls[b], day, r2); out[q] = (T, p); out[q+"_days"] = s
    out["ls"] = ls; out["grad"] = gm; out["cv"] = cvtab
    return out

def counts(d):
    print("funnel:", {k: v for k, v in d["funnel"].items()})
    h = d["held"]
    for nm, k in (("open", ~h), ("held-out", h), ("all", h | ~h)):
        print(f"{nm:9s} cases {k.sum():6d} days {len(np.unique(d['day'][k])):4d} leavings {int(d['y'][k].sum()):5d} rate {d['y'][k].mean():.4f} files {len(np.unique(d['file'][k]))}")
    miss = [x for x in d["heldlist"] if x not in set(d["day"])]
    print("held-out days listed", len(d["heldlist"]), "without a case:", len(miss), sorted(miss)[:20])
    print("context: open cases/leave, held cases/leave")
    for c in np.unique(d["ctx"]):
        k = d["ctx"] == c
        print(f"  {c:3d}  {int((k&~h).sum()):6d} {int(d['y'][k&~h].sum()):5d}   {int((k&h).sum()):6d} {int(d['y'][k&h].sum()):5d}   rate {d['y'][k].mean():.3f}")

if __name__ == "__main__":
    d = load(); counts(d)
