"""Chosen after the score. How often do our coda comparisons cry wolf if codas do not matter at all?

false_alarms.py S06 retag.csv
Codas stay where they are. Departures are drawn anew from the whale's own forecast, which knows nothing of codas; a rest then ends at its first drawn departure.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import next_move as m
import whose as w
from posture import richer


def redraw(T, rng, x=1.):
    level = m.shift(np.concatenate([r["base"] for r in T]), np.concatenate([r["y"] for r in T]))
    out = []
    for r in T:
        p = 1 / (1 + np.exp(-(r["base"] + level + np.log(x) * w.within(r["codas"]["any"], r["t"], 60))))
        y = (rng.random(len(p)) < p).astype(float)
        keep = np.concatenate([np.arange(len(k)) <= (np.flatnonzero(k)[0] if k.any() else len(k)) for k in np.split(y, np.flatnonzero(np.diff(r["n"])) + 1)])
        q = {k: r[k][keep] for k in ("base", "off", "t", "n", "up", "begin")} | {"y": y[keep]}
        last = np.r_[np.flatnonzero(np.diff(q["begin"])), len(q["t"]) - 1]
        q["finish"] = np.repeat(q["t"][last], np.diff(np.r_[-1, last]))
        out.append(r | q)
    return out


def world(a):
    what, window, x, seed = a
    rng = np.random.default_rng(seed)
    T = redraw(w.G["T"], rng, x)
    if what in ("slid", "inside the rest"):
        f = w.turned if what == "inside the rest" else w.slid
        real = w.gain(T, [w.within(r["codas"]["any"], r["t"], window) for r in T])[0]
        return (1 + sum(w.gain(T, f(T, "any", window, rng))[0] >= real for _ in range(59))) / 60 <= .05
    seen, null, done = 0, np.zeros(199), set()                         # the recount: last coda before leaving, codas turned round inside the rest
    for r in T:
        for b in np.unique(r["begin"]):
            k = r["begin"] == b
            if (r["pair"][0], b) in done or not r["y"][k].any():
                continue
            done.add((r["pair"][0], b))
            lo, hi = b - 60, r["finish"][k][0] + 10
            c = r["codas"]["any"]
            c = c[(c >= lo) & (c < hi)]
            if len(c) and hi - lo > window + 60:
                seen += (c >= hi - window).any()
                null += (((c[None] - lo + rng.random(199)[:, None] * (hi - lo)) % (hi - lo)) >= hi - lo - window).any(1)
    return (1 + (null <= seen).sum()) / 200 <= .05


def main():
    J = [(k, n, x) for k, ns in (("slid", (60, 120)), ("inside the rest", (60, 120, 300)), ("recount", (60, 120, 300))) for n in ns for x in (1, .16)]
    N = 100
    with ProcessPoolExecutor(6, initializer=w.start, initargs=(sys.argv[1], sys.argv[2])) as ex:
        hit = list(ex.map(world, [(*j, s) for j in J for s in range(N)], chunksize=5))
    for i, (k, n, x) in enumerate(J):
        print(f"  {k:16s} {n:3d} s, {'codas do not matter' if x == 1 else 'codas matter, x0.16'}: p <= .05 in {np.mean(hit[N * i:N * i + N]):.0%} of {N} made-up seas")


if __name__ == "__main__":
    main()
