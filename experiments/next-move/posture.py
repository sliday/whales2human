"""Chosen after the score. Does a coda still help once the whale's own last minutes near the surface are known?

posture.py S06 retag.csv     own forecast enriched with how long the whale's own tag was below 2 m and 5 m in the last 1 and 5 minutes
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import next_move as m
import whose as w
from hearing import wet


def richer(T, S, how):
    out = []
    for r in T:
        z, t = S[r["pair"][0]], r["t"]
        X = [np.ones(len(t))]
        if how in ("posture", "posture and earlier coda"):
            X += [wet(z, t) / 60, wet(z, t, 300) / 300, wet(z, t, 60, 5.) / 60]
        if how == "last minute only":
            X += [wet(z, t) / 60]
        if how == "posture and earlier coda":
            c = r["codas"]["any"]
            X += [[float(np.any((c >= b - 60) & (c <= q - 60))) for b, q in zip(r["begin"], t)]]
        out.append(np.stack(X, 1).astype(float))
    return out


def job(a):
    who, window, how, null = a
    T, rng = w.G["T"], np.random.default_rng(11)
    S = {r["pair"][1]: r["c"] for r in T}
    Z = richer(T, S, how)
    H = [w.within(r["codas"][who], r["t"], window) for r in T]
    real, x, k = w.gain(T, H, Z)
    f = w.turned if null == "inside the rest" else w.slid
    d = np.array([w.gain(T, f(T, who, window, rng), Z)[0] for _ in range(499)])
    # departures expected right after a coda, by the enriched forecast without codas, learned on the other dates
    want = 0
    for day in {r["date"] for r in T}:
        o = [i for i, r in enumerate(T) if r["date"] != day]
        b = m.logistic(np.concatenate([Z[i] for i in o]), np.concatenate([T[i]["y"] for i in o]), np.concatenate([T[i]["base"] for i in o]))
        want += sum((H[i] / (1 + np.exp(-(r["base"] + Z[i] @ b)))).sum() for i, r in enumerate(T) if r["date"] == day)
    return f"  {who + ', ' + str(window) + ' s; known: ' + how + '; moved: ' + null:92s} x{x:.2f}, {real:+.3f} bits, by chance {d.mean():+.3f} (to {np.percentile(d, 95):+.3f}), p {(1 + (d >= real).sum()) / 500:.3f}, better on {k} dates; {want:.1f} departures expected after a coda, 0 to 2 seen"


def main():
    w.start(sys.argv[1], sys.argv[2])
    T = w.G["T"]
    S = {r["pair"][1]: r["c"] for r in T}
    print("what the whale's own posture adds to its own forecast, bits per event:")
    for how in ("last minute only", "posture"):
        Z = richer(T, S, how)
        n = b0 = 0
        for day in sorted({r["date"] for r in T}):
            o, i = [k for k, r in enumerate(T) if r["date"] != day], [k for k, r in enumerate(T) if r["date"] == day]
            y, f = np.concatenate([T[k]["y"] for k in o]), np.concatenate([T[k]["base"] for k in o])
            b, a = m.logistic(np.concatenate([Z[k] for k in o]), y, f), m.shift(f, y)
            b0 += sum((m.bits(T[k]["base"] + Z[k] @ b, T[k]["y"]) - m.bits(T[k]["base"] + a, T[k]["y"])).sum() for k in i)
            n += sum(T[k]["y"].sum() for k in i)
        print(f"  {how}: {b0 / n:+.3f}")
    J = [(who, win, how, null) for who in ("any", "another whale's", "the whale's own") for win in (60, 120) for how in ("posture",) for null in ("slid", "inside the rest")]
    J += [("any", 60, "last minute only", "inside the rest"), ("any", 60, "posture and earlier coda", "slid"), ("any", 120, "posture and earlier coda", "slid"), ("any", 300, "posture", "inside the rest"), ("another whale's", 300, "posture", "inside the rest"), ("the tagged companion's own", 120, "posture", "inside the rest")]
    with ProcessPoolExecutor(6, initializer=w.start, initargs=(sys.argv[1], sys.argv[2])) as ex:
        print("\n".join(ex.map(job, J)))


if __name__ == "__main__":
    main()
