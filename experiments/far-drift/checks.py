"""Attempts to break the score, all chosen after it.  python -I checks.py FOLDER"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import far_drift as fd  # noqa: E402
import goc  # noqa: E402
import shared_layer as sl  # noqa: E402

H, P = goc.whole(sys.argv[1])
rng = np.random.default_rng(sl.SEED)
Z = {t: h[:, 2] for t, h in H.items()}
rows = fd.links(H, P)
march = lambda a, b: a in goc.MARCH and b in goc.MARCH
april = lambda a, b: a in goc.APRIL and b in goc.APRIL
mixed = lambda a, b: not march(a, b) and not april(a, b)

print("1. IS IT THE DISTANCE OR THE GROUP?")
for g, keep in (("March group", march), ("April group", april), ("one of each", mixed)):
    for k, (lo, hi) in {"under 1 km": (0, 1), "1 to 3 km": (1, 3), **fd.ARMS}.items():
        fd.line("%s, %s" % (g, k), fd.arm(H, rows, lo, hi, keep), Z, rng)
print("March group, one by one, 3 to 20 km:")
one = {t: z[None] for t, z in Z.items()}
L = fd.arm(H, rows, 3, 20, march)
for q, w in L.items():
    n, d = sl.parts({q: w}, one)
    print("  %s %s-%s %+.2f on %d matches" % (np.datetime64(q[0], "D"), q[1][0], q[2][0], n[0, 0] / d[0, 0], w.sum()))
near, apart = (fd.arm(H, rows, *fd.ARMS[k]) for k in (fd.NEAR, fd.APART))
print("near minus apart, 95% by date")
for name, f in (("as planned", lambda k: True), ("without 29 March", lambda k: k[0] != 13601), ("March group only", lambda k: march(k[1][0], k[2][0])),
                ("April group only", lambda k: april(k[1][0], k[2][0]))):
    N, A = ({k: w for k, w in L.items() if f(k)} for L in (near, apart))
    print("  %-18s near %+.2f, apart %+.2f, difference %+.2f (%+.2f to %+.2f), dates near %d, apart %d" % (
        name, sl.agree(N, one)[0], sl.agree(A, one)[0], sl.agree(N, one)[0] - sl.agree(A, one)[0], *fd.gap(N, A, Z, rng), len({k[0] for k in N}), len({k[0] for k in A})))

print("\n2. ONE DIVE OR HOURS? The partner's hunts moved by whole places, near pairs. 0 is the score")
for lag in range(-5, 6):
    out = {}
    for (d, a, b), w in near.items():
        v = np.zeros_like(w)
        for i, j in zip(*np.nonzero(w)):
            if 0 <= j + lag < w.shape[1]:
                v[i, j + lag] = 1
        # both ways, because no whale of a pair comes first
        u = np.zeros_like(w)
        for i, j in zip(*np.nonzero(w)):
            if 0 <= i + lag < w.shape[0]:
                u[i + lag, j] = 1
        out[d, a, b], out[d, b, a] = v, u.T
    got, null, p = sl.test(out, Z, rng, 1999)
    print("  %+d hunts: %+.2f  p %.4f" % (lag, got, p))

print("\n3. EACH WHALE OF THE MARCH GROUP LEFT OUT, under 3 km")
for w in goc.MARCH:
    fd.line("without " + w, fd.arm(H, rows, 0, 3, lambda a, b: march(a, b) and w not in (a, b)), Z, rng, 4999)

print("\n4. OTHER WAYS TO TAKE THE HUNTING DEPTH, planned arms")
D = goc.depths(Path(sys.argv[1]))
for name, args in (("greatest depth", dict(bottom=.999)), ("dives from 300 m", dict(deep=300.)), ("median below 60%", dict(bottom=.6)), ("no shortest hunt", dict(least=0.))):
    G = {}
    for w in goc.WHALES:
        h = goc.hunts(*D[w], **args)
        h = h[h[:, 0] >= goc.FROM[w]]
        day = ((h[:, :2].mean(1) + goc.LOCAL) // 86400).astype(int)
        G.update({(w, int(d)): h[day == d] for d in np.unique(day)})
    r, z = fd.links(G, P), {t: h[:, 2] for t, h in G.items()}
    for k, v in fd.ARMS.items():
        fd.line("%s, %s" % (name, k), fd.arm(G, r, *v), z, rng, 1999)

print("\n5. COULD APRIL ALONE HAVE SHOWN IT? 300 made-up seas each, share of p at most .05")
sets = {"April, near": fd.arm(H, rows, 0, 3, april), "April, apart": fd.arm(H, rows, 3, 20, april), "March, near": fd.arm(H, rows, 0, 3, march), "March, apart": L}
for tau in (3600, 10800):
    for share in (0, .3, .5, .7):
        hit = np.zeros(len(sets))
        for _ in range(300):
            M = fd.made_up(H, share, tau, rng)
            hit += [sl.test(v, M, rng, 199)[2] <= .05 for v in sets.values()]
        print("  memory %d h, share %.1f: %s" % (tau // 3600, share, ", ".join("%s %.0f%%" % (k, h / 3) for k, h in zip(sets, hit))))
km = {k: np.array([r[5] for r in rows if (r[0], r[1], r[2]) in v and lo <= r[5] < hi]) for k, v, lo, hi in (("March, near", near, 0, 3), ("March, apart", L, 3, 20), ("April, near", near, 0, 3), ("April, apart", apart, 3, 20))
      for v in [{q for q in v if (march if k[0] == "M" else april)(q[1][0], q[2][0])}]}
print("distance of the matches, median and range: " + "; ".join("%s %.1f km (%.1f to %.1f)" % (k, np.median(v), v.min(), v.max()) for k, v in km.items()))
