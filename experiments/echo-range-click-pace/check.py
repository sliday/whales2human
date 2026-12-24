#!/usr/bin/env python3
"""Independent zero-shared-code verifier for T-2580 (echo-range-click-pace).

Uses scipy.io.loadmat strictly to read the binary MATLAB .mat container;
all filtering, feature construction, ridge regression (Gaussian elimination),
LODO evaluation, and OLS pitch-mediation checks are written from scratch in
pure Python stdlib.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import scipy.io

ALPHA = 10.0
MIN_CLICKS = 50


def as_floats(val) -> list[float]:
    if val is None:
        return []
    if hasattr(val, "ravel"):
        return [float(x) for x in val.ravel().tolist()]
    if isinstance(val, (list, tuple)):
        return [float(x) for x in val]
    return [float(val)]


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r == col:
                continue
            f = M[r][col]
            if f != 0.0:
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
    y_mu = sum(y_tr) / n
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for row, yv in zip(X_tr, y_tr):
        z = [(row[j] - mu[j]) / sd[j] for j in range(p)]
        yc = yv - y_mu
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
        pred = y_mu + sum(((row[j] - mu[j]) / sd[j]) * w[j] for j in range(p))
        err = yv - pred
        se += err * err
    return se / len(y_te)


def eval_lodo_pure(dives: list[dict], k0: str, k1: str, ky: str) -> tuple[int, int, float, float, float]:
    valid = [d for d in dives if len(d[ky]) >= MIN_CLICKS]
    m0s, m1s = [], []
    for hold in range(len(valid)):
        X0_tr, X1_tr, y_tr = [], [], []
        for j, d in enumerate(valid):
            if j != hold:
                X0_tr.extend(d[k0])
                X1_tr.extend(d[k1])
                y_tr.extend(d[ky])
        m0 = ridge_mse(X0_tr, y_tr, valid[hold][k0], valid[hold][ky])
        m1 = ridge_mse(X1_tr, y_tr, valid[hold][k1], valid[hold][ky])
        m0s.append(m0)
        m1s.append(m1)
    mm0 = sum(m0s) / len(m0s)
    mm1 = sum(m1s) / len(m1s)
    return len(valid), sum(len(d[ky]) for d in valid), mm0, mm1, mm0 - mm1


def ols_raw_and_ctrl(p10: list[float], bot: list[float], y: list[float]) -> tuple[float, float]:
    n = len(y)
    mp = sum(p10) / n
    my = sum(y) / n
    raw = sum((a - mp) * (b - my) for a, b in zip(p10, y)) / sum((a - mp) ** 2 for a in p10)
    # 3x3 normal equations for [1, p10, bot]
    A = [[0.0] * 3 for _ in range(3)]
    rhs = [0.0] * 3
    for a, b, yv in zip(p10, bot, y):
        v = (1.0, a, b)
        for i in range(3):
            rhs[i] += v[i] * yv
            for j in range(3):
                A[i][j] += v[i] * v[j]
    sol = solve_linear(A, rhs)
    return raw, sol[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    prim = json.loads(args.primary_json.read_text(encoding="utf-8"))
    mat = scipy.io.loadmat(str(args.data_dir / "sw17_196a_data.mat"), simplify_cells=True)
    dives = []
    for d in mat["whale"]:
        t = as_floats(d["CLclean"])
        n = len(t)
        if n < 10:
            continue
        bot = as_floats(d["bottom_dist"])
        pitch = as_floats(d["pitch_per_click"])
        if len(bot) != n or len(pitch) != n:
            continue
        bs = as_floats(d["buzz_start"])
        be = as_floats(d["buzz_end"])
        intervals = [(s - 0.5, e + 0.5) for s, e in zip(bs, be) if math.isfinite(s) and math.isfinite(e)]
        bad = [False] * n
        for i, ti in enumerate(t):
            for s, e in intervals:
                if s <= ti <= e:
                    bad[i] = True
                    break
        ici = [t[i + 1] - t[i] for i in range(n - 1)]
        X0, X1, y = [], [], []
        nX0, nX1, ny = [], [], []
        p2_p, p2_b, p2_y = [], [], []
        for i in range(2, n - 1):
            if bad[i - 2] or bad[i - 1] or bad[i] or bad[i + 1]:
                continue
            g0, g1, g2 = ici[i - 2], ici[i - 1], ici[i]
            if not (math.isfinite(g0) and math.isfinite(g1) and math.isfinite(g2)):
                continue
            if not (0.25 <= g0 <= 2.50 and 0.25 <= g1 <= 2.50 and 0.25 <= g2 <= 2.50):
                continue
            if not (math.isfinite(bot[i - 1]) and bot[i - 1] > 0.0 and math.isfinite(bot[i - 2]) and bot[i - 2] > 0.0):
                continue
            if not (math.isfinite(pitch[i]) and math.isfinite(pitch[i - 1]) and math.isfinite(pitch[i - 2])):
                continue
            yv = math.log(g2)
            lp = math.log(g1)
            dlp = lp - math.log(g0)
            row0 = [lp, dlp, pitch[i], pitch[i - 1], pitch[i] - pitch[i - 1]]
            row1 = row0 + [bot[i - 1], bot[i - 1] - bot[i - 2]]
            X0.append(row0)
            X1.append(row1)
            y.append(yv)
            if bot[i - 1] <= 0.30:
                nX0.append(row0)
                nX1.append(row1)
                ny.append(yv)
            if math.isfinite(bot[i]) and bot[i] > 0.0:
                p2_p.append(pitch[i] / 10.0)
                p2_b.append(bot[i])
                p2_y.append(yv)
        if y:
            dives.append({
                "X0": X0, "X1": X1, "y": y,
                "nX0": nX0, "nX1": nX1, "ny": ny,
                "p2_p": p2_p, "p2_b": p2_b, "p2_y": p2_y,
            })

    nd, nc, m0, m1, dm = eval_lodo_pure(dives, "X0", "X1", "y")
    nd_n, nc_n, nm0, nm1, ndm = eval_lodo_pure(dives, "nX0", "nX1", "ny")
    raws, ctrls = [], []
    p2_clicks = 0
    for d in dives:
        if len(d["p2_y"]) >= MIN_CLICKS:
            r, c = ols_raw_and_ctrl(d["p2_p"], d["p2_b"], d["p2_y"])
            raws.append(r)
            ctrls.append(c)
            p2_clicks += len(d["p2_y"])
    mean_raw = sum(raws) / len(raws)
    mean_ctrl = sum(ctrls) / len(ctrls)

    diffs = [
        abs(m0 - prim["P1a_seafloor_echo"]["mse0"]),
        abs(m1 - prim["P1a_seafloor_echo"]["mse1"]),
        abs(dm - prim["P1a_seafloor_echo"]["dmse"]),
        abs(nm0 - prim["near_bottom_guard_0p30s"]["mse0"]),
        abs(nm1 - prim["near_bottom_guard_0p30s"]["mse1"]),
        abs(ndm - prim["near_bottom_guard_0p30s"]["dmse"]),
        abs(mean_raw - prim["P2_pitch_mediation"]["mean_beta_pitch_raw_per_10deg"]),
        abs(mean_ctrl - prim["P2_pitch_mediation"]["mean_beta_pitch_ctrl_per_10deg"]),
    ]
    max_diff = max(diffs)
    assert nd == prim["P1a_seafloor_echo"]["n_dives"], (nd, prim["P1a_seafloor_echo"]["n_dives"])
    assert nc == prim["P1a_seafloor_echo"]["n_clicks"], (nc, prim["P1a_seafloor_echo"]["n_clicks"])
    assert nc_n == prim["near_bottom_guard_0p30s"]["n_clicks"], (nc_n, prim["near_bottom_guard_0p30s"]["n_clicks"])
    assert p2_clicks == prim["P2_pitch_mediation"]["n_clicks"], (p2_clicks, prim["P2_pitch_mediation"]["n_clicks"])
    assert max_diff < 1e-9, f"Independent check mismatch: max_diff={max_diff} ({diffs})"
    print(f"INDEPENDENT_CHECK PASS (n={nc}, dives={nd}, max_abs_diff={max_diff:.3e} < 1e-9 across P1a, near-bottom guard, and P2)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
