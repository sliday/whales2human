"""Second program, written from plan.md alone.  python -I second.py [blind|score]"""
import re, sys, warnings
import numpy as np, rdata
warnings.simplefilter("ignore")
MODE = sys.argv[1] if len(sys.argv) > 1 else "blind"
BLIND = MODE != "score"
WH = {"sw05_196a": (0.190161, 373.41, 5), "sw05_199a": (0.189949, 373.41, 5), "sw05_199b": (0.190207, 522.29, 2),
      "sw05_199c": (0.190205, 522.29, 5), "sw10_147a": (0.190461, 671.18, 5), "sw10_149a": (0.190464, 671.18, 5)}
GAP = (2*3600 + 46, 2*3600 + 29*60 + 36)
O0 = dict(ties="drawn", grey="line", grid="edge", near=False, gapclock="table", place=True, quiet=False, fallback=False, scale="all")

def drawing():
    out = {}
    for p in re.findall(r"<path ([^>]*)/>", open("in/p106.svg").read()):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', p))
        if "transform" not in a: continue
        tr = [float(x) for x in a["transform"][7:-1].split(",")]
        w = [k for k, v in WH.items() if abs(tr[0]-v[0]) < 5e-7 and abs(tr[5]-v[1]) < .02][0]
        rgb = tuple(round(float(x)) for x in re.findall(r"([\d.]+)%", a["stroke"]))
        xy = np.array(re.findall(r"-?[\d.]+(?:e-?\d+)?", a["d"]), float).reshape(-1, 2)
        out.setdefault(w, []).append((rgb, float(a["stroke-width"]), "Z" in a["d"], xy))
    return out

def panel(w, items, o):
    """clock (s of the drawing) and depth (m) of curve corners and circles"""
    blk = [xy for rgb, lw, z, xy in items if rgb == (0, 0, 0) and lw == .14]
    x0 = min(q[:, 0].min() for q in blk); bot = min(q[:, 1].min() for q in blk); top = max(q[:, 1].max() for q in blk)
    up = sorted({q[0, 0] for q in blk if q[0, 0] == q[1, 0] and abs(q[1, 1]-q[0, 1]) < 20 and q[:, 1].max() == top})
    lev = sorted({q[0, 1] for q in blk if q[0, 1] == q[1, 1] and abs(q[1, 0]-q[0, 0]) < 20 and q[:, 0].min() == x0})
    gap = np.median(np.diff(lev)); lev = [y for i, y in enumerate(lev) if i == 0 or abs(y-lev[i-1]-gap) < 5]   # drops the frame corner on the tags of 2010
    sx = WH[w][2]*3600*(len(up)-1)/(up[-1]-up[0]); sy = 500*(len(lev)-1)/(lev[-1]-lev[0])
    if o["scale"] == "least": sx = WH[w][2]*3600/np.diff(up).min()      # ticks are up to 1 unit unequal: smallest gap instead of the whole axis
    f = lambda q: np.c_[(q[:, 0]-up[0])*sx, (lev[-1]-q[:, 1])*sy]
    c = np.vstack([q for rgb, lw, z, q in items if (rgb == (50, 50, 50) and not z) or (o["grey"] == "all" and rgb == (31, 31, 31) and lw == .14)])
    c = f(c); c = c[np.argsort(c[:, 0], kind="stable")] if o["ties"] != "depth" else c[np.lexsort((c[:, 1], c[:, 0]))]
    if o["ties"] == "mean": u = np.unique(c[:, 0]); c = np.c_[u, [c[c[:, 0] == x, 1].mean() for x in u]]
    r = [(q.min(0)+q.max(0))/2 for rgb, lw, z, q in items if rgb == (85, 16, 0) and lw == .14 and z]
    return c, f(np.array(r)), sx, sy

def clock(t, d, c):
    best = (np.inf, None)
    for s in range(-300, 301, 5):                      # drawing clock = table clock + s
        x = t+s; k = (x >= c[0, 0]) & (x <= c[-1, 0])
        if k.mean() < .2: continue
        m = np.median(abs(np.interp(x[k], c[:, 0], c[:, 1])-d[k]))
        if m < best[0]: best = (m, s)
    return best

def place(t, d, circ, sx, o):
    got = []
    for x, y in circ:
        g = np.arange(x-sx, x+sx+1e-9, 2) if o["grid"] == "edge" else x+2*np.arange(-(sx//2), sx//2+1) if o["grid"] == "mid" else np.arange(np.ceil(x-sx), x+sx+1e-9, 2)
        if not o["place"]: got.append(x); continue
        g = g[(g >= t[0]) & (g <= t[-1])]
        if not len(g): continue
        e = abs(np.interp(g, t, d)-y)
        if e.min() > 15: continue
        cost = e+.02*abs(g-x)
        if o["near"]: cost = np.where(e > 15, np.inf, cost)
        got.append(g[np.argmin(cost)])
    return np.array(got)

def dives(t, d):
    deep = d > 10; ok = np.r_[abs(np.diff(t)-60) < 5]; out = []; i = 0
    while i < len(d):
        if not deep[i]: i += 1; continue
        j = i
        while j+1 < len(d) and deep[j+1]: j += 1
        if j > i and i > 0 and j+1 < len(d) and np.isfinite(d[i-1:j+2]).all() and ok[i-1:j+1].all(): out.append((i, j))
        i = j+1
    return out

def whale(w, items, tab, o):
    t, d = tab.sfromtot.values.astype(float), tab.depth_first.values.astype(float); nb = tab.nBUZZ.values.astype(float)
    c, circ, sx, sy = panel(w, items, o); med, s = clock(t, d, c)
    sc = place(t, d, circ-[s, 0], sx, o)
    sound = np.isfinite(nb) & (t+60 <= c[-1, 0]-s)
    g = np.array(GAP) - (s if o["gapclock"] == "drawing" else 0)
    if w == "sw05_199c": sound &= ~((t < g[1]) & (t+60 > g[0]))
    if o["quiet"]: sound &= ~tab.Session.astype(str).isin(["PB_BBN", "PB_KWM", "PAS_mf", "HPAS", "HPAS_ds", "NS"]).values
    if BLIND: nb = np.full(len(nb), np.nan)            # outcome wiped here
    D = dives(t, d); M = []; rc, pi = tab.RC_prop.values.astype(float), np.degrees(tab.pitch_mean.values.astype(float))
    for k, (i, j) in enumerate(D):
        for r in range(i+1, j+1):
            if d[r] < 30 or d[r-1]-d[r] < 18 or not sound[r:j+1].all(): continue
            down = np.nan if BLIND else float((d[r+1:j+1] > d[r]+10).any()); bz = np.nan if BLIND else float((nb[r+1:j+1] > 0).any())
            last = np.nan
            if not BLIND: q = np.where(nb[:r+1] > 0)[0]; last = np.log(1+min(60, r-q[-1] if len(q) else 60))
            M.append((k, d[r], d[r-1]-d[r], ((sc >= t[r]) & (sc < t[r]+60)).any(), down, bz, max(down, bz) if not BLIND else np.nan,
                      float(rc[r] > 6) if np.isfinite(rc[r]) else np.nan, last, r-i, d[i:r+1].max()-d[r], pi[r-1], pi[r]))
    M = np.array(M, float).reshape(-1, 13)
    info = [len(circ), len(sc), sx, sy, s, med, len(t), int((~sound).sum()), len(D), len(M), int(M[:, 3].sum())]
    return M, info

def pairs(M, extra=None):
    """row i: list of the chosen moment in each other dive"""
    out = []; z = np.arange(len(M))
    for m in M:
        lim = max(10, .2*m[1]); a, b = abs(M[:, 1]-m[1]), abs(M[:, 2]-m[2])
        ok = (M[:, 0] != m[0]) & (a <= lim) & (b <= 18)
        if extra: q = abs(M[:, extra[0]]-m[extra[0]]); ok &= ~(q > extra[1])      # a missing value is no obstacle
        c = np.where(ok, a/lim+b/18, np.inf)
        out.append([z[M[:, 0] == k][np.argmin(c[M[:, 0] == k])] for k in np.unique(M[ok, 0])])
    return out

def cases(M, P, marks, fallback=False):
    r = []
    for k in np.unique(M[marks, 0]):
        q = [i for i in np.where(marks & (M[:, 0] == k))[0]]
        q = [i for i in q if P[i]][:1] if fallback else [i for i in q[:1] if P[i]]
        r += q
    return r

def score(name, Ms, col=6, extra=None, turns=200000, keep=None, show=False):
    rng = np.random.default_rng(1); tot = np.zeros(turns); obs = 0; rows = []
    for w, M in Ms.items():
        if (keep and w not in keep) or not len(M): continue
        P = pairs(M, extra); ex = np.array([M[p, col].mean() if p else np.nan for p in P]); mk = M[:, 3] > 0; n = len(M)
        S = [cases(M, P, np.roll(mk, h)) for h in range(n)]; v = np.array([(ex[q]-M[q, col]).sum() if q else 0 for q in S])
        tot += v[rng.integers(0, n, turns)]; q = S[0]
        rows.append((w, len(q), M[q, col].sum() if q else 0, ex[q].sum() if q else 0, v[0]))
    real = sum(r[4] for r in rows); p = (1+(tot >= real-1e-9).sum())/(1+turns); u = [r for r in rows if r[1]]
    lo = min([real-r[4] for r in u]) if u else np.nan
    print(f"{name:46s} cases {sum(r[1] for r in rows):3d}  whales {len(u)}  seen {sum(r[2] for r in rows):4.0f}  expected {sum(r[3] for r in rows):6.2f}  chance {p:.5f}  smallest without one whale {lo:6.2f}")
    if show:
        for r in rows: print("     %s cases %d seen %d expected %.2f" % r[:4])
        x = np.array([r[4]/r[1] for r in u]); sg = np.array(np.meshgrid(*[[1, -1]]*len(x))).reshape(len(x), -1).T
        print(f"     lower {(x > 1e-9).sum()}, higher {(x < -1e-9).sum()}, exact sign chance {((sg*x).sum(1) >= x.sum()-1e-9).mean():.4f}")
    return sum(r[1] for r in rows), len(u), sum(r[2] for r in rows), sum(r[3] for r in rows), p, lo

if __name__ == "__main__":
    tab = rdata.read_rda("in/Manuscript_mtab_etab.Rd")["mtab"]; tab = {w: tab[tab.Tag_ID.astype(str) == w] for w in WH}; dr = drawing()
    def run(**k): o = {**O0, **k}; return {w: whale(w, dr[w], tab[w], o) for w in WH}
    if BLIND:
        def show(name, full=False, **k):
            R = run(**k); T = np.zeros(6, int)
            if full: print("whale      circles placed s/step m/step shift  diff minutes nosound dives moments marked cases")
            for w, (M, i) in R.items():
                nc = len(cases(M, pairs(M), M[:, 3] > 0, {**O0, **k}["fallback"]))
                if full: print(f"{w}  {i[0]:5d} {i[1]:6d} {i[2]:6.2f} {i[3]:6.3f} {i[4]:5d} {i[5]:5.2f} {i[6]:7d} {i[7]:7d} {i[8]:5d} {i[9]:7d} {i[10]:6d} {nc:5d}")
                T += [i[0], i[1], i[8], i[9], i[10], nc]
            print(f"{name:44s} circles {T[0]} placed {T[1]} dives {T[2]} moments {T[3]} marked {T[4]} cases {T[5]}  | cases/whale", [len(cases(M, pairs(M), M[:, 3] > 0, {**O0, **k}["fallback"])) for M, _ in R.values()], "shift", [i[4] for _, i in R.values()], "diff", [round(float(i[5]), 1) for _, i in R.values()])
        show("main reading", True)
        show("time scale from the smallest tick gap", True, scale="least")
        show("ties by depth", ties="depth"); show("ties averaged", ties="mean"); show("buzz rings in the curve too", grey="all")
        show("seconds counted from the middle", grid="mid"); show("whole seconds", grid="whole"); show("best second must be within 15 m", near=True)
        show("gap on the clock of the drawing", gapclock="drawing"); show("first marked moment WITH a like one", fallback=True)
        show("circles at their middle", place=False); show("without sound sessions", quiet=True)
    else:
        A = {w: x[0] for w, x in run().items()}; Y5 = [w for w in WH if w[:4] == "sw05"]; Y10 = [w for w in WH if w[:4] == "sw10"]
        r = score("THE RULE", A, show=True); d = score("only going down again", A, 4, show=True); b = score("only a buzz", A, 5, show=True)
        v = "NO DECISION" if r[0] < 10 or r[1] < 5 else "HELD" if r[2] < r[3] and r[4] < .05 and r[5] > 0 and d[2] < d[3] else "NOT HELD"
        print("VERDICT", v); print("--- also reported")
        score("2005", A, keep=Y5); score("2010", A, keep=Y10); score("without sw05_196a", A, keep=[w for w in WH if w != "sw05_196a"])
        for n, c, l in [("regular clicking", 7, .5), ("last buzz", 8, .7), ("time into the dive", 9, 10), ("climb so far", 10, 100), ("pitch the minute before", 11, 20), ("pitch in the same minute", 12, 20)]: score("alike also in "+n, A, extra=(c, l))
        score("without sound sessions", {w: x[0] for w, x in run(quiet=True).items()}); score("circles at their middle", {w: x[0] for w, x in run(place=False).items()})
