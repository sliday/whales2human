"""Checks chosen AFTER the score. python3 -I after.py TABLES SMALL"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calls as C     # noqa: E402
import planted as L   # noqa: E402
import reply as R     # noqa: E402

anyone, clear = L.anyone, L.clear


def short(s):
    return "%4d heard of %4d, chance %6.1f, ratio %.2f, p %.3f" % (s["O"], s["n"], s["E"], s["ratio"], s["p"])


def near_replies(ps, gap=5.0):
    """Fast starts, split by whether X calls again within `gap` s after Y's start."""
    o, e = np.zeros(2), np.zeros(2)
    for _, A, B, lo, hi in ps:
        for X, Y in ((A, B), (B, A)):
            s = R.starts(Y, lo, hi)

            def both(k):
                h = R.heard(s - k, X)
                i = np.searchsorted(X[:, 0], s - k, side="right")
                nxt = np.r_[X[:, 0], np.inf][i] - (s - k) <= gap
                return np.array([(h & ~nxt).sum(), (h & nxt).sum()])
            o += both(0)
            e += np.mean([both(k) for k in R.shifts()], axis=0)
    return o, e


def main(tables, small):
    P, M = {}, {}
    for g, tags in C.GROUPS.items():
        marks, _ = C.group(tables, tags)
        cs, _ = C.calls(marks, C.load_sound(small, tags))
        P[g], M[g] = C.pairs(marks, cs), cs
    every, bc = [q for g in P for q in P[g]], P["B"] + P["C"]
    rng = np.random.default_rng(3)

    print("1. Leave one group out, all calls")
    for g in P:
        print("  without", g, short(R.score([q for h in P if h != g for q in P[h]], rng)))

    print("\n2. Is it only that fewer calls are left? B and C, as many calls kept at random as are clear, 200 draws")
    print("  all calls    ", short(R.score(bc, rng)))
    print("  clear calls  ", short(R.score(bc, rng, clear)))
    r = []
    for _ in range(200):
        use = lambda Z: rng.random(len(Z)) < clear(Z).mean()    # noqa: E731
        o = e = 0
        for _, A, B, lo, hi in bc:
            ua, ub = use(A), use(B)
            for X, Y, ux, uy in ((A, B, ua, ub), (B, A, ub, ua)):
                s = R.starts(Y, lo, hi, uy)
                o += R.heard(s, X[ux]).sum()
                e += np.mean([R.heard(s - k, X[ux]).sum() for k in R.shifts()])
        r.append(o / e)
    print("  random calls  ratio %.2f (95%% of draws %.2f to %.2f), at or below the clear one: %.3f" % (
        np.median(r), *np.percentile(r, [2.5, 97.5]),
        np.mean(np.array(r) <= R.score(bc, rng, clear)["ratio"])))
    # 0.000 = none of 200

    print("\n3. Other settings: all calls A-E | clear calls B and C")
    for name, kw in (("reply within 3 s", dict(reply=3.)), ("reply within 10 s, moved 13-26 s", dict(reply=10., near=(13., 26.))),
                     ("reply within 20 s, moved 25-45 s", dict(reply=20., near=(25., 45.))),
                     ("moved 6-12 s", dict(near=(6., 12.))), ("moved 15-45 s", dict(near=(15., 45.)))):
        a, b = R.score(every, rng, **kw), R.score(bc, rng, clear, **kw)
        print("  %-34s ratio %.2f p %.3f | %3d to %5.1f ratio %.2f p %.3f" % (name, a["ratio"], a["p"], b["O"], b["E"], b["ratio"], b["p"]))
    for q in (5., 20.):
        R.QUIET = q
        a, b = R.score(every, rng), R.score(bc, rng, clear)
        print("  %-34s ratio %.2f p %.3f | %3d to %5.1f ratio %.2f p %.3f" % ("quiet for %d s before" % q, a["ratio"], a["p"], b["O"], b["E"], b["ratio"], b["p"]))
    R.QUIET = 10.
    for db in (3., 10.):
        b = R.score(bc, rng, lambda Z: Z[:, 2] >= db)
        print("  %-34s %14s | %3d to %5.1f ratio %.2f p %.3f" % ("clear = %d dB" % db, "", b["O"], b["E"], b["ratio"], b["p"]))
    b = R.score(every, rng, clear)
    print("  %-34s %14s | %3d to %5.1f ratio %.2f p %.3f" % ("clear calls of all five groups", "", b["O"], b["E"], b["ratio"], b["p"]))
    b = R.score(bc, rng, lambda Z: np.isfinite(Z[:, 2]) & clear(Z))
    print("  %-34s %14s | %3d to %5.1f ratio %.2f p %.3f" % ("clear, heard on both tags", "", b["O"], b["E"], b["ratio"], b["p"]))

    print("\n4. Only one side has to be clear, B and C")
    for name, ux, uy in (("clear start after any call", anyone, clear), ("any start after clear call", clear, anyone),
                         ("start or call before it unclear", None, None)):
        o = e = 0
        for _, A, B, lo, hi in bc:
            for X, Y in ((A, B), (B, A)):
                def cnt(k, fx, fy):
                    return R.heard(R.starts(Y, lo, hi, fy(Y)) - k, X[fx(X)]).sum()
                if ux:
                    o += cnt(0, ux, uy)
                    e += np.mean([cnt(k, ux, uy) for k in R.shifts()])
                else:
                    o += cnt(0, anyone, anyone) - cnt(0, clear, clear)
                    e += np.mean([cnt(k, anyone, anyone) - cnt(k, clear, clear) for k in R.shifts()])
        print("  %-34s %3d to %5.1f ratio %.2f" % (name, o, e, o / e))

    print("\n5. Does X stop when Y starts? Fast starts, all calls A-E")
    o, e = near_replies(every)
    print("  X silent for 5 s after  %3d, chance %5.1f, ratio %.2f\n  X goes on within 5 s    %3d, chance %5.1f, ratio %.2f" % (
        o[0], e[0], o[0] / e[0], o[1], e[1], o[1] / e[1]))

    print("\n6. The published number by group, share of changes of caller within 100 s: real, moved anywhere (p)")
    for g in P:
        for w, use in (("all", anyone), ("clear", clear)):
            ps = [(n, A[use(A)], B[use(B)], lo, hi) for n, A, B, lo, hi in P[g]]
            a = sum(R.handovers(A, B) for _, A, B, _, _ in ps)
            f = np.array([sum(R.handovers(R.around(A, lo, hi, rng), B) for _, A, B, lo, hi in ps) for _ in range(500)])
            for j, k, t in ((1, 0, "changes"), (3, 2, "calls")):
                x, y = a[j] / max(a[k], 1), f[:, j] / np.maximum(f[:, k], 1)
                print("  %s %-6s %-8s %.2f  %.2f (p %.3f)" % (g, w, t, x, y.mean(), (1 + (y >= x).sum()) / 501), end="")
            print()

    print("\n7. ONE whale whose place drifts: level difference = slow part (4 dB, memory tau) + noise (3 dB). 200 trials")
    Q = L.load(tables, small)
    for tau in (10., 30., 60., 120.):
        rat, pp, mem, cl = [], [], [], []
        for _ in range(200):
            ps = []
            for _, name, A, B, T in Q:
                Z = A if len(A) > len(B) else B
                z = np.zeros(len(Z))
                x = rng.normal(0, 4)
                for i in range(len(Z)):
                    if i:
                        k = np.exp(-(Z[i, 0] - Z[i - 1, 0]) / tau)
                        x = x * k + 4 * np.sqrt(max(1 - k * k, 0)) * rng.normal()
                    z[i] = x
                d = z + rng.normal(0, 3, len(Z))
                Y = np.c_[Z[:, :2], abs(d)]
                ps.append((name, Y[d > 1], Y[d < -1], 0., T))
            s = R.score(ps, rng, draws=200)
            rat.append(s["ratio"])
            pp.append(s["p"])
            cl.append(R.score(ps, rng, clear, draws=200)["ratio"])
            m = sum(np.array(R.memory(A, B, rng, draws=5)) for _, A, B, _, _ in ps)
            mem.append(m[0] / m[1])
        print("  tau %3d s: ratio %.2f, p<=.05 in %.2f of trials, changes real/dealt %.2f, clear calls ratio %.2f" % (
            tau, np.median(rat), np.mean(np.array(pp) <= .05), np.median(mem), np.nanmedian(cl)))

    print("\n8. TWO strangers who never answer, with a share of the calls given to the wrong one. 200 trials")
    for err in (0., .02, .05, .1):
        rat, pp, mem = [], [], []
        for _ in range(200):
            ps = []
            for name, A, B, lo, hi in L.strangers(Q, "ABCDE", rng):
                a, b = rng.random(len(A)) < err, rng.random(len(B)) < err
                ps.append((name, L.order(np.vstack([A[~a], B[b]])), L.order(np.vstack([B[~b], A[a]])), lo, hi))
            s = R.score(ps, rng, draws=200)
            m = sum(np.array(R.memory(A, B, rng, draws=5)) for _, A, B, _, _ in ps)
            rat.append(s["ratio"])
            pp.append(s["p"])
            mem.append(m[0] / m[1])
        print("  %3.0f%% wrong: ratio %.2f (95%% of trials %.2f to %.2f), p<=.05 in %.2f, changes real/dealt %.2f" % (
            100 * err, np.median(rat), *np.percentile(rat, [2.5, 97.5]), np.mean(np.array(pp) <= .05), np.median(mem)))

    print("\n9. Without starts that follow a call of unknown caller on the same tag within 10 s")
    for w, gs, use in (("all calls A-E", "ABCDE", anyone), ("clear calls B, C", "BC", clear)):
        o = e = n = 0
        for g in gs:
            marks, _ = C.group(tables, C.GROUPS[g])
            for name, A, B, lo, hi in P[g]:
                a, b = name.split("/")[0], name.split("/")[0][:-1] + name.split("/")[1]
                for X, Y, y in ((A, B, b), (B, A, a)):
                    s = R.starts(Y, lo, hi, use(Y))
                    u = np.array([(r["t"], r["end"]) for r in marks[y] if r["who"] == "unknown"])
                    k = np.array([not ((u[:, 0] < t) & (u[:, 1] > t - 10)).any() for t in s], bool)
                    s = s[k] if len(s) else s
                    n += len(s)
                    o += R.heard(s, X[use(X)]).sum()
                    e += np.mean([R.heard(s - d, X[use(X)]).sum() for d in R.shifts()])
        print("  %-18s starts %4d  heard %3d  chance %5.1f  ratio %.2f" % (w, n, o, e, o / e))


if __name__ == "__main__":
    main(*sys.argv[1:3])
