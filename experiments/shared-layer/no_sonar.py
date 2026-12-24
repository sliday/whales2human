"""T-1401 without the whales that were exposed to sonar.  python -I no_sonar.py clall.txt
Definitions are in sonar-plan.md. The score is that of shared_layer.py, unchanged.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_layer as sl  # noqa: E402

EXPOSED = {"sw19_241a", "sw19_241b", "sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b", "sw19_254a", "sw19_255b", "sw19_255c"}  # list of #1953
FIRST_RUN = 29414  # 16:43 UTC on 29 August 2019, on the clock of 241a
NORTH = "sw17", "sw19"

H = sl.load(sys.argv[1])
rng = np.random.default_rng(sl.SEED)
Z = {t: h[:, 2] for t, h in H.items()}


def one(D):
    return {t: z[None] for t, z in D.items()}


def even(L, D):
    n, d = sl.parts(L, D)
    return (n / d).mean(0)


def other(L, D):
    """The score with the divisor that the plan names: the sum of the sizes of the products."""
    n, s = 0, 0
    for (_, a, b), w in L.items():
        x, y = (D[t] - D[t].mean(1, keepdims=True) for t in (a, b))
        n, s = n + ((x @ w) * y).sum(1), s + ((np.abs(x) @ w) * np.abs(y)).sum(1)
    return n / s


def show(name, L, D=Z):
    if not L:
        return print("%-46s no pair has three matched hunts" % name)
    out = []
    for f in (sl.agree, even):
        got, null = f(L, one(D))[0], f(L, sl.turned(D, rng, sl.DRAWS))
        out += [got, (1 + (null >= got - 1e-12).sum()) / (sl.DRAWS + 1)]
    print("%-46s %2d pairs %2d dates %3d links  %+.2f  p %.4f   each pair the same %+.2f  p %.4f" % (
        name, len(L), len({k[0] for k in L}), sum(w.sum() for w in L.values()), *out))
    return out[1]


T, A = sl.links(H, sl.TOGETHER), sl.links(H, sl.APART)
clean = [{k: w for k, w in L.items() if not EXPOSED & set(k[1:])} for L in (T, A)]
print("1. WITHOUT THE NINE EXPOSED TAGS")
show("Together, all", T), show("Apart, all", A)
pt, pa = show("Together, no exposed tag", clean[0]), show("Apart, no exposed tag", clean[1])
bt, ba = (sl.interval(L, Z, rng) for L in clean)
lo, hi = np.quantile(bt - ba, [.025, .975])
print("difference %+.2f, 95%% by date %+.2f to %+.2f" % (sl.agree(clean[0], one(Z))[0] - sl.agree(clean[1], one(Z))[0], lo, hi))
print("By the letter of the first rule:", "A WIDE LAYER" if pa <= .05 else "BEING TOGETHER" if pt <= .05 and lo > 0 else "UNDECIDED")
show("Together, exposed", {k: w for k, w in T.items() if k not in clean[0]})
show("Apart, exposed", {k: w for k, w in A.items() if k not in clean[1]})

print("\n2. 241a/b BEFORE AND AFTER THE FIRST SONAR RUN")
key = next(k for k in T if k[1] == "sw19_241a")
a, b, w = H[key[1]], H[key[2]], T[key]
early = (a[:, None, 1] <= FIRST_RUN) & (b[None, :, 1] <= FIRST_RUN)
late = (a[:, None, 0] > FIRST_RUN) & (b[None, :, 0] > FIRST_RUN)
print("hunts that ended before it: %d of %d for 241a, %d of %d for 241b" % ((a[:, 1] <= FIRST_RUN).sum(), len(a), (b[:, 1] <= FIRST_RUN).sum(), len(b)))
for name, m in (("before", early), ("after", late)):
    v = w * m
    print("matches %s: %d of %d, on %d hunts of 241a and %d of 241b" % (name, v.sum(), w.sum(), v.any(1).sum(), v.any(0).sum()))
    if min(v.any(0).sum(), v.any(1).sum()) >= 3:
        show("241a/b, %s" % name, {key: v})

print("\n3. THE PAIRS APART THAT ARE LEFT")
own = {t: h[:, :2].mean(1) / 3600 - sl.CLOCK[t] / 3600 for t, h in H.items() if not t.startswith(NORTH) and len(h) >= 3}
dev = {t: Z[t] - Z[t].mean() for t in own}


def course(t):
    x, y = (np.concatenate([v[u] for u in own if u[:8] != t[:8]]) for v in (own, dev))
    near = np.abs(x[None] - own[t][:, None]) <= 1.5
    return np.array([y[m].mean() if m.sum() >= 8 else 0 for m in near])


left = {t: Z[t] - course(t) if t in own else Z[t] for t in Z}
for k in clean[1]:
    n, d = sl.parts({k: clean[1][k]}, one(Z))
    print("%s %s/%s  agreement %+.2f, links %d" % (*k[:2], k[2][-1], n[0, 0] / d[0, 0], clean[1][k].sum()))
for k in clean[1]:
    show("without %s/%s" % (k[1], k[2][-1]), {q: v for q, v in clean[1].items() if q != k})
show("without the course of the day", clean[1], left)
for k in clean[1]:
    show("without the course and %s/%s" % (k[1], k[2][-1]), {q: v for q, v in clean[1].items() if q != k}, left)
show("Together without the course", clean[0], left)

print("\n4. THE DIVISOR THAT THE PLAN NAMES")
for name, L in (("Together", T), ("Apart", A), ("Together, no exposed tag", clean[0]), ("Apart, no exposed tag", clean[1])):
    got, null = other(L, one(Z))[0], other(L, sl.turned(Z, rng, sl.DRAWS))
    print("%-28s %+.2f  p %.4f" % (name, got, (1 + (null >= got - 1e-12).sum()) / (sl.DRAWS + 1)))
