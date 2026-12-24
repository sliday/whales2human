#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for T-2579 (S429C companion pause -> vertical response).

Zero shared code with score.py; uses only Python standard library (bisect, hashlib,
itertools, json, math, statistics) to verify clall.txt SHA-256, opportunity count,
LODO dMSE, and exact sign-flip p for P1 and P2 to < 1e-9.
"""

from __future__ import annotations

import argparse
import bisect
import hashlib
import itertools
import json
import math
import statistics
import sys
from pathlib import Path

EXPECTED_SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PAIRS = [
    ("sw14_119a", "sw14_119b", 1870.17, "2014-04-29"),
    ("sw15_061b", "sw15_061c", 3833.84, "2015-03-02"),
    ("sw15_078a", "sw15_078b", 1224.22, "2015-03-19"),
    ("sw15_078a", "sw15_078c", 2466.84, "2015-03-19"),
    ("sw15_078c", "sw15_078d", 586.55, "2015-03-19"),
    ("sw15_090a", "sw15_090b", 1449.72, "2015-03-31"),
    ("sw15_091a", "sw15_091b", 2011.47, "2015-04-01"),
    ("sw18_140a", "sw18_140b", 2093.46, "2018-05-20"),
    ("sw19_241a", "sw19_241b", 4230.11, "2019-08-29"),
    ("sw21_215a", "sw21_215b", 13570.05, "2021-08-03"),
]
SKIP_078C = 16346.25


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def shared_runs(xs: list[float], ys: list[float]) -> list[bool]:
    n, m = len(xs), len(ys)
    hit = [False] * n
    if n <= 4 or m <= 4:
        return hit
    gx = [xs[i + 1] - xs[i] for i in range(n - 1)]
    gy = [ys[i + 1] - ys[i] for i in range(m - 1)]
    for i in range(n - 4):
        pos = bisect.bisect_left(ys, xs[i])
        for step in range(-9, 10):
            j = pos + step
            if 0 <= j <= m - 5 and abs(xs[i] - ys[j]) < 2.5:
                if all(abs(gx[i + q] - gy[j + q]) < 0.002 for q in range(4)):
                    for q in range(5):
                        hit[i + q] = True
    return hit


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for c in range(col, n + 1):
            M[col][c] /= div
        for r in range(n):
            if r != col:
                f = M[r][col]
                for c in range(col, n + 1):
                    M[r][c] -= f * M[col][c]
    return [M[i][n] for i in range(n)]


def ridge_mse(tr_rows, te_rows, x_idx: list[int], y_idx: int) -> float:
    p = len(x_idx)
    n_tr = len(tr_rows)
    mus = [sum(r[c] for r in tr_rows) / n_tr for c in x_idx]
    sds = [math.sqrt(sum((r[c] - mus[k]) ** 2 for r in tr_rows) / n_tr) for k, c in enumerate(x_idx)]
    sds = [s if s > 1e-12 else 1.0 for s in sds]

    AtA = [[0.0] * (p + 1) for _ in range(p + 1)]
    Aty = [0.0] * (p + 1)
    for r in tr_rows:
        z = [1.0] + [(r[c] - mus[k]) / sds[k] for k, c in enumerate(x_idx)]
        y = r[y_idx]
        for i in range(p + 1):
            Aty[i] += z[i] * y
            zi = z[i]
            for j in range(p + 1):
                AtA[i][j] += zi * z[j]
    for i in range(1, p + 1):
        AtA[i][i] += 1.0
    w = solve_linear(AtA, Aty)

    se = 0.0
    for r in te_rows:
        z = [1.0] + [(r[c] - mus[k]) / sds[k] for k, c in enumerate(x_idx)]
        pred = sum(w[i] * z[i] for i in range(p + 1))
        se += (r[y_idx] - pred) ** 2
    return se / len(te_rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    clall = args.data_dir / "clall.txt"
    assert sha256(clall) == EXPECTED_SHA256, "clall.txt SHA-256 mismatch"

    need = {a for a, _, _, _ in PAIRS} | {b for _, b, _, _ in PAIRS}
    raw: dict[str, list[tuple[float, float]]] = {t: [] for t in need}
    with clall.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) >= 4:
                t = parts[2].strip('"')
                if t in raw:
                    z = float(parts[3]) if parts[3] != "NA" else math.nan
                    raw[t].append((float(parts[1]), z))

    clicks = {}
    for t, lst in raw.items():
        lst.sort(key=lambda r: r[0])
        dedup_t, dedup_z = [], []
        prev = None
        for tt, zz in lst:
            if prev is None or tt > prev:
                dedup_t.append(tt)
                dedup_z.append(zz)
                prev = tt
        clicks[t] = (dedup_t, dedup_z)

    def make_bins(ts, zs, t0, nb):
        lf, sf = {}, {}
        for k in range(nb):
            i0 = bisect.bisect_left(ts, t0 + k * 30.0)
            i1 = bisect.bisect_left(ts, t0 + (k + 1) * 30.0)
            if i1 - i0 < 2:
                continue
            w = ts[i0:i1]
            zw = zs[i0:i1]
            if any(math.isnan(v) for v in zw):
                continue
            g = [w[i + 1] - w[i] for i in range(len(w) - 1)]
            p_frac = min(1.0, sum(x for x in g if x >= 5.0) / 30.0)
            sf[k] = p_frac
            if len(w) >= 6 and (w[-1] - w[0]) >= 10.0:
                reg = [x for x in g if 0.25 <= x <= 2.50]
                if len(reg) >= 4:
                    dz = (zw[-1] - zw[0]) / (w[-1] - w[0])
                    lf[k] = (dz, abs(dz), statistics.median(zw), statistics.median(math.log(x) for x in reg), p_frac)
        return lf, sf

    # Row tuple: (date, dz_B, abs_dz_B, med_z_B, med_log_ici_B, pause_B, pause_A, y1, y2)
    rows = []
    for a, b, off, d in PAIRS:
        ta, za = clicks[a]
        tb, zb = clicks[b]
        if b == "sw15_078c":
            tb, zb = zip(*[(t, z) for t, z in zip(tb, zb) if t < SKIP_078C])
            tb, zb = list(tb), list(zb)
        elif a == "sw15_078c":
            ta, za = zip(*[(t, z) for t, z in zip(ta, za) if t > SKIP_078C])
            ta, za = list(ta), list(za)
        tb_al = [t + off for t in tb]
        ha = shared_runs(ta, tb_al)
        hb = shared_runs(tb_al, ta)
        ta_c = [t for t, h in zip(ta, ha) if not h]
        za_c = [z for z, h in zip(za, ha) if not h]
        tb_c = [t for t, h in zip(tb_al, hb) if not h]
        zb_c = [z for z, h in zip(zb, hb) if not h]
        t0 = max(ta_c[0], tb_c[0])
        t1 = min(ta_c[-1], tb_c[-1])
        nb = int((t1 - t0) // 30.0)
        la, sa = make_bins(ta_c, za_c, t0, nb)
        lb, sb = make_bins(tb_c, zb_c, t0, nb)
        for s_src, l_dst in ((sa, lb), (sb, la)):
            for k in range(nb - 1):
                if k in s_src and k in l_dst and (k + 1) in l_dst:
                    dz_b, adz_b, mz_b, mlg_b, pb = l_dst[k]
                    dz_bn = l_dst[k + 1][0]
                    rows.append((d, dz_b, adz_b, mz_b, mlg_b, pb, s_src[k], abs(dz_bn - dz_b), dz_bn))

    assert len(rows) == pri["P1_maneuver"]["n"], f"n mismatch: {len(rows)} vs {pri['P1_maneuver']['n']}"
    dates = sorted({r[0] for r in rows})
    max_diff = 0.0
    for key, y_idx in [("P1_maneuver", 7), ("P2_dz_next", 8)]:
        diffs = []
        for d in dates:
            tr = [r for r in rows if r[0] != d]
            te = [r for r in rows if r[0] == d]
            m0 = ridge_mse(tr, te, [1, 2, 3, 4, 5], y_idx)
            m1 = ridge_mse(tr, te, [1, 2, 3, 4, 5, 6], y_idx)
            diffs.append(m0 - m1)
        dmse = sum(diffs) / len(diffs)
        obs = dmse
        ge = sum(1 for signs in itertools.product((-1.0, 1.0), repeat=len(diffs)) if sum(s * v for s, v in zip(signs, diffs)) / len(diffs) >= obs - 1e-12)
        p_ex = ge / (1 << len(diffs))
        dd = abs(dmse - pri[key]["dmse"])
        dp = abs(p_ex - pri[key]["p_exact"])
        max_diff = max(max_diff, dd, dp)
        assert dd < 1e-9, f"{key} dmse diff {dd} >= 1e-9"
        assert dp < 1e-9, f"{key} p_exact diff {dp} >= 1e-9"

    print(f"INDEPENDENT_CHECK PASS (n={len(rows)}, max_abs_diff={max_diff:.3e} < 1e-9 across P1 and P2)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
