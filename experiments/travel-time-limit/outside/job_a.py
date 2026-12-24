"""Section 4: the share of a push that is kept.   python job_a.py DATA OUT.json [--made-up]"""
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from numba import njit

import tracks as T

DELAYS = np.array([0, 0.25, 0.5, 1, 1.5, 2, 3, 4], dtype=float)
MOVES = [m for m in range(-60, 61) if abs(m) >= 12]


@njit(cache=True)
def add(out, ver, n, C, S, yc, ys, za, zb, u):
    """Add one pair-minute. C, S are not yet centred. za, zb: phases at k and k-1 for the other reading."""
    c = C[:n] - np.mean(C[:n])
    s = S[:n] - np.mean(S[:n])
    out[ver, 0, 0] += 1
    out[ver, 0, 1] += n
    out[ver, 0, 2] += (np.sum(c * c) ** 2 + 2 * np.sum(c * s) ** 2 + np.sum(s * s) ** 2) / u ** 4
    for l in range(yc.shape[0]):
        a = b = p = q = 0.0
        a2 = b2 = p2 = q2 = 0.0
        for i in range(n):
            a += c[i] * yc[l, i]
            b += s[i] * yc[l, i]
            p += c[i] * ys[l, i]
            q += s[i] * ys[l, i]
            if za[l, i] and zb[l, i]:
                a2 += c[i] * yc[l, i]
                b2 += s[i] * yc[l, i]
                p2 += c[i] * ys[l, i]
                q2 += s[i] * ys[l, i]
        out[ver, 1, l] += (a * a + b * b + p * p + q * q) / u ** 4
        out[ver, 2, l] += (a2 * a2 + b2 * b2 + p2 * p2 + q2 * q2) / u ** 4


@njit(cache=True)
def one_move(off, first, last, t, x, reg, foff, ft, fx, freg, b0, doff, d, mins, M, L):
    """out[version, 0, :3] = pair-minutes, clicks, sum I/u^4
       out[version, 1, l]  = sum N/u^4, a missing phase makes that one cosine 0
       out[version, 2, l]  = the same, a missing phase makes the whole difference 0"""
    if abs(M) < 12:
        raise ValueError("a move below 2 minutes is not allowed")
    whale, wmin, lo, hi, vv, uu, click, e = mins
    nl = len(L)
    out = np.zeros((3, 3, nl))
    big = len(e) + 1
    C, S, C3, S3 = np.empty(big), np.empty(big), np.empty(big), np.empty(big)
    big = 400
    yc, ys = np.zeros((3, nl, big)), np.zeros((3, nl, big))
    za, zb = np.zeros((3, nl, big), np.bool_), np.zeros((3, nl, big), np.bool_)
    for q in range(len(whale)):
        B = whale[q]
        for A in range(len(off) - 1):
            if not T.hears(first, last, A, B, M):
                continue
            g = T.gap(b0, doff, d, A, B, wmin[q], M)
            if not g >= 0.5 - T.TOL:
                continue
            n = n3 = 0
            for p in range(lo[q], hi[q]):
                k = click[p]
                f = T.usable(t, x, reg, off[A], off[A + 1], t, k, M)
                if np.isnan(f):
                    continue
                C[n], S[n] = math.cos(f), math.sin(f)
                every = True
                for l in range(nl):
                    for ver in range(2):
                        if ver == 0:
                            f1 = T.phase(ft, fx, freg, foff[A], foff[A + 1], t[k] - 10 * M - L[l])
                            f0 = T.phase(ft, fx, freg, foff[A], foff[A + 1], t[k - 1] - 10 * M - L[l])
                        else:
                            f1 = T.phase(t, x, reg, off[A], off[A + 1], t[k] - 10 * M - L[l])
                            f0 = T.phase(t, x, reg, off[A], off[A + 1], t[k - 1] - 10 * M - L[l])
                        h1, h0 = not np.isnan(f1), not np.isnan(f0)
                        za[ver, l, n], zb[ver, l, n] = h1, h0
                        yc[ver, l, n] = (math.cos(f1) if h1 else 0.0) - (math.cos(f0) if h0 else 0.0)
                        ys[ver, l, n] = (math.sin(f1) if h1 else 0.0) - (math.sin(f0) if h0 else 0.0)
                    every = every and h1 and h0
                if every:
                    C3[n3], S3[n3] = C[n], S[n]
                    for l in range(nl):
                        yc[2, l, n3], ys[2, l, n3] = yc[1, l, n], ys[1, l, n]
                        za[2, l, n3] = zb[2, l, n3] = True
                    n3 += 1
                n += 1
            if n < 15:
                continue
            for ver in range(2):
                add(out, ver, n, C, S, yc[ver], ys[ver], za[ver], zb[ver], uu[q])
            if n3 >= 15:
                add(out, 2, n3, C3, S3, yc[2], ys[2], za[2], zb[2], uu[q])
    return out


def start(encs):
    global ENCS, MINS
    ENCS, MINS = encs, [T.minutes(en.off, en.t, en.x, en.reg) for en in encs]


def task(job):
    i, M = job
    en = ENCS[i]
    return one_move(en.off, en.first, en.last, en.t, en.x, en.reg, en.foff, en.ft, en.fx, en.freg,
                    en.b0, en.doff, en.d, MINS[i], M, DELAYS)


def run(encs, moves=MOVES, workers=1):
    res = {"counts": [], "sums": np.zeros((3, 3, 3, len(DELAYS)))}
    for i, en in enumerate(encs):
        real = ~np.isnan(en.x)
        mins = T.minutes(en.off, en.t, en.x, en.reg)
        if len(mins[0]) and (mins[3] - mins[2]).max() >= 400:
            raise SystemExit("a minute with 400 changes: enlarge the buffer")
        res["counts"].append({
            "tracks": en.n, "intervals": int(real.sum()), "not_regular": int((real & ~en.reg).sum()),
            "filled": {n: int((en.nfill == n).sum()) for n in range(2, 7)},
            "changes_in_counted_minutes": len(mins[6]), "counted_minutes": len(mins[0])})
    jobs = [(i, M) for i in range(3) for M in moves]
    start(encs)
    if workers > 1:
        with ProcessPoolExecutor(workers, initializer=start, initargs=(encs,)) as pool:
            parts = list(pool.map(task, jobs))
    else:
        parts = [task(j) for j in jobs]
    for (i, M), part in zip(jobs, parts):           # fixed order, so the sums do not depend on workers
        res["sums"][i] += part
    return res


def table(sums):
    """sums[version, part, delay] -> report for one group of encounters."""
    out = []
    for v in range(3):
        n, k, I = sums[v, 0, :3]
        row = {"version": v + 1, "pair_minutes": int(n), "clicks": int(k)}
        for name, part in (("", 1), ("_whole_difference_0", 2)):
            kept = sums[v, part] / I if I else np.full(len(DELAYS), np.nan)
            row["kept0" + name] = float(kept[0])
            row["relative" + name] = [float(q) for q in kept / kept[0]]
        out.append(row)
    return out


def main():
    data, dest = sys.argv[1:3]
    made_up = "--made-up" in sys.argv
    t0 = time.time()
    encs, sha = T.read(data, check=not made_up)
    res = run(encs, workers=min(8, int(os.environ.get("W2H_JOBS", "8"))))
    if not made_up:
        got = tuple(c["tracks"] for c in res["counts"]), tuple(c["counted_minutes"] for c in res["counts"])
        print("tracks", got[0], "text says", T.TRACKS, "| counted minutes", got[1], "text says", T.MINUTES)
    rep = {"sha256": sha, "delays": list(DELAYS), "counts": res["counts"],
           "pooled": table(res["sums"].sum(0))}
    for i, name in enumerate(("16 July", "18 September", "28 October")):
        rep[name] = table(res["sums"][i])
    json.dump(rep, open(dest, "w"), indent=1)
    for c in rep["counts"]:
        print(c)
    for name in ("pooled", "16 July", "18 September", "28 October"):
        print(name)
        for row in rep[name]:
            for tail in ("", "_whole_difference_0"):
                print(f"  v{row['version']}{tail:20s} n={row['pair_minutes']} clicks={row['clicks']} "
                      f"kept0={row['kept0' + tail]:.4f} rel=" + " ".join(f"{q:.4f}" for q in row["relative" + tail]))
    print(f"seconds {time.time() - t0:.1f}")


if __name__ == "__main__":
    main()
