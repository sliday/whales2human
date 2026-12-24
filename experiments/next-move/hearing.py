"""Chosen after the score. A tag at the surface hears little (T-1487). Is the quiet before leaving only a deaf tag?

hearing.py S06 retag.csv     uses only moments when a tag was under water long enough to list a coda, and only the codas on that tag
"""
import sys

import numpy as np

import next_move as m
import whose as w

WET, NEED = 2.0, 50                                                    # metres; seconds of the last 60


def wet(z, t, window=60, least=WET):
    """seconds of the last `window` that the tag was deeper than `least`"""
    c = np.r_[0, np.cumsum(np.nan_to_num(z.z) >= least)]
    k = np.clip(t - z.t0 + 1, 0, len(z.z))
    return c[k] - c[np.maximum(k - window, 0)]


def test(name, T, H, ok, rng, n=1999):
    """rows with ok only; chance moves the hearing tag's codas and its wet times together inside each rest"""
    y, h = np.concatenate([r["y"][o] for r, o in zip(T, ok)]), np.concatenate([q[o] for q, o in zip(H, ok)])
    e = np.concatenate([r["base"][o] for r, o in zip(T, ok)])
    level = m.shift(e, y) if y.sum() else 0
    p = 1 / (1 + np.exp(-(e + level)))
    want = (p * h).sum()                                               # departures expected right after a coda if codas did not matter
    draw = np.array([(rng.random(int(h.sum())) < p[h == 1]).sum() for _ in range(n)])
    print(f"  {name:66s} {len(y):5d} rows, {int(y.sum()):3d} departures; right after a coda {int(h.sum()):4d} rows, {int((y * h).sum())} departures, {want:.1f} expected, p {(1 + (draw <= (y * h).sum()).sum()) / (n + 1):.3f}")


def main():
    w.start(sys.argv[1], sys.argv[2])
    T, rng = w.G["T"], np.random.default_rng(5)
    S = {r["pair"][1]: r["c"] for r in T}
    L = w.listed(sys.argv[2], S)
    has = {t: len(v) > 0 for t, v in L.items()}
    print("share of the last 60 s that a tag was below 2 m, all moments in a rest against the last moment before leaving")
    own = np.concatenate([wet(S[r["pair"][0]], r["t"]) for r in T if r["pair"][0] in S]) / 60
    y = np.concatenate([r["y"] for r in T if r["pair"][0] in S])
    com = np.concatenate([wet(r["c"], r["t"]) for r in T]) / 60
    yc = np.concatenate([r["y"] for r in T])
    print(f"  the whale's own tag {own.mean():.0%} against {own[y == 1].mean():.0%}; the companion's tag {com.mean():.0%} against {com[yc == 1].mean():.0%}")
    for win in (60, 120):
        need = NEED * win // 60
        ok = [(wet(r["c"], r["t"], win) >= need) & has[r["pair"][1]] for r in T]
        on = {k: [w.within(L[r["pair"][1]][np.isin(L[r["pair"][1]][:, 1], k), 0], r["t"], win) for r in T] for k in ((-1, 0, 1), (1,))}
        test(f"{win} s, companion's tag under water, any coda on it", T, on[(-1, 0, 1)], ok, rng)
        test(f"{win} s, companion's tag under water, the companion's own codas", T, on[(1,)], ok, rng)
        up = [o & (wet(r["c"], r["t"], win, 50.) == 0) for r, o in zip(T, ok)]
        test(f"{win} s, the same, companion shallower than 50 m", T, on[(-1, 0, 1)], up, rng)
        ok = [(wet(S[r["pair"][0]], r["t"], win) >= need) & has[r["pair"][0]] for r in T]
        test(f"{win} s, the whale's own tag below 2 m, any coda on it", T, [w.within(L[r["pair"][0]][:, 0], r["t"], win) for r in T], ok, rng)
        either = [((wet(r["c"], r["t"], win) >= need) & has[r["pair"][1]]) | ((wet(S[r["pair"][0]], r["t"], win) >= need) & has[r["pair"][0]]) for r in T]
        test(f"{win} s, either tag able to hear, any coda", T, [w.within(r["codas"]["any"], r["t"], win) for r in T], either, rng)
        test(f"{win} s, neither able to hear, any coda", T, [w.within(r["codas"]["any"], r["t"], win) for r in T], [~e for e in either], rng)


if __name__ == "__main__":
    main()
