"""Do companions off Dominica change course together, and how fast? heading_turn.py S06 [--plan|--extra]

S06 holds the prh files. The course of a whale over some minutes is the mean of its horizontal body direction, once a second."""
import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ADD = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84,
       "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}
SKIP, END = {"sw15_091a": (6432, 11.23)}, {"sw15_078c": 16346}
STEP, MAIN, SCALES = 300, 600, (60, 120, 300, 600, 1200, 1800, 3600)


def load(folder):
    """tag -> (first second on the clock of the date, running sum of the horizontal direction, depth)"""
    from scipy.io import loadmat
    out = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        h, name = line.split()
        if not name.startswith("S06/"):
            continue
        path, tag = os.path.join(folder, name[4:]), name[4:13]
        with open(path, "rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == h, path
        m = loadmat(path, variable_names=["p", "fs", "pitch", "head"])
        fs = float(m["fs"].ravel()[0])
        c, a, p = (m[k].ravel().astype(float) for k in ("pitch", "head", "p"))
        n = int((min(END.get(tag, np.inf) * fs, len(p)) - 1) / fs)
        i = np.round(np.arange(n) * fs).astype(int)
        at, gap = SKIP.get(tag, (np.inf, 0))
        t = np.round(np.arange(n) + np.where(np.arange(n) > at, gap, 0) + ADD[tag]).astype(int)
        full = np.arange(t[0], t[-1] + 1)
        j = i[np.clip(np.searchsorted(t, full, "right") - 1, 0, n - 1)]          # a skipped second keeps the last value
        v = np.cos(c[j])[:, None] * np.c_[np.cos(a[j]), np.sin(a[j])]
        bad = ~np.isfinite(v).all(1)
        if bad.any():                                                            # a missing reading keeps the last one too
            print(f"{tag}: {bad.sum()} of {len(v)} seconds without direction", file=sys.stderr)
            k = np.maximum.accumulate(np.where(bad, 0, np.arange(len(v))))
            v = np.where(np.isfinite(v[k]), v[k], 0)
        out[tag] = (t[0], np.r_[[[0, 0]], np.cumsum(v, 0)], p[j])
    return out


def unit(v):
    return v / max(np.hypot(*v), 1e-9)


def news(R, w):
    """tag -> {time: what the courses of the last w and 3w seconds do not foretell about the course of the next w}, every STEP seconds.
    A course is a direction of length one, so that a common dive, which stops the way forward of both, is no common change."""
    rows = []
    for k, (t0, C, _) in R.items():
        for t in range(int(np.ceil((t0 + 3 * w) / STEP)) * STEP, t0 + len(C) - 1 - w, STEP):
            i = t - t0
            rows.append((k, t, unit(C[i + w] - C[i]), unit(C[i] - C[i - w]), unit(C[i] - C[i - 3 * w])))
    Y, A, B = (np.array([r[c] for r in rows]) for c in (2, 3, 4))
    b = np.linalg.lstsq(np.c_[A.ravel(), B.ravel()], Y.ravel(), rcond=None)[0]
    N = {k: {} for k in R}
    for (k, t, *_), y in zip(rows, Y - b[0] * A - b[1] * B):
        N[k][t] = y
    return N, b


def mates(R):
    names = sorted(R)
    return [(a, b, 0) for i, a in enumerate(names) for b in names[i + 1:] if a[:8] == b[:8]]


def tables(N, todo, w):
    """for every pair: agreement and size of the news at the true time, and with the second whale moved round its own record"""
    out = []
    for a, b, shift in todo:
        t = [x for x in sorted(N[a]) if x + shift in N[b]]
        if len(t) < 6:
            continue
        times = sorted(N[b])
        A, whole = np.array([N[a][x] for x in t]), np.array([N[b][x] for x in times])
        at = np.searchsorted(times, np.array(t) + shift)
        far = int(np.ceil(max(1800, 2 * w) / STEP))
        k = np.r_[0, np.arange(far, len(whole) - far + 1)]
        if len(k) < 6:                                                           # too short a record to move it round
            continue
        B = whole[(at[None] + k[:, None]) % len(whole)]
        out.append((a + "-" + b[-1] if a[:8] == b[:8] else a + "-" + b, (A[None] * B).sum((1, 2)), (A * A).sum(), (B * B).sum((1, 2)), len(t)))
    return out


def test(T, rng, n=1999):
    """agreement of the news, -1 to 1; chance: every second whale moved by its own random time, half an hour or more"""
    def r(j):
        d = sum(x[1][i] for x, i in zip(T, j))
        return d / np.sqrt(sum(x[2] for x in T) * sum(x[3][i] for x, i in zip(T, j)))
    real = float(r([0] * len(T)))
    null = r([rng.integers(1, len(x[1]), n) for x in T])
    return real, (1 + (null >= real).sum()) / (n + 1), null.mean(), np.percentile(null, 95)


def strangers(N, rng):
    """as many pairs as the real ones, each whale beside one of another date, at a random shift"""
    names, out = sorted(N), []
    for a, b, _ in mates(N):
        x = [c for c in names if c[:8] != a[:8]]
        c = x[rng.integers(len(x))]
        out.append((a, c, int((min(N[c]) - min(N[a])) // STEP * STEP + rng.integers(-6, 7) * STEP)))
    return out


def trial(a):
    """share of made-up seas in which the test says yes; `share` of the news of both whales is one common part"""
    N, w, share, seed = a
    rng, hit = np.random.default_rng(seed), []
    size = np.sqrt(np.mean([v ** 2 for x in N.values() for v in x.values()]))
    for _ in range(40):
        M, todo = {k: dict(v) for k, v in N.items()}, strangers(N, rng)
        if share:
            M2, todo2 = {}, []
            for i, (x, c, shift) in enumerate(todo):
                k = max(1, w // STEP)
                e = np.cumsum(np.r_[[[0, 0]], rng.normal(0, 1, (400 + k, 2))], 0)
                z = (e[k:] - e[:-k]) / np.sqrt(k) * size
                t0 = min(N[x])
                M2[f"{i}a"] = {t: np.sqrt(1 - share) * v + np.sqrt(share) * z[(t - t0) // STEP % 400] for t, v in N[x].items()}
                M2[f"{i}b"] = {t: np.sqrt(1 - share) * v + np.sqrt(share) * z[(t - shift - t0) // STEP % 400] for t, v in N[c].items()}
                todo2.append((f"{i}a", f"{i}b", shift))
            M, todo = M2, todo2
        hit.append(test(tables(M, todo, w), rng, 399)[1] <= .05)
    return w, share, np.mean(hit)


def main():
    R = load(sys.argv[1])
    todo = mates(R)
    N, b = news(R, MAIN)
    T = tables(N, todo, MAIN)
    print(f"{MAIN // 60} min: {sum(x[4] for x in T)} moments every {STEP} s", {x[0]: x[4] for x in T}, "own weights", b.round(2))
    if "--plan" in sys.argv:
        shares = (0, .05, .1, .2)
        with ProcessPoolExecutor(6) as ex:
            r = list(ex.map(trial, [(news(R, w)[0], w, s, 100 * i + j) for w in SCALES[2:] for i, s in enumerate(shares) for j in range(5)]))
        for w in SCALES[2:]:
            print(f"  {w // 60} min, whales of different dates: " + ", ".join(f"shared {s:.0%} found in {np.mean([h for x, y, h in r if (x, y) == (w, s)]):.0%}" for s in shares))
        return
    rng = np.random.default_rng(20261228)
    r, p, mean, hi = test(T, rng, 9999)
    print(f"  agreement {r:+.3f}, by chance {mean:+.3f} (to {hi:+.3f}), p {p:.4f} -> {'they change together' if p <= .05 else 'not shown'}")
    if "--extra" not in sys.argv:
        return
    print("by the length of the window")
    for w in SCALES:
        X = tables(news(R, w)[0], todo, w)
        r, p, mean, hi = test(X, rng)
        print(f"  {w // 60:3d} min: {r:+.3f}, by chance {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {sum(x[4] for x in X)} moments")
    for w in (MAIN, 1800):
        X = tables(news(R, w)[0], todo, w)
        print(f"by pair, {w // 60} min")
        for x in X:
            r, p, mean, hi = test([x], rng)
            print(f"  {x[0]}: {r:+.2f}, by chance {mean:+.2f} (to {hi:+.2f}), p {p:.3f}, {x[4]} moments")
        for d in sorted({x[0][:8] for x in X}):
            r, p, *_ = test([x for x in X if not x[0].startswith(d)], rng)
            print(f"  without {d}: {r:+.3f}, p {p:.4f}")


if __name__ == "__main__":
    main()
