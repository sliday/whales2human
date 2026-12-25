"""Independent plain-Python checker for irregularity-imu (zero imports from score.py).

Usage:
  python3 -IB experiments/irregularity-imu/check.py /path/to/clall.txt /path/to/S06_dir
"""
import bisect
import math
import pathlib
import random
import statistics
import sys

import scipy.io as sio

TAGS = (
    "14_106a 14_106b 14_114a 14_114b 14_119a 14_119b 15_061b 15_078a 15_078b 15_078c "
    "15_085a 15_090a 15_090b 15_090c 15_091a 15_091b 15_097a 15_100a 15_100b 16_103a 16_133a"
).split()
CI_LO = 0.025 / 3.0
CI_HI = 1.0 - 0.025 / 3.0


def q_lin(xs, p):
    pos = p * (len(xs) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (pos - lo) * (xs[hi] - xs[lo])


def solve_ols(rows_x, ys):
    k = len(rows_x[0])
    if len(rows_x) < k + 2:
        return None
    A = [[0.0] * (k + 1) for _ in range(k)]
    for x, y in zip(rows_x, ys):
        for i in range(k):
            for j in range(k):
                A[i][j] += x[i] * x[j]
            A[i][k] += x[i] * y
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
    dmap = {}
    for _, dt, v in tv:
        dmap.setdefault(dt, []).append(v)
    keys = sorted(dmap)
    est = sum(v for _, _, v in tv) / len(tv)
    ds, dc = [sum(dmap[k]) for k in keys], [len(dmap[k]) for k in keys]
    rng = random.Random(1767)
    draws = []
    for _ in range(10000):
        s = c = 0.0
        for _ in range(len(keys)):
            j = rng.randrange(len(keys))
            s += ds[j]; c += dc[j]
        draws.append(s / c)
    draws.sort()
    return est, q_lin(draws, CI_LO), q_lin(draws, CI_HI), len(tv), len(keys)


def main():
    clall_p, s06_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    want = {"sw" + n for n in TAGS}
    raw = {t: [] for t in want}
    with clall_p.open("r", encoding="utf-8") as f:
        f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tg = parts[2].strip('"')
            if tg in want:
                raw[tg].append((math.nan if parts[1].strip('"') == "NA" else float(parts[1].strip('"')),
                                math.nan if parts[3].strip('"') == "NA" else float(parts[3].strip('"'))))

    evs = []
    for name in TAGS:
        pts = sorted((s, z) for s, z in raw["sw" + name] if math.isfinite(s))
        tl, zl = [], []
        for s, z in pts:
            if not tl or s != tl[-1]:
                tl.append(s); zl.append(z)
        m = sio.loadmat(next(s06_p.glob(f"sw??_{name.split('_')[1]}prh*.mat")), variable_names=["pitch", "roll", "Aw", "fs"])
        fs = float(m["fs"].squeeze())
        p = m["pitch"].squeeze().astype(float).tolist()
        r = m["roll"].squeeze().astype(float).tolist()
        aw = m["Aw"].astype(float).tolist()
        n_s = len(p)
        k = int(round(fs))
        valid = [math.isfinite(p[i]) and math.isfinite(r[i]) and all(math.isfinite(v) for v in aw[i]) for i in range(n_s)]
        u = [(math.sin(0.0 if not math.isfinite(p[i]) else p[i]),
              -math.sin(0.0 if not math.isfinite(r[i]) else r[i]) * math.cos(0.0 if not math.isfinite(p[i]) else p[i]),
              -math.cos(0.0 if not math.isfinite(r[i]) else r[i]) * math.cos(0.0 if not math.isfinite(p[i]) else p[i]))
             for i in range(n_s)]
        tr = [math.degrees(math.acos(max(-1.0, min(1.0, u[i + k][0] * u[i][0] + u[i + k][1] * u[i][1] + u[i + k][2] * u[i][2])))) for i in range(n_s - k)]
        tilt = [tr[0]] * (k // 2) + tr + [tr[-1]] * (k - k // 2)
        jerk = [0.0] + [math.sqrt(sum(((0.0 if not math.isfinite(aw[i][c]) else aw[i][c]) - (0.0 if not math.isfinite(aw[i - 1][c]) else aw[i - 1][c])) ** 2 for c in range(3))) * fs for i in range(1, n_s)]

        g = [tl[i + 1] - tl[i] for i in range(len(tl) - 1)]
        runs, rr = [], 0
        for gv in g:
            rr = rr + 1 if 0.2 <= gv <= 2.5 else 0
            runs.append(rr)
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
            kk = e + 1
            while kk < len(g) and 0.2 <= g[kk] <= 2.5:
                kk += 1
            if kk - (e + 1) < 1:
                continue
            ll = math.log(g[e - 1] / statistics.median(g[e - 6 : e - 1]))
            if abs(ll) > math.log(2.0):
                continue
            s0, s1 = int(round((tl[e] - 12.0) * fs)), int(round((tl[e] + 3.0) * fs))
            if s0 < 0 or s1 > n_s or not all(valid[s0:s1]):
                continue
            a0, b0 = int(round((tl[e] - 2.0) * fs)), int(round(tl[e] * fs))
            a1, b1 = int(round((tl[e] - 12.0) * fs)), int(round((tl[e] - 6.0) * fs))
            dt_pre = math.log(sum(tilt[a0:b0]) / (b0 - a0) + 1e-4) - math.log(sum(tilt[a1:b1]) / (b1 - a1) + 1e-4)
            dj_pre = math.log(sum(jerk[a0:b0]) / (b0 - a0) + 1e-4) - math.log(sum(jerk[a1:b1]) / (b1 - a1) + 1e-4)
            evs.append((name, name[:6], abs(ll), ll, dt_pre, dj_pre))

    print(f"CHECK events={len(evs)}")
    for lbl, col in (("P1 slope_tilt_pre", 4), ("P2 slope_jerk_pre", 5)):
        by_t = {}
        for row in evs:
            by_t.setdefault(row[0], (row[1], []))[1].append(row)
        tv, nev = [], 0
        for tg, (dt, rows) in sorted(by_t.items()):
            if len(rows) >= 15:
                b = solve_ols([[1.0, r[2], r[3]] for r in rows], [r[col] for r in rows])
                if b is not None:
                    tv.append((tg, dt, b[1])); nev += len(rows)
        est, lo, hi, nt, nd = boot(tv)
        print(f"{lbl}: {est:+.4f} ({lo:+.4f} to {hi:+.4f}) tags={nt} dates={nd} n={nev}")


if __name__ == "__main__":
    main()