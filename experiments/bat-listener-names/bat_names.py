"""Does a fruit bat's call tell whom it is meant for, once caller, situation, night, microphone and hour are kept?

usage: bat_names.py calibrate SELECTION.csv FEATURES.npz [part]   shuffled and made-up labels only
       bat_names.py score     SELECTION.csv FEATURES.npz          the real labels, once
       bat_names.py toy                                           made-up sound and labels
Every rule is in plan.md. NumPy only.
"""
import csv, sys
import numpy as np

NC, FOLDS, LAM = 40, 10, 1.0      # coefficients used (1 to 40, loudness left out), night folds, ridge strength
B_SCORE, B_SIM = 999, 99


# ---------- data ----------
def summarise(F, n):
    out, p = np.zeros((len(n), 2 * NC)), 0
    for i, k in enumerate(n):
        f = F[p:p + k, 1:NC + 1]; p += k
        if k: out[i] = np.r_[f.mean(0), np.log(f.std(0) + 1.0)]
        else: out[i] = np.nan
    return out


def load(sel, npz):
    rows = {int(r["file_id"]): r for r in csv.DictReader(open(sel))}
    z = np.load(npz); ids = [int(i) for i in z["file_id"]]; r = [rows[i] for i in ids]
    d = dict(caller=np.array([int(x["caller"]) for x in r]), partner=np.array([int(x["partner"]) for x in r]),
             context=np.array([int(x["context"]) for x in r]), night=np.array([x["night"] for x in r]),
             channel=np.array([x["channel"] for x in r]), time=np.array([x["time"] for x in r], "M8[s]").astype(int),
             block=np.array([int(x["block"]) for x in r]), run=np.array([int(x["run"]) for x in r]))
    d["X"], d["G"] = summarise(z["V"], z["nv"]), summarise(z["B"], z["nb"])
    d["frames"], d["nv"] = z["V"], z["nv"]
    d["file_id"] = np.array(ids)
    return tidy(d)


def tidy(d):
    """Caller by time; runs numbered over the whole table; blocks left with one run are dropped."""
    n = len(d["caller"]); key = d["block"] * 10000 + d["run"]
    d["r"] = np.unique(key, return_inverse=True)[1]; d["b"] = np.unique(d["block"], return_inverse=True)[1]
    d["n"] = n
    return d


def centre(M, g):
    k = np.bincount(g)
    return M - np.stack([np.bincount(g, M[:, j]) / k for j in range(M.shape[1])], 1)[g]


def whiten(X, g):
    """Within-block deviations, scaled by their own covariance over all callers. Labels play no part."""
    X = np.where(np.isfinite(X), X, np.nanmean(X, 0)); C = centre(X, g); C = C / C.std(0)
    w, U = np.linalg.eigh(C.T @ C / len(C)); return C @ U / np.sqrt(w + 0.05 * w.max())


# ---------- the strict test ----------
def night_folds(night, seed=1):
    u, i = np.unique(night, return_inverse=True)
    return np.random.default_rng(seed).permutation(len(u))[i] % FOLDS


class Strict:
    """Pairs of calls of one block to two partners. Is the pair put the right way round? Chance is one half."""

    def __init__(self, d, Z, how="own", train=None, test=None):
        self.d = d; c, f = d["caller"], night_folds(d["night"]); n = d["n"]
        self.callers = np.unique(c); self.cls = np.unique(d["partner"]); self.b = d["b"]; self.r = d["r"]
        train = np.ones(n, bool) if train is None else train; self.test = np.ones(n, bool) if test is None else test
        H = np.zeros((n, n)); lam = LAM * Z.shape[1]
        for q in self.callers:
            for k in range(FOLDS):
                te = np.flatnonzero((c == q) & (f == k) & self.test)
                tr = np.flatnonzero(((c == q) if how == "own" else (c != q)) & (f != k) & train)
                if len(te) and len(tr):
                    A = Z[tr]; H[np.ix_(te, tr)] = Z[te] @ np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T)
        self.H, self.how = H, how
        i, j = [], []
        for v in np.split(np.argsort(self.b, kind="stable"), np.cumsum(np.bincount(self.b))[:-1]):
            v = v[self.test[v]]
            a, e = np.triu_indices(len(v), 1); i.append(v[a]); j.append(v[e])
        i, j = np.concatenate(i), np.concatenate(j); ok = self.r[i] != self.r[j]; self.i, self.j = i[ok], j[ok]
        fr = np.unique(self.r, return_index=True)[1]; self.first, self.rb = fr, self.b[fr]
        self.order = np.argsort(self.rb, kind="stable")
        self.nr = np.bincount(self.rb); self.bc = c[np.unique(self.b, return_index=True)[1]]

    def shuffle(self, lab, rng):
        """Deal the partners of the runs again inside every block."""
        rl = lab[self.first]; o = np.lexsort((rng.random(len(rl)), self.rb)); new = np.empty_like(rl); new[self.order] = rl[o]
        return new[self.r]

    def scores(self, lab, S=None, known=None):
        K = np.searchsorted(self.cls, lab)
        if S is None:
            Y = np.zeros((len(lab), len(self.cls))); Y[np.arange(len(lab)), K] = 1
            S = self.H @ centre(Y, self.b)
        i, j = self.i, self.j; a, b = K[i], K[j]; ok = a != b; i, j, a, b = i[ok], j[ok], a[ok], b[ok]
        m = S[i, a] - S[i, b] - S[j, a] + S[j, b]; right = np.where(m == 0, 0.5, m > 0)
        if known is not None:                              # partners without calls of their own in the table
            q = known[a] & known[b]; right, i = right[q], i[q]; m = m[q]
        if self.how != "own" or not self.test.all():
            right = right[m != 0]; i = i[m != 0]          # partners the training calls do not hold
        nb = len(self.nr); num = np.bincount(self.b[i], right, nb); den = np.bincount(self.b[i], minlength=nb)
        w = np.where(den > 0, self.nr - 1, 0); sh = np.where(den > 0, num / np.maximum(den, 1), 0)
        W = np.array([w[self.bc == q].sum() for q in self.callers]); T = np.array([(w * sh)[self.bc == q].sum() for q in self.callers])
        return np.where(W > 0, T / np.maximum(W, 1), np.nan), W

    def run(self, lab, B, rng, S=None, known=None):
        """share right per caller, and the same for B new deals"""
        o, W = self.scores(lab, S, known); N = np.array([self.scores(self.shuffle(lab, rng), S, known)[0] for _ in range(B)])
        return o, N, W


def pval(o, N, use=None):
    use = np.ones(len(o), bool) if use is None else use
    t, n = np.nanmean(o[use]), np.nanmean(N[:, use], 1); return t, n.mean(), n.std(), (1 + (n >= t - 1e-12).sum()) / (1 + len(n))


def verdict(o, N, og=None, Ng=None):
    """The rule of the plan. og, Ng: the same test on the background before the voice."""
    t, m, s, p = pval(o, N); top = np.argmax(np.nan_to_num(o - N.mean(0), nan=-1)); use = np.arange(len(o)) != top
    p2 = pval(o, N, use)[3]; r = dict(t=t, null=m, sd=s, p=p, top=top, p_without=p2)
    yes = p <= 0.05 and p2 <= 0.05
    if og is not None:
        r["p_background"] = pval(og, Ng)[3]; r["t_background"] = pval(og, Ng)[0]; r["p_over"] = pval(o - og, N - Ng)[3]
        if yes and r["p_background"] <= 0.05 and r["p_over"] > 0.05: yes = False; r["place"] = True
    r["yes"] = yes
    return r


# ---------- a published-style test: one call left out, free shuffle, nothing kept ----------
class Loose:
    def __init__(self, d, X, top=3):
        X = np.where(np.isfinite(X), X, np.nanmean(X, 0)); X = (X - X.mean(0)) / X.std(0); self.parts = []; self.top = top; self.d = d
        for q in np.unique(d["caller"]):
            v = np.flatnonzero(d["caller"] == q); A = np.c_[X[v], np.ones(len(v))]
            G = np.linalg.solve(A.T @ A + LAM * X.shape[1] * np.eye(A.shape[1]), A.T); H = A @ G
            self.parts.append((v, H, 1 / (1 - np.diag(H))))

    def ba(self, lab, keep=None):
        out = []
        for v, H, q in self.parts:
            l = lab[v]; u, k = np.unique(l, return_counts=True); u = u[np.argsort(-k)][:self.top] if keep is None else keep[len(out)]
            Y = (l[:, None] == u).astype(float); w = Y.sum(1) > 0; Y2 = Y - Y[w].mean(0); Y2[~w] = 0
            S = (H @ Y2 - np.diag(H)[:, None] * Y2) * q[:, None]; hit = S[w].argmax(1) == Y[w].argmax(1); t = Y[w].argmax(1)
            out.append(np.mean([hit[t == k].mean() for k in range(len(u)) if (t == k).any()]))
        return np.array(out)

    def p(self, lab, B, rng, within=None):
        """within: labels are dealt again only among calls with the same value (run by run is not kept)"""
        t = self.ba(lab).mean(); n = []
        for _ in range(B):
            g = self.d["caller"] if within is None else within
            o = np.lexsort((rng.random(len(lab)), g)); s = np.argsort(g, kind="stable"); new = np.empty_like(lab); new[s] = lab[o]
            n.append(self.ba(new).mean())
        n = np.array(n); return t, n.mean(), (1 + (n >= t).sum()) / (B + 1)


# ---------- made-up labels and planted names ----------
def plant(d, Z, lab, size, rng, shared=False, part=1.0):
    """Add a fixed direction for every caller and partner (or for every partner) to the measures."""
    key = lab if shared else d["caller"] * 1000 + lab; u, k = np.unique(key, return_inverse=True)
    v = rng.standard_normal((len(u), Z.shape[1])) * size; on = rng.random(len(lab)) < part
    return Z + v[k] / np.sqrt(part) * on[:, None]


def world(kind, d, rng):
    """Labels with a cause that is not the partner; the sound is the real one."""
    lab = np.empty(d["n"], int); c = d["caller"]
    for q in np.unique(c):
        v = np.flatnonzero(c == q); u, k = np.unique(d["partner"][v], return_counts=True); base = np.log(k / k.sum())
        r = d["r"][v]; ru, fi, ri = np.unique(r, return_index=True, return_inverse=True); vf = v[fi]
        if kind == "night":  g = np.unique(d["night"][vf], return_inverse=True)[1]
        if kind == "hour":   g = np.unique((d["time"][vf] % 86400) // 7200, return_inverse=True)[1]
        if kind == "place":  g = np.unique(np.char.add(d["channel"][vf], d["context"][vf].astype(str)), return_inverse=True)[1]
        if kind == "bout":   # partners stay on: the real order of partners, moved along by a random number of runs
            o = np.argsort(d["time"][vf]); s = d["partner"][vf][o]; new = np.empty_like(s); new[o] = np.roll(s, rng.integers(20, len(s) - 20)); lab[v] = new[ri]; continue
        L = base + 1.5 * rng.standard_normal((g.max() + 1, len(u))); P = np.exp(L); P /= P.sum(1, keepdims=True)
        lab[v] = u[np.array([rng.choice(len(u), p=P[a]) for a in g])][ri]
    return lab


def live(S, lab):
    """blocks that hold two partners under made-up labels"""
    b = S.b; mn = np.full(len(S.nr), 9999); mx = np.zeros(len(S.nr), int); np.minimum.at(mn, b, lab); np.maximum.at(mx, b, lab); return (mn < mx).sum()


def summary(d, out=print):
    out("calls", d["n"], "runs", d["r"].max() + 1, "blocks", d["b"].max() + 1, "nights", len(np.unique(d["night"])))


def calibrate(d, part, seed=7):
    rng = np.random.default_rng(seed); Z, G = whiten(d["X"], d["b"]), whiten(d["G"], d["b"]); summary(d)
    S, SG = Strict(d, Z), Strict(d, G)
    if part in ("size", "all"):
        L = Loose(d, d["X"]); ng = np.unique(np.char.add(d["caller"].astype(str), d["night"]), return_inverse=True)[1]
        print("published size is 0.08 above labels dealt again inside the night (0.526 against 0.447, outside re-test of 7 females)")
        sd = np.nanstd(centre(np.where(np.isfinite(d["X"]), d["X"], np.nanmean(d["X"], 0)), d["b"]), 0)
        for size in (0, .03, .04, .05, .06, .08, .10, .20):
            e, t2 = [], []
            for _ in range(20):
                lab = S.shuffle(d["partner"], rng); kk = np.unique(d["caller"] * 1000 + lab, return_inverse=True)[1]
                v = rng.standard_normal((kk.max() + 1, 2 * NC)) * size
                L2 = Loose(d, d["X"] + v[kk] * sd); t, m, p = L2.p(lab, 10, rng, ng); e.append(t - m)
                Z2 = whiten(d["X"] + v[kk] * sd, d["b"]); S2 = Strict(d, Z2); t2.append(np.nanmean(S2.scores(lab)[0]))
            print("size %.2f  loose excess %.3f +- %.3f   strict share right %.3f" % (size, np.mean(e), np.std(e), np.mean(t2)), flush=True)
    if part.startswith("power") or part == "all":
        sizes = [float(x) for x in part.split(":")[1].split(",")] if ":" in part else [0, .2]
        sd = np.std(centre(np.where(np.isfinite(d["X"]), d["X"], np.nanmean(d["X"], 0)), d["b"]), 0)
        for size in sizes:
            for shared, pt in ((False, 1.0), (False, 0.33), (True, 1.0)) if size else ((False, 1.0),):
                y, yo, t, n = 0, 0, [], 60
                for _ in range(n):
                    lab = S.shuffle(d["partner"], rng); X = plant(d, d["X"] / sd, lab, size, rng, shared, pt) * sd
                    Z2 = whiten(X, d["b"]); S2 = Strict(d, Z2); o, N, W = S2.run(lab, B_SIM, rng); og, Ng, _ = SG.run(lab, B_SIM, rng)
                    y += verdict(o, N, og, Ng)["yes"]; t.append(np.nanmean(o))
                    O = Strict(d, Z2, "others"); o, N, W = O.run(lab, 49, rng); yo += pval(o, N)[3] <= 0.05
                print("size %.2f shared %d in part %.2f: strict yes %d of %d, mean share %.3f; across callers yes %d of %d" % (size, shared, pt, y, n, np.mean(t), yo, n), flush=True)
    if part in ("travel", "all"):
        X = np.where(np.isfinite(d["X"]), d["X"], np.nanmean(d["X"], 0)); sd = np.std(centre(X, d["b"]), 0); sl = d["context"] == 12; n = 60
        print("situations other than the sleeping cluster: calls", (~sl).sum(), "blocks", len(np.unique(d["b"][~sl])))
        for size, bound in ((0, 0), (.05, 0), (.06, 0), (.08, 0), (.10, 0), (.06, 1), (.10, 1)):
            y1 = y3 = 0; t = []
            for _ in range(n):
                lab = S.shuffle(d["partner"], rng); key = d["caller"] * 100000 + lab * 100 + (d["context"] if bound else 0); u, k = np.unique(key, return_inverse=True)
                Z2 = whiten(X + (rng.standard_normal((len(u), 2 * NC)) * size)[k] * sd, d["b"])
                o, N, W = Strict(d, Z2).run(lab, 49, rng); y1 += verdict(o, N)["yes"]
                o, N, W = Strict(d, Z2, "own", sl, ~sl).run(lab, 49, rng); y3 += pval(o, N)[3] <= .05; t.append(np.nanmean(o))
            print("size %.2f sign %s: strict yes %d of %d; carried to other situations yes %d of %d, mean share %.3f" % (size, "bound to the situation" if bound else "the same in all", y1, n, y3, n, np.mean(t)), flush=True)
    if part in ("echo", "all"):
        X = np.where(np.isfinite(d["X"]), d["X"], np.nanmean(d["X"], 0)); n = 40
        for sh in (0, .05, .1, .2, .3):
            y1 = y4 = 0
            for _ in range(n):
                lab = S.shuffle(d["partner"], rng); X2 = X.copy()
                for i in np.flatnonzero(rng.random(d["n"]) < sh):
                    q = np.flatnonzero(d["caller"] == lab[i])
                    if len(q): X2[i] = X[rng.choice(q)]
                o, N, W = Strict(d, whiten(X2, d["b"])).run(lab, 49, rng); y1 += verdict(o, N)["yes"]
                X0 = (X2 - X2.mean(0)) / X2.std(0); o, N, W = S.run(lab, 49, rng, listener_voice(d, X0), np.isin(S.cls, S.callers)); y4 += pval(o, N)[3] <= .05
            print("the listener's voice in %.0f%% of the calls: strict yes %d of %d, voice check yes %d of %d" % (100 * sh, y1, n, y4, n), flush=True)
    if part in ("false", "all"):
        L = Loose(d, d["X"])
        for kind in ("night", "bout", "hour", "place"):
            a = b = 0; n = 40; lb = []
            for _ in range(n):
                lab = world(kind, d, rng); lb.append(live(S, lab)); o, N, W = S.run(lab, B_SIM, rng); og, Ng, _ = SG.run(lab, B_SIM, rng)
                a += verdict(o, N, og, Ng)["yes"]; b += L.p(lab, 39, rng)[2] <= 0.05
            print("%-6s world: published-style test says yes %d of %d, strict %d of %d, blocks with two partners %.0f" % (kind, b, n, a, n, np.mean(lb)), flush=True)
        a = b = 0; n = 200
        for _ in range(n):
            lab = S.shuffle(d["partner"], rng); o, N, W = S.run(lab, B_SIM, rng); og, Ng, _ = SG.run(lab, B_SIM, rng); v = verdict(o, N, og, Ng); a += v["yes"]; b += v["p"] <= .05
        print("partners dealt again in the block: strict yes %d of %d, first condition alone %d" % (a, n, b), flush=True)


def listener_voice(d, Z0):
    """Scores of each call for the own voice of every bat, learned from calls of the other callers on other nights."""
    c, f = d["caller"], night_folds(d["night"]); cls = np.unique(d["partner"]); S = np.zeros((d["n"], len(cls)))
    A = np.c_[Z0, np.ones(len(Z0))]
    for q in np.unique(c):
        for k in range(FOLDS):
            te, tr = (c == q) & (f == k), (c != q) & (f != k)
            Y = np.stack([(c[tr] == x) / max(1, (c[tr] == x).sum()) ** .5 for x in cls], 1).astype(float)
            w = 1 / np.sqrt(np.bincount(c)[c[tr]]); M = A[tr] * w[:, None]
            S[te] = A[te] @ np.linalg.solve(M.T @ M + 0.05 * np.eye(A.shape[1]), M.T @ Y)
    return S


def show(name, callers, o, N, W, v):
    print("\n%s: share right %.4f, chance %.4f (sd %.4f), p %.4f; without %s p %.4f%s" % (name, v["t"], v["null"], v["sd"], v["p"], callers[v["top"]], v["p_without"], "  YES" if v["yes"] else "  not shown"))
    for i, q in enumerate(callers):
        if np.isfinite(o[i]): print("   bat %d: %.3f against %.3f, p %.3f, weight %d" % (q, o[i], np.nanmean(N[:, i]), (1 + (N[:, i] >= o[i] - 1e-12).sum()) / (len(N) + 1), W[i]))


def score(d, B=B_SCORE):
    summary(d); lab = d["partner"]; Z, G = whiten(d["X"], d["b"]), whiten(d["G"], d["b"])
    S, SG = Strict(d, Z), Strict(d, G)
    o, N, W = S.run(lab, B, np.random.default_rng(11)); og, Ng, _ = SG.run(lab, B, np.random.default_rng(11))
    v = verdict(o, N, og, Ng); show("1 STRICT TEST", S.callers, o, N, W, v)
    print("   background before the voice: %.4f, p %.4f; voice over background p %.4f" % (v["t_background"], v["p_background"], v["p_over"]))
    O = Strict(d, Z, "others"); oo, No, Wo = O.run(lab, B, np.random.default_rng(12)); show("2 ACROSS CALLERS", S.callers, oo, No, Wo, verdict(oo, No))
    sl = d["context"] == 12
    C = Strict(d, Z, "own", sl, ~sl); oc, Nc, Wc = C.run(lab, B, np.random.default_rng(13)); show("3 LEARNED IN THE SLEEPING CLUSTER, TESTED ELSEWHERE", S.callers, oc, Nc, Wc, verdict(oc, Nc))
    X0 = np.where(np.isfinite(d["X"]), d["X"], np.nanmean(d["X"], 0)); X0 = (X0 - X0.mean(0)) / X0.std(0); V = listener_voice(d, X0)
    ov, Nv, Wv = S.run(lab, B, np.random.default_rng(14), V, np.isin(S.cls, S.callers)); show("4 THE LISTENER'S OWN VOICE IN THE CALL", S.callers, ov, Nv, Wv, verdict(ov, Nv))
    L = Loose(d, d["X"]); ng = np.unique(np.char.add(d["caller"].astype(str), d["night"]), return_inverse=True)[1]
    print("\n5 PUBLISHED-STYLE, three commonest partners, share right in each class averaged: %.4f, free deal %.4f, p %.3f" % L.p(lab, 199, np.random.default_rng(15)))
    print("  same, labels dealt again inside the night: %.4f against %.4f, p %.3f" % L.p(lab, 199, np.random.default_rng(16), ng))
    return v


def toy():
    """Four bats, 60 nights, made-up sound: caller, night, block and run effects and no name; then a name."""
    rng = np.random.default_rng(3); rows = []; b = 0
    for q in (1, 2, 3, 4):
        for n in range(60):
            for _ in range(2):
                k = rng.integers(2, 6); others = [x for x in (1, 2, 3, 4) if x != q]; s = [rng.choice(others)]
                while len(s) < k: s.append(rng.choice([x for x in others if x != s[-1]]))
                c = 11 if rng.random() < .3 else 12
                rows += [(q, s[r], c, "n%03d" % n, "1", 500000 + n * 86400 + b * 60 + r, b, r) for r in range(k) for _ in range(rng.integers(1, 3))]; b += 1
    d = {k: np.array([r[i] for r in rows]) for i, k in enumerate("caller partner context night channel time block run".split())}; tidy(d)
    f = lambda g, s: (rng.standard_normal((g.max() + 1, 2 * NC)) * s)[g]
    base = lambda: f(d["caller"], 1) + f(np.unique(d["night"], return_inverse=True)[1] * 10 + d["caller"], .7) + f(d["b"], .5) + f(d["r"], .5) + rng.standard_normal((d["n"], 2 * NC))
    d["X"], d["G"] = base(), base(); print("NO NAME"); v0 = score(d, 199)
    X = d["X"]; d["X"] = plant(d, X, d["partner"], .3, rng); print("\nA SIGN OF ITS OWN FOR EVERY CALLER AND PARTNER"); v1 = score(d, 199)
    d["X"] = plant(d, X, d["partner"], .3, rng, shared=True); print("\nONE SIGN FOR A PARTNER, USED BY ALL"); v2 = score(d, 199)
    assert not v0["yes"] and v1["yes"] and v2["yes"]; print("\ntoy checks passed")


if __name__ == "__main__":
    if sys.argv[1] == "toy": toy()
    else:
        d = load(sys.argv[2], sys.argv[3])
        calibrate(d, sys.argv[4] if len(sys.argv) > 4 else "all") if sys.argv[1] == "calibrate" else score(d)
