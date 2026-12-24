"""Skeptic's check of T-2675, written from plan.md; imports nothing from the study's programs.
Part 1 repeats counts and the main comparison. Part 2 tries to break it. Chosen after reading the result.

usage: OMP_NUM_THREADS=1 python3 -I check.py DATA_DIR young.csv young.npz [deals]
"""
import csv, random, sys, warnings
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from functools import lru_cache
import numpy as np

D, SEL, NPZ = sys.argv[1:4]; DEALS = int(sys.argv[4]) if len(sys.argv) > 4 else 499
warnings.filterwarnings("ignore", "Mean of empty slice")
YOUNG = {"16", "17", "18", "19", "20"}

# ---------- 1. calls, blocks, runs from the two label files ----------
info = {r[0]: r for r in csv.reader(open(D + "/FileInfo.csv")) if r[1] in YOUNG}
ann = list(csv.DictReader(open(D + "/Annotations.csv"))); nlab = Counter(a["FileID"] for a in ann); step = Counter(); calls = []
for a in ann:
    f = info.get(a["FileID"])
    if not f: continue
    step["labelled"] += 1; e, p, s = (int(a[k]) for k in ("Emitter", "Addressee", "Context"))
    if e < 1 or p < 1 or e == p: step["not sure"] += 1; continue
    if s in (0, 6, 9): step["situation"] += 1; continue
    if nlab[a["FileID"]] > 1: step["several labels"] += 1; continue
    t = datetime.fromisoformat(f[5]); night = (t - timedelta(hours=12)).date().isoformat()
    calls.append((e, f[1], s, night, f[4], t, int(a["FileID"]), p))


def cut(cs):
    out = []
    for c in sorted(cs):
        o = out[-1] if out else None
        if o and o[-1][:5] == c[:5] and (c[5] - o[-1][5]).total_seconds() <= 600 and (c[5] - o[0][5]).total_seconds() <= 3600: o.append(c)
        else: out.append([c])
    out = [b for b in out if len({c[7] for c in b}) > 1]
    return [(b, np.cumsum([i > 0 and b[i - 1][7] != c[7] for i, c in enumerate(b)])) for b in out]


kept = calls
while True:
    bl = cut(kept); n = Counter()
    for b, r in bl:
        for k in range(r[-1] + 1): n[b[0][0], b[list(r).index(k)][7]] += 1
    new = [c for c in kept if n[c[0], c[7]] >= 10]
    if len(new) == len(kept): break
    kept = new
print("steps", dict(step), "left", len(kept), "in blocks", sum(len(b) for b, r in bl))
nn = sorted({b[0][3] for b, r in bl if b[0][0] == 215}); draw = set(random.Random(20261224).sample(nn, 45))
bl = [(b, r) for b, r in bl if b[0][0] != 215 or b[0][3] in draw]
T = []                                                          # one row per call read
for k, (b, r) in enumerate(bl):
    seen = Counter()
    for c, q in zip(b, r):
        seen[q] += 1
        if seen[q] <= 2: T.append((*c, k, q))
z = np.load(NPZ); where = {int(i): j for j, i in enumerate(z["file_id"])}; at = np.r_[0, np.cumsum(z["nv"])]; ab = np.r_[0, np.cumsum(z["nb"])]
assert {t[6] for t in T} == {int(r["file_id"]) for r in csv.DictReader(open(SEL))} == set(where)
caller, treat, sit, night, mic, when, fid, partner, block, run = (np.array(x) for x in zip(*T)); N = len(T)
runid = np.unique(block * 1000 + run, return_inverse=True)[1]
print("calls", N, "runs", runid.max() + 1, "blocks", len(bl), "nights", len(set(night)), "caller-nights", len(set(zip(caller, night))))
secs = np.array([w.timestamp() for w in when])
V = [z["V"][at[where[i]]:at[where[i] + 1]].astype(float) for i in fid]
F = np.array([np.r_[v[:, 1:41].mean(0), np.log(v[:, 1:41].std(0) + 1)] for v in V])
loud = np.array([[v[:, 0].mean(), v[:, 0].max(), np.log(v[:, 0].std() + 1)] for v in V])
size = np.bincount(block); runs_in = np.array([r[-1] + 1 for b, r in bl]); who = np.array([b[0][0] for b, r in bl])
inblock = lambda M: M - np.stack([np.bincount(block, m) / size for m in M.T], 1)[block]


def white(M, floor=.05):
    C = inblock(M); C = C / C.std(0); w, U = np.linalg.eigh(C.T @ C / len(C)); return C @ U / np.sqrt(w + floor * w.max())


# ---------- the strict test ----------
cls = np.unique(partner); un = np.unique(night)
I, J = [], []
for k in range(len(bl)):
    v = np.flatnonzero(block == k); a, b = np.triu_indices(len(v), 1); I.append(v[a]); J.append(v[b])
I, J = np.concatenate(I), np.concatenate(J); ok = runid[I] != runid[J]; I, J = I[ok], J[ok]
first = np.unique(runid, return_index=True)[1]; rblock = block[first]; rpart = partner[first]


def engine(X, seed=1, penalty=None, use=None):
    """out-of-night predictions as a matrix acting on the labels"""
    fold = dict(zip(un, np.random.default_rng(seed).permutation(len(un)) % 10)); fold = np.array([fold[x] for x in night]); pen = penalty or X.shape[1]; P = np.zeros((N, N))
    for q in np.unique(caller):
        for k in range(10):
            te, tr = np.flatnonzero((caller == q) & (fold == k)), np.flatnonzero((caller == q) & (fold != k))
            if len(te): P[np.ix_(te, tr)] = X[te] @ np.linalg.inv(X[tr].T @ X[tr] + pen * np.eye(X.shape[1])) @ X[tr].T
    return P


def shares(P, lab, S=None, known=None, pick=None):
    k = np.searchsorted(cls, lab)
    if S is None: S = P @ inblock(np.eye(len(cls))[k])
    m = k[I] != k[J]
    if known is not None: m &= known[k[I]] & known[k[J]]
    if pick is not None: m &= pick
    i, j = I[m], J[m]; d = (S[i, k[i]] - S[i, k[j]]) - (S[j, k[i]] - S[j, k[j]]); g = (d > 0) + .5 * (d == 0)
    tot = np.bincount(block[i], minlength=len(bl)); s = np.bincount(block[i], g, len(bl)) / np.maximum(tot, 1); w = np.where(tot > 0, runs_in - 1, 0)
    return np.array([np.average(s[who == q], weights=w[who == q]) if w[who == q].sum() else np.nan for q in np.unique(who)])


def deal(rng):
    new = rpart.copy()
    for k in range(len(bl)): v = slice(start[k], start[k + 1]); new[v] = rng.permutation(new[v])
    return new[runid]


start = np.r_[0, np.cumsum(runs_in)]; assert (np.diff(rblock) >= 0).all()


@lru_cache(None)
def ways(left, last):
    """orders of the remaining runs in which no partner follows itself"""
    if not sum(left): return 1
    return sum(ways(left[:x] + (left[x] - 1,) + left[x + 1:], x) for x in range(len(left)) if left[x] and x != last)


def deal_apart(rng):
    """as deal, but neighbouring runs go to different partners, as they do by construction in the real table"""
    new = rpart.copy()
    for k in range(len(bl)):
        u, c = np.unique(rpart[start[k]:start[k + 1]], return_counts=True); left, last = tuple(map(int, c)), -1
        for g in range(start[k], start[k + 1]):
            o = [(x, left[:x] + (left[x] - 1,) + left[x + 1:]) for x in range(len(u)) if left[x] and x != last]
            w = np.array([ways(l, x) for x, l in o], float); last, left = o[rng.choice(len(o), p=w / w.sum())]; new[g] = u[last]
    return new[runid]


def test(name, P=None, how=deal, seed=5, B=None, **kw):
    B = B or DEALS; rng = np.random.default_rng(seed); o = shares(P, partner, **kw); nul = np.array([shares(P, how(rng), **kw) for _ in range(B)])
    t, m = np.nanmean(o), np.nanmean(nul, 1); top = np.nanargmax(o - np.nanmean(nul, 0)); keep = np.arange(len(o)) != top
    p = lambda a, b: (1 + (b >= a - 1e-12).sum()) / (B + 1)
    print("%-66s %.4f  chance %.4f (sd %.4f)  p %.3f  without %d p %.3f" % (name, t, m.mean(), m.std(), p(t, m), np.unique(who)[top], p(np.nanmean(o[keep]), np.nanmean(nul[:, keep], 1))), flush=True)
    return o, nul


def rest(M, C):
    C = inblock(C); C = C / C.std(0); M = inblock(M); return M - C @ np.linalg.lstsq(C, M, rcond=None)[0]


names = lambda a: " ".join("%d: %.3f" % (q, x) for q, x in zip(np.unique(who), a))
X = white(F); P = engine(X)
print("\nMAIN COMPARISON"); o, nul = test("strict test, dealt again in the block", P)
print("   by caller", names(o)); h = 2.306 * o.std(ddof=1) / 3; print("   interval over the nine callers (t, 95%%): %.3f to %.3f" % (o.mean() - h, o.mean() + h))
for s in (101, 102, 103): test("other draw of night groups, %d" % s, engine(X, s), B=199)
test("no floor in the scaling (the floor of 5% is not in the plan)", engine(white(F, 0)), B=199)

print("\nORDER: runs next to each other always have different partners in the real table, not in the deals")
test("dealt again, neighbours kept different", P, deal_apart)
print("   blocks whose order can still change:", sum(ways(tuple(map(int, np.unique(rpart[start[k]:start[k + 1]], return_counts=True)[1])), -1) > 1 for k in range(len(bl))), "of", len(bl))

print("\nDISTANCE AND DIRECTION TO THE MICROPHONE: loudness was left out of the test, never tested")
L = white(loud); test("loudness alone (mean, peak, spread of coefficient 0)", engine(L))
test("sound with loudness taken out", engine(white(rest(F, np.c_[loud, loud[:, :2] ** 2]))))
nv = np.log(z["nv"][[where[i] for i in fid]])[:, None]
rk = np.c_[run, run == 0, np.log1p(secs - np.array([secs[block == b].min() for b in block]))].astype(float)
test("sound with loudness, order, time and length taken out", engine(white(rest(F, np.c_[loud, nv, rk]))))

print("\nHOW FAR APART ARE THE TWO CALLS OF A PAIR?")
real = partner[I] != partner[J]; g = np.abs(secs[I] - secs[J])[real] / 60; print("   minutes, quartiles", np.percentile(g, [25, 50, 75]).round(1)); allg = np.abs(secs[I] - secs[J])
for a, b in ((0, 120), (120, 600), (600, 3601)): 
    pk = (allg >= a) & (allg < b); print("   blocks", len(np.unique(block[I[pk & real]])), "pairs", (pk & real).sum()); test("pairs %d to %d s apart" % (a, b), P, pick=pk)
print("   other cuts:")
for c in (60, 180, 300): test("   less than %d s" % c, P, B=199, pick=allg < c); test("   %d s or more" % c, P, B=199, pick=allg >= c)
nxt = np.abs(run[I] - run[J]) == 1; test("pairs from neighbouring runs", P, pick=nxt); test("   the same, neighbours kept different in the deals", P, deal_apart, pick=nxt); test("pairs from runs further apart", P, pick=~nxt)
CT = np.c_[loud, nv, rk]; Pc = engine(white(rest(F, CT))); test("under 120 s, loudness, order, time and length taken out", Pc, pick=allg < 120); test("120 s or more, the same taken out", Pc, pick=allg >= 120)
rng = np.random.default_rng(77); sd = inblock(F).std(0); near, far = allg < 120, allg >= 120; r0, r1 = np.nanmean(shares(P, partner, pick=near)), np.nanmean(shares(P, partner, pick=far))
print("   real: near %.3f, far %.3f, far minus near %.3f. A planted sign that is always there, 100 tries each:" % (r0, r1, r1 - r0))
for sz in (.045, .055):
    dif = []
    for _ in range(100):
        l = deal(rng); u, k = np.unique(caller * 1000 + l, return_inverse=True); Q = engine(white(F / sd + rng.standard_normal((len(u), 80))[k] * sz)); dif.append([np.nanmean(shares(Q, l, pick=x)) for x in (near, far)] + [np.nanmean(shares(Q, l))])
    dif = np.array(dif); e = dif[:, 1] - dif[:, 0]; print("   size %.3f: all %.3f, near %.3f, far %.3f, far minus near %.3f (sd %.3f), as large as the real one in %d; near as low as the real one in %d" % (sz, dif[:, 2].mean(), dif[:, 0].mean(), dif[:, 1].mean(), e.mean(), e.std(), (e >= r1 - r0).sum(), (dif[:, 0] <= r0).sum()))

print("\nTHE LISTENER'S OWN VOICE (own version: class means of other callers' calls, night left out, plain scaling)")
G = (F - F.mean(0)) / F.std(0); own = np.unique(caller); known = np.isin(cls, own); fold = dict(zip(un, np.random.default_rng(1).permutation(len(un)) % 10)); fold = np.array([fold[x] for x in night]); S = np.zeros((N, len(cls)))
for q in own:
    for k in range(10):
        te, tr = (caller == q) & (fold == k), (caller != q) & (fold != k); y = np.array([caller[tr] == c for c in own if c != q]).T.astype(float); w = 1 / np.sqrt(y.sum(0))[y.argmax(1)]; A = np.c_[G[tr], np.ones(tr.sum())] * w[:, None]
        S[np.ix_(te, np.isin(cls, own[own != q]))] = np.c_[G[te], np.ones(te.sum())] @ np.linalg.solve(A.T @ A + .05 * np.eye(81), A.T @ (y * w[:, None]))
v, vn = test("nearer to the listener's voice", P, S=S, known=known)
print("   by caller", names(v)); print("   correlation over callers of strict test and voice test %.2f" % np.corrcoef(o, v)[0, 1])
big = np.isin(np.unique(who), [207, 208, 210]); B = len(nul)
for name, m in (("207, 208, 210", big), ("the other six", ~big)):
    for t, a, b in (("voice", v, vn), ("strict", o, nul)): x, y = np.nanmean(a[m]), np.nanmean(b[:, m], 1); print("   %-14s %-7s %.3f against %.3f, p %.3f" % (name, t, x, y.mean(), (1 + (y >= x).sum()) / (B + 1)))

print("\nWHO CARRIES IT")
iso = np.isin(np.unique(who), [207, 210, 215, 220, 230])
for name, m in (("five bats kept apart from the colony as pups (treatments 11-15)", iso), ("four bats raised in the colony", ~iso)): x, y = o[m].mean(), nul[:, m].mean(1); print("   %-64s %.3f against %.3f, p %.3f" % (name, x, y.mean(), (1 + (y >= x).sum()) / (B + 1)))
for name, tt in (("treatments 16 and 17", ("16", "17")), ("treatments 18 to 20", ("18", "19", "20"))): print("   blocks", len(np.unique(block[np.isin(treat, tt)]))); test(name, P, B=199, pick=np.isin(treat[I], tt))
same = Counter(zip(caller, when)); print("   calls that share caller and second with another call read:", sum(c for c in same.values() if c > 1))
