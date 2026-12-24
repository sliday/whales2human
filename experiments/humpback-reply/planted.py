"""What does the test say about planted groups? No real pair is used here.

Each whale keeps its own real call times and level margins, but is put beside a
whale of ANOTHER group (a stranger), at a random time. So nobody answers anybody.
Then one of these is planted:
  answer p     a share p of the starts is moved to 0.5-4 s after the end of a call of the other
  shared s     both call only in common spells of s seconds on average
  one m sd     only one whale calls; the level difference is m + noise of sd dB,
               the louder tag gets the call, below 1 dB nobody does
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calls as C   # noqa: E402
import reply as R   # noqa: E402


def clear(Z):
    return Z[:, 2] >= C.CLEAR


def anyone(Z):
    return np.ones(len(Z), bool)


def order(Z):
    return Z[np.argsort(Z[:, 0], kind="stable")]


def runs(Z):
    e = np.maximum.accumulate(Z[:, 1])
    f = np.r_[True, Z[1:, 0] - e[:-1] >= R.QUIET]
    return np.split(Z, np.where(f)[0][1:])


def shift_run(b, t):
    b = b.copy()
    b[:, :2] += t - b[0, 0]
    return b


def turned(Z, T, rng):
    Z = Z.copy()
    d = Z[:, 1] - Z[:, 0]
    Z[:, 0] = (Z[:, 0] + rng.uniform(0, T)) % T
    Z[:, 1] = Z[:, 0] + d
    return order(Z)


def strangers(P, layout, rng):
    out = []
    for g, name, A, B, T in P:
        if g not in layout:
            continue
        other = [q for q in P if q[0] != g and q[0] in "ABCDE"]
        while True:
            h = other[rng.integers(len(other))]
            Z, TZ = (h[2] if rng.random() < .5 else h[3]), h[4]
            if 0.3 < (len(Z) / TZ) / (len(B) / T) < 3:      # about as talkative as the real partner
                break
        Z = np.vstack([turned(Z, TZ, rng) + np.array([k * TZ, k * TZ, 0.0]) for k in range(int(np.ceil(T / TZ)))])
        Z = Z[Z[:, 0] < T]
        Z[:, 2] = rng.choice(B[:, 2], len(Z))                # margins of the real partner
        out.append((name, A, Z, 0.0, T))
    return out


def answer(Y, X, p, rng):
    if len(X) == 0 or len(Y) == 0:
        return Y
    x = X[clear(X)] if clear(X).any() else X
    out = []
    for b in runs(Y):
        if rng.random() < p:
            near = np.where(abs(x[:, 1] - b[0, 0]) < 300)[0]
            if len(near):
                b = shift_run(b, x[rng.choice(near), 1] + rng.uniform(.5, 4))
        out.append(b)
    return order(np.vstack(out))


def spells(A, B, T, s, rng):
    t, w = 0.0, []
    while t < T:
        a = t + rng.exponential(3 * s)
        t = a + rng.exponential(s)
        w.append((a, t))
    w = np.array(w)
    res = []
    for Z in (A, B):
        out = [Z[:0]]
        for b in runs(Z) if len(Z) else []:
            i = np.argmin(abs(w.mean(1) - b[0, 0]))
            out.append(shift_run(b, rng.uniform(*w[i])))
        res.append(order(np.vstack(out)))
    return res


def one(A, m, sd, rng):
    d = rng.normal(m, sd, len(A))
    Z = np.c_[A[:, :2], abs(d)]
    return Z[d > 1], Z[d < -1]


def world(P, layout, kind, args, rng):
    out = []
    for name, A, B, lo, hi in strangers(P, layout, rng):
        if kind == "answer":
            B2 = answer(B, A, args[0], rng)
            A2 = answer(A, B, args[0], rng)
            A, B = A2, B2
        elif kind == "shared":
            A, B = spells(A, B, hi, args[0], rng)
        elif kind == "one":
            A, B = one(A if len(A) > len(B) else B, *args, rng)
        out.append((name, A, B, lo, hi))
    return out


def load(tables, small):
    P = []
    for g, tags in C.GROUPS.items():
        marks, _ = C.group(tables, tags)
        cs, _ = C.calls(marks, C.load_sound(small, tags))
        for name, A, B, lo, hi in C.pairs(marks, cs):
            z = np.array([lo, lo, 0])
            P.append((g, name, A - z, B - z, hi - lo))
    return P


WORLDS = [("nobody", ()), ("answer", (.1,)), ("answer", (.2,)), ("answer", (.3,)),
          ("shared", (30,)), ("shared", (60,)), ("shared", (120,)),
          ("one", (0, 4)), ("one", (3, 4)), ("one", (6, 4))]

if __name__ == "__main__":
    P = load(*sys.argv[1:3])
    n = int(sys.argv[3])
    for layout, use, what in (("ABCDE", anyone, "all calls, groups A-E"),
                              ("BC", clear, "clear calls, groups B and C")):
        print("\n" + what)
        print("%-14s %8s %16s %7s %7s %6s %8s" % (
            "planted", "ratio", "95% of trials", "p<=.05", "p<=.01", "chance", "changes"))
        for kind, args in WORLDS:
            rng = np.random.default_rng(2381)
            q = [R.score(world(P, layout, kind, args, rng), rng, use, 400) for _ in range(n)]
            r, p = np.array([x["ratio"] for x in q]), np.array([x["p"] for x in q])
            mem = np.array([sum(np.array(R.memory(A, B, rng, draws=20)) for _, A, B, _, _ in
                                world(P, layout, kind, args, rng)) for _ in range(20)])
            print("%-14s %8.2f %7.2f to %5.2f %7.2f %7.2f %6.1f %8.2f" % (
                kind + " " + " ".join(map(str, args)), np.nanmedian(r), *np.nanpercentile(r, [2.5, 97.5]),
                (p <= .05).mean(), (p <= .01).mean(), np.median([x["E"] for x in q]),
                np.median(mem[:, 0] / mem[:, 1])), flush=True)
    print("\nThe published number among strangers, groups A-E, %d trials" % n)
    rng = np.random.default_rng(1)
    q = []
    for _ in range(n):
        s = sum(R.handovers(A, B) for _, A, B, _, _ in strangers(P, "ABCDE", rng))
        q.append((s[1] / s[0], s[3] / s[2]))
    for w, x in zip(("changes of caller within 100 s", "calls with a call of the other within 100 s"), np.array(q).T):
        print("  %-45s %.2f (95%% of trials %.2f to %.2f)" % (w, np.median(x), *np.percentile(x, [2.5, 97.5])))
