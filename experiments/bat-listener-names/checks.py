"""Attempts to break the yes. All chosen AFTER the score.
usage: checks.py SELECTION.csv FEATURES.npz DATA_DIR [part ...]
"""
import csv, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bat_names as b

d = b.load(sys.argv[1], sys.argv[2]); part = set(sys.argv[4:]); lab = d["partner"]; B = 499
X = np.where(np.isfinite(d["X"]), d["X"], np.nanmean(d["X"], 0)); Z = b.whiten(X, d["b"])
ann = {int(r["FileID"]): r for r in csv.DictReader(open(sys.argv[3] + "/Annotations.csv")) if int(r["FileID"]) in set(d["file_id"])}
z = np.load(sys.argv[2]); off = np.r_[0, np.cumsum(z["nv"])]
MALE, FEMALE = {207, 208, 221, 231}, {211, 215, 216}


def sub(m):
    """the same table with only some calls; blocks left with one run drop out by themselves"""
    e = {k: (v[m] if isinstance(v, np.ndarray) and len(v) == d["n"] and k != "frames" else v) for k, v in d.items()}
    return b.tidy(e)


def line(name, S, seed=21, lab=lab, V=None, known=None):
    o, N, W = S.run(lab, B, np.random.default_rng(seed), V, known); v = b.verdict(o, N)
    print("%-62s share %.4f  chance %.4f  p %.3f  without %s p %.3f" % (name, v["t"], v["null"], v["p"], S.callers[v["top"]], v["p_without"]), flush=True); return o, N


def without(M, C):
    """take the block-wise link with the columns C out of M; labels play no part"""
    C = b.centre(C, d["b"]); C = C / np.maximum(C.std(0), 1e-9); q = b.centre(M, d["b"])
    return q - C @ np.linalg.lstsq(C, q, rcond=None)[0]


X0 = (X - X.mean(0)) / X.std(0); V = b.listener_voice(d, X0); known = np.isin(np.unique(lab), np.unique(d["caller"]))
if not part or "base" in part:
    line("as planned", b.Strict(d, Z))
    line("listener's voice, as planned", b.Strict(d, Z), V=V, known=known)

if not part or "order" in part:
    first = np.array([d["run"][d["block"] == q].min() for q in d["block"]]) == d["run"]; t0 = {q: d["time"][d["block"] == q].min() for q in np.unique(d["block"])}
    since = np.log1p(d["time"] - np.array([t0[q] for q in d["block"]])); o = np.lexsort((d["time"], d["block"])); gap = np.zeros(d["n"]); gap[o[1:]] = np.where(d["block"][o][1:] == d["block"][o][:-1], np.diff(d["time"][o]), 600); gap[o[0]] = 600
    second = np.r_[False, d["r"][1:] == d["r"][:-1]]
    C = np.c_[first, d["run"], since, np.log1p(gap), second, d["nv"], z["nb"]].astype(float)
    line("order in the block, pause, length of voice taken out", b.Strict(d, b.whiten(without(X, C), d["b"])))
    print("   order, pause and length alone:"); line("   these seven numbers alone", b.Strict(d, b.centre(C / np.maximum(C.std(0), 1e-9), d["b"])))

if not part or "acts" in part:
    A = np.array([[int(ann[i][k]) for k in ("Emitter pre-vocalization action", "Addressee pre-vocalization action", "Emitter post-vocalization action", "Addressee post-vocalization action")] for i in d["file_id"]])
    m = (A == [2, 2, 3, 3]).all(1); print("calls with both bats there before and staying after:", m.sum(), "of", len(m))
    e = sub(m); line("only these calls", b.Strict(e, b.whiten(e["X"], e["b"])), lab=e["partner"])
    m = d["context"] == 12; e = sub(m); line("only the sleeping cluster", b.Strict(e, b.whiten(e["X"], e["b"])), lab=e["partner"])

if not part or "voice" in part:
    line("ten voice scores taken out of the sound", b.Strict(d, b.whiten(without(X, V), d["b"])))
    f1 = np.array([d["run"][d["block"] == q].min() for q in d["block"]]) == d["run"]; line("ten voice scores and run number, first run, length taken out", b.Strict(d, b.whiten(without(X, np.c_[V, f1, d["run"], d["nv"], z["nb"]]), d["b"])))
    # which voice is it? learned from calls of all bats on other nights, the caller included
    f = b.night_folds(d["night"]); cl = np.unique(d["caller"]); P = np.zeros((d["n"], len(cl))); A = np.c_[X0, np.ones(d["n"])]
    for k in range(b.FOLDS):
        tr = f != k; w = 1 / np.sqrt(np.bincount(d["caller"])[d["caller"][tr]]); M = A[tr] * w[:, None]; Y = (d["caller"][tr][:, None] == cl) * w[:, None]
        P[~tr] = A[~tr] @ np.linalg.solve(M.T @ M + .05 * np.eye(A.shape[1]), M.T @ Y)
    old = np.isin(cl, [208, 211, 216, 231]); right = P.argmax(1) == np.searchsorted(cl, d["caller"]); print("the voice test names the labelled caller in %.0f%% of calls (nine bats)" % (100 * right.mean()))
    e = sub(right); line("only calls whose voice is that of the labelled caller (%d)" % right.sum(), b.Strict(e, b.whiten(e["X"], e["b"])), lab=e["partner"])
    P2 = b.listener_voice(e, (e["X"] - X.mean(0)) / X.std(0)); line("   listener's voice in these", b.Strict(e, b.whiten(e["X"], e["b"])), lab=e["partner"], V=P2, known=np.isin(np.unique(e["partner"]), np.unique(e["caller"])))
    O = b.Strict(e, b.whiten(e["X"], e["b"]), "others"); line("   across callers in these", O, lab=e["partner"])
    own = P[np.arange(d["n"]), np.searchsorted(cl, d["caller"])]; q = own >= np.median(own); e = sub(q); line("only the half most like the labelled caller (%d)" % q.sum(), b.Strict(e, b.whiten(e["X"], e["b"])), lab=e["partner"])

def own_voice(X):
    """is the voice that of the labelled caller? learned from calls of all nine bats on other nights; partners play no part"""
    X0 = (X - X.mean(0)) / X.std(0); f = b.night_folds(d["night"]); cl = np.unique(d["caller"]); P = np.zeros((d["n"], len(cl))); A = np.c_[X0, np.ones(d["n"])]
    for k in range(b.FOLDS):
        tr = f != k; w = 1 / np.sqrt(np.bincount(d["caller"])[d["caller"][tr]]); M = A[tr] * w[:, None]; Y = (d["caller"][tr][:, None] == cl) * w[:, None]
        P[~tr] = A[~tr] @ np.linalg.solve(M.T @ M + .05 * np.eye(A.shape[1]), M.T @ Y)
    return P.argmax(1) == np.searchsorted(cl, d["caller"])


if not part or "drop" in part:
    rng = np.random.default_rng(51); right = own_voice(X); n = 40; S0 = b.Strict(d, Z); sd = np.std(b.centre(X, d["b"]), 0)
    def both(X, m, l, B2=49):
        e = sub(m); q = b.whiten(X[m], e["b"]); r = []
        for how in ("own", "others"):
            o, N, W = b.Strict(e, q, how).run(l[m], B2, rng); r += [np.nanmean(o), b.pval(o, N)[3]]
        return r
    print("the filter of the voice against dropping as many calls of each caller by lot; share right and how often p <= .05")
    a = []
    for _ in range(n):
        m = np.zeros(d["n"], bool)
        for q in np.unique(d["caller"]): v = np.flatnonzero(d["caller"] == q); m[rng.permutation(v)[:right[v].sum()]] = True
        a.append(both(X, m, lab))
    a = np.array(a); f = both(X, right, lab, 499)
    print("  real partners, dropped by lot: strict %.3f (sd %.3f), yes %d of %d, as low as the filter %d; across callers %.3f (sd %.3f), yes %d, as low as the filter %d" % (a[:, 0].mean(), a[:, 0].std(), (a[:, 1] <= .05).sum(), n, (a[:, 0] <= f[0]).sum(), a[:, 2].mean(), a[:, 2].std(), (a[:, 3] <= .05).sum(), (a[:, 2] <= f[2]).sum()))
    for size, sh, name in ((.05, 0, "sign of 0.05"), (.06, 0, "sign of 0.06"), (0, .2, "partner's voice in 20% of calls"), (0, .3, "partner's voice in 30% of calls")):
        a, g = [], []
        for _ in range(n):
            l = S0.shuffle(lab, rng); X2 = b.plant(d, X / sd, l, size, rng) * sd if size else X.copy()
            for i in np.flatnonzero(rng.random(d["n"]) < sh):
                q = np.flatnonzero(d["caller"] == l[i])
                if len(q): X2[i] = X[rng.choice(q)]
            a.append(both(X2, own_voice(X2), l)); g.append(np.nanmean(b.Strict(d, b.whiten(X2, d["b"])).scores(l)[0]))
        a = np.array(a); print("  planted %-32s strict before %.3f, after the filter %.3f (sd %.3f), yes %d of %d" % (name, np.mean(g), a[:, 0].mean(), a[:, 0].std(), (a[:, 1] <= .05).sum(), n), flush=True)

if not part or "half" in part:
    F = z["V"]; h1, h2 = [], []
    for i in range(d["n"]):
        q = F[off[i]:off[i + 1], 1:b.NC + 1]; k = max(1, len(q) // 2); h1.append(q[:k]); h2.append(q[-k:])
    for name, h in (("first half of the voice read", h1), ("second half", h2)):
        H = np.array([np.r_[q.mean(0), np.log(q.std(0) + 1)] for q in h]); line(name, b.Strict(d, b.whiten(H, d["b"])))
        H0 = (H - H.mean(0)) / H.std(0); line("   listener's voice in it", b.Strict(d, b.whiten(H, d["b"])), V=b.listener_voice(d, H0), known=known)

if not part or "leak" in part:
    rng = np.random.default_rng(31); S0 = b.Strict(d, Z); n = 40
    print("how much could the listener's voice do? partners dealt again, then a share of calls replaced by calls of the partner")
    for sh in (0, .05, .1, .15, .2, .3, .4):
        s, v = [], []
        for _ in range(n):
            l = S0.shuffle(lab, rng); X2 = X.copy()
            for i in np.flatnonzero(rng.random(d["n"]) < sh):
                q = np.flatnonzero(d["caller"] == l[i])
                if len(q): X2[i] = X[rng.choice(q)]
            s.append(np.nanmean(b.Strict(d, b.whiten(X2, d["b"])).scores(l)[0])); v.append(np.nanmean(S0.scores(l, b.listener_voice(d, (X2 - X2.mean(0)) / X2.std(0)), known)[0]))
        s, v = np.array(s), np.array(v); print("  in %2.0f%% of calls: voice check %.3f (sd %.3f), strict test %.3f (sd %.3f), strict at 0.568 or more %d of %d" % (100 * sh, v.mean(), v.std(), s.mean(), s.std(), (s >= .5679).sum(), n), flush=True)

if not part or "knobs" in part:
    for lam in (.1, .3, 3, 10):
        b.LAM = lam; line("penalty %.1f" % lam, b.Strict(d, Z))
    b.LAM = 1.0; nf = b.night_folds
    for s in (2, 3, 4): b.night_folds = lambda n, seed=1, s=s: nf(n, s); line("other split of the nights, %d" % s, b.Strict(d, Z))
    def months(n, seed=1): u, i = np.unique(n, return_inverse=True); return i * b.FOLDS // len(u)
    b.night_folds = months; line("ten stretches of the calendar instead of drawn nights", b.Strict(d, Z)); b.night_folds = nf

if not part or "sex" in part:
    S = b.Strict(d, Z); K = np.searchsorted(S.cls, lab)
    for name, t in (("partners of one sex", lambda x, y: {x, y} <= MALE or {x, y} <= FEMALE), ("a male and a female", lambda x, y: (x in MALE and y in FEMALE) or (y in MALE and x in FEMALE))):
        keep = np.array([[t(x, y) for y in S.cls] for x in S.cls]); full = S.i, S.j
        def pairs(l, rng=None):
            Y = np.zeros((len(l), len(S.cls))); k = np.searchsorted(S.cls, l); Y[np.arange(len(l)), k] = 1; s = S.H @ b.centre(Y, S.b); i, j = full; a, e = k[i], k[j]; ok = keep[a, e] & (a != e); i, j, a, e = i[ok], j[ok], a[ok], e[ok]
            r = (s[i, a] - s[i, e] - s[j, a] + s[j, e]) > 0; nb = len(S.nr); den = np.bincount(S.b[i], minlength=nb); num = np.bincount(S.b[i], r, nb); g = den > 0
            return np.average(num[g] / den[g], weights=(S.nr - 1)[g]), g.sum()
        rng = np.random.default_rng(41); t0, nb = pairs(lab); N = np.array([pairs(S.shuffle(lab, rng))[0] for _ in range(B)]); print("%-22s blocks %d, share %.3f, chance %.3f, p %.3f (blocks pooled)" % (name, nb, t0, N.mean(), (1 + (N >= t0).sum()) / (B + 1)))

if not part or "need" in part:
    rng = np.random.default_rng(61); S0 = b.Strict(d, Z); sd = np.std(b.centre(X, d["b"]), 0); n = 40; al = np.unique(d["night"])
    print("how many blocks does the strict test need? a sign of the published size (0.055), planted after dealing again, on a share of the nights")
    for sh in (1, .5, .25, .12):
        y = 0; nb = []; nr = []
        for _ in range(n):
            l = S0.shuffle(lab, rng); X2 = b.plant(d, X / sd, l, .055, rng) * sd; m = np.isin(d["night"], rng.choice(al, int(sh * len(al)), replace=False)); e = sub(m)
            o, N, W = b.Strict(e, b.whiten(X2[m], e["b"])).run(l[m], 99, rng); y += b.verdict(o, N)["yes"]; nb.append(e["b"].max() + 1); nr.append(e["n"])
        print("  %3.0f%% of nights: blocks %.0f, calls %.0f, yes %d of %d" % (100 * sh, np.mean(nb), np.mean(nr), y, n), flush=True)
