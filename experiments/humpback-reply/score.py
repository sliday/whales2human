"""python3 -I score.py TABLES SMALL   (folders: Zenodo csv tables, output of shrink.py)"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calls as C   # noqa: E402
import reply as R   # noqa: E402


def anyone(Z):
    return np.ones(len(Z), bool)


def clear(Z):
    return Z[:, 2] >= C.CLEAR


def line(name, s):
    print("  %-34s starts %5d  heard %4d  chance %6.1f  ratio %5.2f  p %.4f" % (
        name, s["n"], s["O"], s["E"], s["ratio"], s["p"]))


def main(tables, small):
    P = {}
    print("Calls")
    for g, tags in C.GROUPS.items():
        marks, offs = C.group(tables, tags)
        cs, dbl = C.calls(marks, C.load_sound(small, tags))
        m = np.array([c["margin"] for c in cs])
        f = m[np.isfinite(m)]
        P[g] = C.pairs(marks, cs)
        print("  %s  calls %4d  double %2d  on one tag only %3d  measured %3d  median margin %s  under 0 dB %3d  clear %3d" % (
            g, len(cs), dbl, np.isinf(m).sum(), len(f),
            "%.1f" % np.median(f) if len(f) else "-", (f < 0).sum(), (m >= C.CLEAR).sum()))
    everyone = [q for g in P for q in P[g]]
    bc = P["B"] + P["C"]

    print("\n1. The published number: a change of caller within 100 s")
    for name, ps, use in (("all calls, A-E", everyone, anyone), ("clear calls, B and C", bc, clear)):
        rng = np.random.default_rng(1)
        ps = [(n, A[use(A)], B[use(B)], lo, hi) for n, A, B, lo, hi in ps]
        real = sum(R.handovers(A, B) for _, A, B, _, _ in ps)
        far = np.array([sum(R.handovers(R.around(A, lo, hi, rng), B) for _, A, B, lo, hi in ps) for _ in range(500)])
        k = R.shifts()
        near = np.array([sum(R.handovers(A + [d, d, 0], B) for (_, A, B, _, _), d in
                             zip(ps, rng.choice(k, len(ps)))) for _ in range(500)])
        q = lambda x: (x[..., 1] / x[..., 0], x[..., 3] / x[..., 2])   # noqa: E731
        for j, w in enumerate(("of changes of caller", "of all calls")):
            r, a, b = q(real)[j], q(far)[j], q(near)[j]
            print("  %-22s share %-21s %.3f   moved anywhere %.3f (p %.3f)   moved 8-16 s %.3f (p %.3f)" % (
                name, w, r, a.mean(), (1 + (a >= r).sum()) / 501, b.mean(), (1 + (b >= r).sum()) / 501))
        print("  %-22s changes %d of %d calls" % (name, real[0], real[2]))

    print("\n2. Main test: does a whale start within 5 s of the other's call? Chance: moved 8-16 s")
    rng = np.random.default_rng(2)
    line("all calls, A-E", R.score(everyone, rng, anyone))
    line("CLEAR calls, B and C", R.score(bc, rng, clear))
    print("  by group")
    for g in P:
        line(g + ", all calls", R.score(P[g], rng, anyone))
        if g != "A":
            line(g + ", clear calls", R.score(P[g], rng, clear))
    print("  by pair, clear calls")
    for r in R.score(everyone, rng, clear)["rows"]:
        print("    %-14s %-14s starts %3d  heard %3d  chance %5.1f" % (r[0], r[1], r[3], r[2], r[4].mean()))

    print("\n3. Do the labels hold from call to call? Changes of caller inside 30 s, real and dealt anew")
    for g in P:
        for n, A, B, lo, hi in P[g]:
            for w, use in (("all", anyone), ("clear", clear)):
                a, b = R.memory(A[use(A)], B[use(B)], rng)
                print("  %s %-14s %-6s real %4d  dealt %6.1f  ratio %s" % (g, n, w, a, b, "%.2f" % (a / b) if b >= 5 else "-"))


if __name__ == "__main__":
    main(*sys.argv[1:3])
