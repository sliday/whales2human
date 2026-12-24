"""Section 5: planted sets.
python job_b.py DATA OUT.csv [--cells 4,5] [--from 0 --to 100] [--made-up]
Sets already in OUT.csv are skipped, so a stopped run can be started again."""
import argparse
import csv
import math
import os
import time

import numpy as np
from numba import njit

import tracks as T

# cell: delay s, size ms, nearest only
CELLS = {4: (1.0, 4.5, False), 5: (2.0, 4.5, False), 7: (0.0, 4.5, False),
         8: (0.0, 5.0, False), 23: (0.0, 4.0, True), 24: (0.0, 5.0, True)}
POOLED, NEAREST = 9.1166, 12.1248
HEAD = ["cell", "i", "move_0716", "move_0918", "move_1028", "pooled", "nearest", "pair_minutes",
        "minutes_with_a_pair", "on_edge", "nearest_other_reading", "clicks_not_after_the_one_before"]


@njit(cache=True)
def heard_lists(first, last, M):
    n = len(first)
    start = np.zeros(n + 1, np.int64)
    who = []
    for B in range(n):
        for A in range(n):
            if T.hears(first, last, A, B, M):
                who.append(A)
        start[B + 1] = len(who)
    return start, np.array(who, dtype=np.int64) if len(who) else np.zeros(0, np.int64)


@njit(cache=True)
def pushers(off, t, b0, doff, d, start, who, M):
    """For every recorded click, the place in `who` of the nearest whale of its minute, -1 if none."""
    out = np.full(len(t), -1, np.int64)
    for B in range(len(off) - 1):
        k = off[B]
        while k < off[B + 1]:
            w = math.floor((t[k] + T.TOL) / 60)
            low = np.inf
            for h in range(start[B], start[B + 1]):
                g = T.gap(b0, doff, d, who[h], B, w, M)
                if g >= 0.5 - T.TOL and g < low:
                    low = g
            pick = -1
            if low < np.inf:
                for h in range(start[B], start[B + 1]):
                    g = T.gap(b0, doff, d, who[h], B, w, M)
                    if g >= 0.5 - T.TOL and g <= low + T.TOL:
                        pick = h
                        break
            while k < off[B + 1] and math.floor((t[k] + T.TOL) / 60) == w:
                out[k] = pick
                k += 1
    return out


@njit(cache=True)
def rebuild(off, t, x, foff, ft, fx, freg, start, who, ab, pick, nearest, M, L, size):
    s = t.copy()
    for B in range(len(off) - 1):
        for k in range(off[B], off[B + 1] - 1):
            now = s[k]
            tot = 0.0
            if nearest:
                h0, h1 = (pick[k], pick[k] + 1) if pick[k] >= 0 else (0, 0)
            else:
                h0, h1 = start[B], start[B + 1]
            for h in range(h0, h1):
                A = who[h]
                f = T.phase(ft, fx, freg, foff[A], foff[A + 1], now - 10 * M - L)
                if not np.isnan(f):
                    tot += math.cos(f + ab[h, 0] + ab[h, 1] * now)
            s[k + 1] = now + x[k] + size / 1000 * tot
    return s


@njit(cache=True)
def on_edge(off, s, sx, first, last, At, M):
    """Comparisons of rebuilt clicks that fall within EDGE of a cut line (margin included)."""
    n = 0
    m, _ = T.regular(off, sx)
    for B in range(len(off) - 1):
        for k in range(off[B], off[B + 1]):
            q = (s[k] + T.TOL) / 60
            n += abs(q - round(q)) * 60 < T.EDGE
            if k < off[B + 1] - 1:
                n += abs(abs(sx[k] / m[k] - 1) - (0.25 - T.TOL)) < T.EDGE
                n += abs(m[k] - (0.3 + T.TOL)) < T.EDGE or abs(m[k] - (2 - T.TOL)) < T.EDGE
        for A in range(len(off) - 1):
            if not T.hears(first, last, A, B, M):
                continue
            for k in range(off[B], off[B + 1]):
                y = s[k] - 10 * M
                j = T.last_at(At, off[A], off[A + 1], y)
                for i in (j, j + 1):
                    if off[A] <= i < off[A + 1]:
                        n += abs(abs(y - At[i]) - (0.015 + T.TOL)) < T.EDGE
                        n += abs(y + T.TOL - At[i]) < T.EDGE
    return n


def draws(encs, cell, i):
    """Moves, heard lists and (a, b) in the order of the text."""
    rng = np.random.default_rng(1_000_000_000 + 10_000_000 * cell + i)
    moves = [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in range(3)]
    out = []
    for en, M in zip(encs, moves):
        start, who = heard_lists(en.first, en.last, M)
        ab = np.zeros((len(who), 2))
        for B in range(en.n):
            H = int(start[B + 1] - start[B])
            if H:
                ab[start[B]:start[B + 1]] = 2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (H, 2))
        out.append((M, start, who, ab))
    return moves, out


def one_set(encs, cell, i, spec=None, edges=True):
    L, size, nearest = spec or CELLS[cell]
    moves, plan = draws(encs, cell, i)
    rows, near, edge, back = [], [], 0, 0
    for en, (M, start, who, ab) in zip(encs, plan):
        pick = pushers(en.off, en.t, en.b0, en.doff, en.d, start, who, M) if nearest else np.zeros(1, np.int64)
        s = rebuild(en.off, en.t, en.x, en.foff, en.ft, en.fx, en.freg, start, who, ab, pick, nearest, M, L, size)
        sx = np.full(len(s), np.nan)
        sx[:-1] = np.diff(s)
        sx[en.off[1:] - 1] = np.nan
        back += int(np.sum(sx <= 0))
        got, _, _ = T.score_encounter(en, M, s, sx)
        rows.append(got)
        near.append(T.nearest_rows(got))
        if edges:
            edge += on_edge(en.off, s, sx, en.first, en.last, en.t, M)
    rows, near = np.concatenate(rows), np.concatenate(near)
    other = rows[rows[:, 1] == rows[:, 9]]      # a minute counts only if its nearest whale could be scored
    return moves, T.beat(rows), T.beat(near), len(rows), len(near), int(edge), T.beat(other), back


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data")
    p.add_argument("out")
    p.add_argument("--cells", default=",".join(map(str, CELLS)))
    p.add_argument("--from", dest="lo", type=int, default=0)
    p.add_argument("--to", dest="hi", type=int, default=100)
    p.add_argument("--made-up", action="store_true")
    a = p.parse_args()
    t0 = time.time()
    encs, _ = T.read(a.data, check=not a.made_up)
    done = set()
    if os.path.exists(a.out):
        done = {(int(r["cell"]), int(r["i"])) for r in csv.DictReader(open(a.out))}
    new = not done
    with open(a.out, "w" if new else "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(HEAD)
        for cell in map(int, a.cells.split(",")):
            for i in range(a.lo, a.hi):
                if (cell, i) in done:
                    continue
                mv, pooled, near, n, nn, edge, other, back = one_set(encs, cell, i)
                w.writerow([cell, i, *mv, f"{pooled:.15g}", f"{near:.15g}", n, nn, edge, f"{other:.15g}", back])
                fh.flush()
            print(f"cell {cell} written, {time.time() - t0:.1f} s", flush=True)
    rows = list(csv.DictReader(open(a.out)))
    for cell in CELLS:
        r = [q for q in rows if int(q["cell"]) == cell]
        lowp = [float(q["pooled"]) <= POOLED for q in r]
        lown = [float(q["nearest"]) <= NEAREST for q in r]
        print(f"cell {cell}: sets {len(r)}, pooled <= {POOLED}: {sum(lowp)}, and nearest <= {NEAREST}: "
              f"{sum(x and y for x, y in zip(lowp, lown))}, nearest alone: {sum(lown)}, "
              f"both with the other nearest reading: "
              f"{sum(x and float(q['nearest_other_reading']) <= NEAREST for x, q in zip(lowp, r))}, "
              f"sets with a click on an edge: {sum(int(q['on_edge']) > 0 for q in r)}")


if __name__ == "__main__":
    main()
