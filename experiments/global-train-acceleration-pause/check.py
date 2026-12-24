#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for T-2630 (global-train-acceleration-pause).

Zero NumPy, zero SciPy, zero pandas, zero shared code with score.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

CLALL_SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAGS_SHA256 = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
ALPHA = 10.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                f = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge_mse(X_tr: list[list[float]], y_tr: list[float], X_te: list[list[float]], y_te: list[float]) -> float:
    n = len(y_tr)
    p = len(X_tr[0])
    mu = [sum(row[j] for row in X_tr) / n for j in range(p)]
    sd = []
    for j in range(p):
        v = sum((row[j] - mu[j]) ** 2 for row in X_tr) / n
        s = math.sqrt(v)
        sd.append(s if s >= 1e-12 else 1.0)
    ym = sum(y_tr) / n
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for row, yv in zip(X_tr, y_tr):
        z = [(row[j] - mu[j]) / sd[j] for j in range(p)]
        yc = yv - ym
        for a in range(p):
            za = z[a]
            Xty[a] += za * yc
            for c in range(a, p):
                XtX[a][c] += za * z[c]
    for a in range(p):
        XtX[a][a] += ALPHA
        for c in range(a + 1, p):
            XtX[c][a] = XtX[a][c]
    w = solve_linear(XtX, Xty)
    se = 0.0
    for row, yv in zip(X_te, y_te):
        pred = ym + sum(((row[j] - mu[j]) / sd[j]) * w[j] for j in range(p))
        e = yv - pred
        se += e * e
    return se / len(y_te)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    prim = json.loads(args.primary_json.read_text(encoding="utf-8"))
    tags_path = args.data_dir / "ListOfTagsUsed.txt"
    clall_path = args.data_dir / "clall.txt"
    assert sha256_file(tags_path) == TAGS_SHA256
    assert sha256_file(clall_path) == CLALL_SHA256

    tag_reg: dict[str, str] = {}
    with tags_path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) >= 3:
                tag_reg[p[1].strip('"')] = p[2].strip('"')

    raw: dict[str, list[tuple[float, float]]] = {t: [] for t in tag_reg}
    with clall_path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) >= 4:
                tag = p[2].strip('"')
                if tag in raw:
                    raw[tag].append((float(p[1]), float(p[3]) if p[3] != "NA" else math.nan))

    by_reg: dict[str, tuple[list[list[float]], list[list[float]], list[float]]] = {}
    for tag in sorted(raw.keys()):
        rows = raw[tag]
        if not rows:
            continue
        rows.sort(key=lambda r: r[0])
        # unique timestamps
        t_u, z_u = [], []
        prev_t = None
        for tv, zv in rows:
            if prev_t is None or tv != prev_t:
                t_u.append(tv)
                z_u.append(zv)
                prev_t = tv
        # usual() filter: drop clicks with adjacent gap <= 0.2 s
        m = len(t_u)
        if m < 11:
            continue
        t_f, z_f = [], []
        for i in range(m):
            gp = (t_u[i] - t_u[i - 1]) if i > 0 else 9.0
            gn = (t_u[i + 1] - t_u[i]) if i + 1 < m else 9.0
            if gp > 0.2 and gn > 0.2:
                t_f.append(t_u[i])
                z_f.append(z_u[i])
        nf = len(t_f)
        if nf < 11:
            continue
        gaps = [t_f[i + 1] - t_f[i] for i in range(nf - 1)]
        reg = tag_reg[tag]
        s_idx = 0
        for i in range(nf):
            is_end = (i == nf - 1) or (gaps[i] >= 5.0)
            if is_end:
                e_idx = i
                k = e_idx - s_idx + 1
                if k >= 10 and e_idx < nf - 1:
                    ga = gaps[e_idx]
                    if 5.0 <= ga <= 600.0 and math.isfinite(z_f[s_idx]) and math.isfinite(z_f[e_idx]):
                        g = gaps[s_idx:e_idx]
                        if all(0.20 < gv < 5.0 for gv in g):
                            dur = t_f[e_idx] - t_f[s_idx]
                            if dur > 0.0:
                                lg = [math.log(gv) for gv in g]
                                lg_int = lg[:-1]
                                med_lg = statistics.median(lg_int)
                                ln_last = lg[-1] - med_lg
                                accel_int = (sum(lg_int[:3]) / 3.0) - (sum(lg_int[-3:]) / 3.0)
                                accel_2472 = lg_int[0] - med_lg
                                dz = (z_f[e_idx] - z_f[s_idx]) / dur
                                x0 = [math.log(k), math.log(dur), med_lg, z_f[e_idx], dz, ln_last]
                                x1 = x0 + [accel_int, accel_2472]
                                if reg not in by_reg:
                                    by_reg[reg] = ([], [], [])
                                by_reg[reg][0].append(x0)
                                by_reg[reg][1].append(x1)
                                by_reg[reg][2].append(math.log(ga))
                s_idx = i + 1

    regs = sorted(by_reg.keys())
    m0s, m1s = [], []
    n_tot = 0
    for hold in regs:
        X0_tr, X1_tr, y_tr = [], [], []
        for g in regs:
            if g != hold:
                X0_tr.extend(by_reg[g][0])
                X1_tr.extend(by_reg[g][1])
                y_tr.extend(by_reg[g][2])
        m0 = ridge_mse(X0_tr, y_tr, by_reg[hold][0], by_reg[hold][2])
        m1 = ridge_mse(X1_tr, y_tr, by_reg[hold][1], by_reg[hold][2])
        m0s.append(m0)
        m1s.append(m1)
        n_tot += len(by_reg[hold][2])

    mm0 = sum(m0s) / len(m0s)
    mm1 = sum(m1s) / len(m1s)
    dm = mm0 - mm1
    p1 = prim["P1_LORO_7regions"]
    assert n_tot == p1["n_trains"], (n_tot, p1["n_trains"])
    assert len(regs) == p1["n_groups"], (len(regs), p1["n_groups"])
    max_diff = max(abs(mm0 - p1["mse0"]), abs(mm1 - p1["mse1"]), abs(dm - p1["dmse"]))
    assert max_diff < 1e-9, f"Mismatch: {max_diff}"
    print(f"INDEPENDENT_CHECK PASS (n={n_tot}, regions={len(regs)}, max_abs_diff={max_diff:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
