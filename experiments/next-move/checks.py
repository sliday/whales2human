"""The checks named in plan.md for test 1, then the listener alone (chosen after the score). checks.py S06 retag.csv"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import next_move as m
import whose as w
from hearing import wet
from posture import richer


def cue(z, left):
    old, m.LEFT = m.LEFT, left
    s = z.companion_state()
    m.LEFT = old
    return s


def movement(a):
    name, kw = a
    T, beta, rng = [dict(r) for r in w.G["T"]], 0.49392, np.random.default_rng(4)
    if "left" in kw:
        for r in T:
            r["c"] = m.Shifted(r["c"], 0)
            r["c"].state = cue(next(q["c"] for q in w.G["T"] if q["pair"] == r["pair"]), kw["left"])
    if "drop" in kw:
        T = [r for r in T if r["date"] != kw["drop"]]
    if "late" in kw:
        S = {r["pair"][1]: r["c"] for r in T}
        for r in T:
            k = r["t"] >= max(S[r["pair"][0]].t0, r["c"].t0) + 3 * 3600
            r.update({q: r[q][k] for q in ("off", "y", "t", "n")})
        T = [r for r in T if r["y"].sum()]
    if "posture" in kw:
        S = {r["pair"][1]: r["c"] for r in T}
        Z = richer(T, S, "posture")
        new = []
        for r, z in zip(T, Z):
            o = [i for i, q in enumerate(T) if q["date"] != r["date"]]
            b = m.logistic(np.concatenate([np.c_[Z[i], T[i]["off"]] for i in o]), np.concatenate([T[i]["y"] for i in o]))
            new.append(np.c_[z, r["off"]] @ b)
        for r, f in zip(T, new):
            r["off"] = f
    if "short" in kw:
        old = m.moves

        def near(T, rng):
            while True:
                q = old(T, rng)
                if max(map(abs, q)) <= 1200:
                    return q
        m.moves = near
    r, null, p = m.test(T, beta, rng, 999)
    if "short" in kw:
        m.moves = old
    return f"  movement, {name:44s} {r:+.4f} bits per event, on slid records {null.mean():+.4f}, p {p:.3f}"


def silent(a):
    """moments when the whale itself had made no listed coda for five minutes"""
    window, null = a
    T, rng = [dict(r) for r in w.G["T"]], np.random.default_rng(9)
    S = {r["pair"][1]: r["c"] for r in T}
    Z, H, N = richer(T, S, "posture"), [], []
    for r in T:
        r["quiet"] = w.within(r["codas"]["the whale's own"], r["t"], 300) == 0
    f = w.turned if null == "inside the rest" else w.slid
    H = [w.within(r["codas"]["another whale's"], r["t"], window) for r in T]
    draws = [f(T, "another whale's", window, rng) for _ in range(499)]
    U = [r | {k: r[k][r["quiet"]] for k in ("y", "base", "t", "n")} for r in T]
    z = [q[r["quiet"]] for q, r in zip(Z, T)]
    cut = lambda h: [q[r["quiet"]] for q, r in zip(h, T)]
    real, x, k = w.gain(U, cut(H), z)
    d = np.array([w.gain(U, cut(h), z)[0] for h in draws])
    h = np.concatenate(cut(H))
    y = np.concatenate([u["y"] for u in U])
    return f"  itself silent for 5 min, another whale's coda in the last {window} s, moved: {null:16s} x{x:.2f}, {real:+.3f} bits, by chance {d.mean():+.3f} (to {np.percentile(d, 95):+.3f}), p {(1 + (d >= real).sum()) / 500:.3f}, better on {k} dates; {int((h * y).sum())} of {int(y.sum())} departures in {h.mean():.0%} of rows"


def main():
    w.start(sys.argv[1], sys.argv[2])
    T = w.G["T"]
    J = [("as planned", {})] + [(f"without {d}", {"drop": d}) for d in sorted({r["date"] for r in T})]
    J += [("cue of one minute", {"left": 60}), ("cue of five minutes", {"left": 300}), ("own forecast refitted on Dominica", {"posture": 1}), ("from hour 3 of a pair", {"late": 1}), ("slides of 5 to 20 min", {"short": 1})]
    with ProcessPoolExecutor(6, initializer=w.start, initargs=(sys.argv[1], sys.argv[2])) as ex:
        a, b = ex.map(movement, J), ex.map(silent, [(n, k) for n in (60, 120) for k in ("slid", "inside the rest")])
        print("\n".join(a))
        print("\n".join(b))
    print("In plain words, every 10 s of a rest, does the whale leave within the next two minutes?")
    C = [(r["t"], r["y"], r["n"], (m.states(r["c"], r["t"]) == 1), w.within(r["codas"]["any"], r["t"], 60) == 1) for r in T]
    soon = np.concatenate([[y[(n == q) & (t >= s) & (t < s + 120)].any() for s, q in zip(t, n)] for t, y, n, _, _ in C])
    for k, name in ((3, "the companion went under in the last two minutes"), (4, "a coda in the last minute")):
        g = np.concatenate([c[k] for c in C])
        print(f"  {name}: {soon[g].mean():.0%} of {g.sum()} moments; otherwise {soon[~g].mean():.0%} of {(~g).sum()}")


if __name__ == "__main__":
    main()
