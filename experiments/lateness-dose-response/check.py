"""Independent plain-Python checker for lateness-dose-response (zero imports from score.py or NumPy).

Usage:
  python3 -IB experiments/lateness-dose-response/check.py /path/to/clall.txt
"""
import bisect
import math
import pathlib
import random
import statistics
import sys

TRIM = math.log(2.0)


def q_lin(xs, p):
    pos = p * (len(xs) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (pos - lo) * (xs[hi] - xs[lo])


def solve_ols(rows_x, ys):
    k = len(rows_x[0])
    if len(rows_x) < k + 2:
        return None
    # Normal equations X'X b = X'y solved by Gaussian elimination with partial pivoting
    A = [[0.0] * (k + 1) for _ in range(k)]
    for x, y in zip(rows_x, ys):
        for i in range(k):
            xi = x[i]
            for j in range(k):
                A[i][j] += xi * x[j]
            A[i][k] += xi * y
    for col in range(k):
        piv = max(range(col, k), key=lambda r: abs(A[r][col]))
        if abs(A[piv][col]) < 1e-12:
            return None
        A[col], A[piv] = A[piv], A[col]
        div = A[col][col]
        for j in range(col, k + 1):
            A[col][j] /= div
        for r in range(k):
            if r != col:
                fac = A[r][col]
                for j in range(col, k + 1):
                    A[r][j] -= fac * A[col][j]
    return [A[i][k] for i in range(k)]


def boot(tv):
    bmap = {}
    for _, blk, v in tv:
        bmap.setdefault(blk, []).append(v)
    keys = sorted(bmap)
    est = sum(v for _, _, v in tv) / len(tv)
    bs, bc = [sum(bmap[k]) for k in keys], [len(bmap[k]) for k in keys]
    rng = random.Random(1767)
    draws = []
    for _ in range(10000):
        s = c = 0.0
        for _ in range(len(keys)):
            j = rng.randrange(len(keys))
            s += bs[j]; c += bc[j]
        draws.append(s / c)
    draws.sort()
    return est, q_lin(draws, 0.0125), q_lin(draws, 0.9875), len(tv), len(keys)


def main():
    raw = {}
    with pathlib.Path(sys.argv[1]).open("r", encoding="utf-8") as f:
        f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            sv = math.nan if parts[1].strip('"') == "NA" else float(parts[1].strip('"'))
            tg = parts[2].strip('"')
            zv = math.nan if parts[3].strip('"') == "NA" else float(parts[3].strip('"'))
            raw.setdefault(tg, []).append((sv, zv))

    ev_p = []
    for tg in sorted(raw):
        pts = sorted((s, z) for s, z in raw[tg] if math.isfinite(s))
        tl, zl = [], []
        for s, z in pts:
            if not tl or s != tl[-1]:
                tl.append(s); zl.append(z)
        if len(tl) < 2:
            continue
        g = [tl[i + 1] - tl[i] for i in range(len(tl) - 1)]
        runs, r = [], 0
        for gv in g:
            r = r + 1 if 0.2 <= gv <= 2.5 else 0
            runs.append(r)
        did = [0]
        for i in range(len(g)):
            did.append(did[-1] + (1 if (g[i] > 300.0 or zl[i + 1] < 50.0) else 0))
        dmax = {}
        for d, zv in zip(did, zl):
            if math.isfinite(zv) and (d not in dmax or zv > dmax[d]):
                dmax[d] = zv
        for e in range(len(g)):
            if g[e] < 3.0 or e <= 7 or runs[e - 1] < 21 or e + 1 >= len(tl):
                continue
            top = dmax.get(did[e], math.nan)
            ze, zn = zl[e], zl[e + 1]
            if not (math.isfinite(ze) and math.isfinite(zn) and math.isfinite(top)):
                continue
            if top < 300.0 or ze < 0.8 * top:
                continue
            back = bisect.bisect_left(tl, tl[e] - 20.0)
            zb = zl[back]
            if not math.isfinite(zb) or abs(ze - zb) / max(tl[e] - tl[back], 1.0) >= 0.5:
                continue
            k = e + 1
            while k < len(g) and 0.2 <= g[k] <= 2.5:
                k += 1
            nr = k - (e + 1)
            if nr < 1 or k >= len(g) or g[k] < 0.2:
                continue
            ll = math.log(g[e - 1] / statistics.median(g[e - 6 : e - 1]))
            lp = math.log(g[e - 2] / statistics.median(g[e - 7 : e - 2]))
            ev_p.append((tg, tg[:4], math.log(nr), ll, lp, math.log(float(runs[e - 1])), math.log(g[e])))

    print(f"CHECK pause_end={len(ev_p)}")
    bt1, bt2 = {}, {}
    for row in ev_p:
        if abs(row[3]) <= TRIM:
            bt1.setdefault(row[0], (row[1], []))[1].append(row)
            if abs(row[4]) <= TRIM:
                bt2.setdefault(row[0], (row[1], []))[1].append(row)

    tv1, n1 = [], 0
    for tg, (blk, rows) in sorted(bt1.items()):
        if len(rows) >= 20:
            b = solve_ols([[1.0, r[3], r[5], r[6]] for r in rows], [r[2] for r in rows])
            if b is not None:
                tv1.append((tg, blk, b[1])); n1 += len(rows)
    e1, l1, h1, nt1, nb1 = boot(tv1)
    print(f"P1 beta_last_adj: {e1:+.4f} ({l1:+.4f} to {h1:+.4f}) tags={nt1} blocks={nb1} n={n1}")

    tv2, n2 = [], 0
    for tg, (blk, rows) in sorted(bt2.items()):
        if len(rows) >= 20:
            b = solve_ols([[1.0, r[3], r[4], r[5], r[6]] for r in rows], [r[2] for r in rows])
            if b is not None:
                tv2.append((tg, blk, b[1] - b[2])); n2 += len(rows)
    e2, l2, h2, nt2, nb2 = boot(tv2)
    print(f"P2 beta_last - beta_prev: {e2:+.4f} ({l2:+.4f} to {h2:+.4f}) tags={nt2} blocks={nb2} n={n2}")


if __name__ == "__main__":
    main()