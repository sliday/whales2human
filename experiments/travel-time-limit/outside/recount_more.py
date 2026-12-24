"""After the first report: the remaining sets of the six cells, and the checks that can stop a verdict.
python recount_more.py DATA OUT.csv      (8 processes; written after results/ was opened)"""
import csv
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from numba import njit

import job_b
import tracks as T

SIX = {4: 1500, 5: 400, 7: 600, 8: 600, 23: 150, 24: 400}
# cell: sets, delay, size, source is the recorded clicks
OTHER = {1: (200, 0.0, 3.0, True), 2: (200, 0.0, 3.75, True), 3: (200, 0.0, 4.0, True), 21: (50, 0.0, 0.0, False),
         20: (150, 2.0, 12.0, False), 22: (50, 0.0, 12.0, False)}


@njit(cache=True)
def told_sums(off, first, last, t, x, reg, foff, ft, fx, freg, b0, doff, d, Bt, mins, r, M, L):
    """The pooled sums when the score takes A's phase from the filled copy, L earlier."""
    whale, wmin, lo, hi, vv, uu, click, e = mins
    top = bot = 0.0
    c, s, ee = np.empty(len(e) + 1), np.empty(len(e) + 1), np.empty(len(e) + 1)
    kk = np.empty(len(e) + 1, np.int64)
    for q in range(len(whale)):
        B = whale[q]
        for A in range(len(off) - 1):
            if not T.hears(first, last, A, B, M) or not T.gap(b0, doff, d, A, B, wmin[q], M) >= 0.5 - T.TOL:
                continue
            n = 0
            for p in range(lo[q], hi[q]):
                if np.isnan(T.usable(t, x, reg, off[A], off[A + 1], Bt, click[p], M)):
                    continue
                f = T.phase(ft, fx, freg, foff[A], foff[A + 1], Bt[click[p]] - 10 * M - L)
                if not np.isnan(f):
                    c[n], s[n], ee[n], kk[n] = math.cos(f), math.sin(f), e[p], click[p]
                    n += 1
            if n < 15:
                continue
            c[:n] -= np.mean(c[:n])
            s[:n] -= np.mean(s[:n])
            v = np.sum(c[:n] * ee[:n]) ** 2 + np.sum(s[:n] * ee[:n]) ** 2
            for i in range(n):
                for j in range(n):
                    h = abs(kk[i] - kk[j])
                    pij = c[i] * c[j] + s[i] * s[j]
                    if h <= 6:
                        v -= pij * r[h]
                    bot += pij * pij / uu[q] ** 4
            top += v / uu[q] ** 2
    return top, bot


def other(cell, i):
    _, L, size, clicks = OTHER[cell]
    moves, plan = job_b.draws(ENCS, cell, i)
    old, top, bot = [], 0.0, 0.0
    new = []
    for en, (M, start, who, ab) in zip(ENCS, plan):
        src = (en.off, en.t, en.x, en.reg) if clicks else (en.foff, en.ft, en.fx, en.freg)
        s = job_b.rebuild(en.off, en.t, en.x, *src, start, who, ab, np.zeros(1, np.int64), False, M, L, size)
        sx = np.full(len(s), np.nan)
        sx[:-1] = np.diff(s)
        sx[en.off[1:] - 1] = np.nan
        rows, mins, r = T.score_encounter(en, M, s, sx)
        new.append(rows)
        rec = T.minutes(en.off, en.t, en.x, en.reg)
        r0, _ = T.echo(rec[2], rec[3], rec[6], rec[7])
        old.append(T.score(en.off, en.first, en.last, en.t, en.x, en.reg, en.b0, en.doff, en.d, s, mins, r0, M))
        if cell in (20, 22):
            a, b = told_sums(en.off, en.first, en.last, en.t, en.x, en.reg, en.foff, en.ft, en.fx, en.freg,
                             en.b0, en.doff, en.d, s, mins, r, M, L)
            top, bot = top + a, bot + b
    oldn = np.concatenate([T.nearest_rows(q) for q in old])
    newn = np.concatenate([T.nearest_rows(q) for q in new])
    told = 2 * top / bot if bot else float("nan")
    return [cell, i, *moves, T.beat(np.concatenate(new)), T.beat(newn), T.beat(np.concatenate(old)), T.beat(oldn), told, ""]


def six(cell, i):
    mv, pooled, near, _, _, _, told, back = job_b.one_set(ENCS, cell, i, edges=False)
    return [cell, i, *mv, pooled, near, "", "", told if cell == 24 else "", back]


def start(path):
    global ENCS
    ENCS = T.read(path)[0]


def job(ci):
    return other(*ci) if ci[0] in OTHER else six(*ci)


if __name__ == "__main__":
    jobs = [(c, i) for c, n in SIX.items() for i in range(100, n)] + [(c, i) for c in OTHER for i in range(OTHER[c][0])]
    start(sys.argv[1])
    job((4, 100)), job((23, 100)), job((20, 0))         # compile once
    with ProcessPoolExecutor(int(os.environ.get("W2H_JOBS", 8)), initializer=start, initargs=(sys.argv[1],)) as pool, \
            open(sys.argv[2], "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cell", "i", "move1", "move2", "move3", "pooled", "nearest", "pooled_old_r", "nearest_old_r", "told",
                    "clicks_not_after"])
        for row in pool.map(job, jobs, chunksize=5):
            w.writerow(row)
    print("rows", len(jobs))
