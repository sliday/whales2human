#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for s429c-paired-pause-synchrony.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
Reproduces exact usual(), shared(), 30 s binning, and LODO ridge normal equations
via Gaussian elimination to < 1e-9.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import os
import statistics
import sys
from pathlib import Path

SHA_C = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PAIRS = {
    ("sw14_119a", "sw14_119b"): 1870.17,
    ("sw15_061b", "sw15_061c"): 3833.84,
    ("sw15_078a", "sw15_078b"): 1224.22,
    ("sw15_078a", "sw15_078c"): 2466.84,
    ("sw15_078b", "sw15_078c"): 1242.62,
    ("sw15_078c2", "sw15_078d"): 586.55,
    ("sw15_090a", "sw15_090b"): 1449.72,
    ("sw15_091a", "sw15_091b"): 2011.47,
    ("sw18_140a", "sw18_140b"): 2093.46,
    ("sw19_241a", "sw19_241b"): 4230.11,
    ("sw21_215a", "sw21_215b"): 13570.05,
}
SKIP = 16346.25


def sha_ok(p: Path) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != SHA_C:
        raise SystemExit("SHA mismatch")


def usual_py(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    n = len(pts)
    out = []
    for i in range(n):
        gp = 9.0 if i == 0 else (pts[i][0] - pts[i - 1][0])
        gn = 9.0 if i == n - 1 else (pts[i + 1][0] - pts[i][0])
        if gp > 0.2 and gn > 0.2:
            out.append(pts[i])
    return out


def shared_py(x: list[float], y: list[float], run: int = 4, tol: float = 0.002, near: float = 2.5) -> list[bool]:
    nx, ny = len(x), len(y)
    hit = [False] * nx
    if nx <= run or ny <= run:
        return hit
    gx = [x[i + 1] - x[i] for i in range(nx - 1)]
    gy = [y[i + 1] - y[i] for i in range(ny - 1)]
    for i in range(nx - run):
        f = bisect.bisect_left(y, x[i])
        for step in range(-9, 10):
            j = f + step
            if j < 0 or j + run > len(gy):
                continue
            if abs(x[i] - y[j]) >= near:
                continue
            ok = True
            for q in range(run):
                if abs(gx[i + q] - gy[j + q]) >= tol:
                    ok = False
                    break
            if ok:
                for q in range(run + 1):
                    hit[i + q] = True
    return hit


def bins_py(t: list[float], z: list[float], t0: float, nb: int) -> list[dict]:
    ps, pe = [], []
    for i in range(len(t) - 1):
        if t[i + 1] - t[i] > 2.5:
            ps.append(t[i])
            pe.append(t[i + 1])
    out = []
    for k in range(nb):
        b0 = t0 + 30.0 * k
        b1 = b0 + 30.0
        lp = bisect.bisect_right(pe, b0)
        hp = bisect.bisect_left(ps, b1)
        pd = 0.0
        for idx in range(lp, hp):
            ov = min(b1, pe[idx]) - max(b0, ps[idx])
            if ov > 0.0:
                pd += ov
        i0 = bisect.bisect_left(t, b0)
        i1 = bisect.bisect_left(t, b1)
        nc = i1 - i0
        if nc >= 1:
            dm = sum(z[i0:i1]) / nc
            vz = (z[i1 - 1] - z[i0]) / max(t[i1 - 1] - t[i0], 1.0) if nc >= 2 else 0.0
        else:
            mid = 0.5 * (b0 + b1)
            j = bisect.bisect_left(t, mid)
            if 0 < j < len(t):
                dm = z[j - 1] + ((mid - t[j - 1]) / (t[j] - t[j - 1])) * (z[j] - z[j - 1])
            elif j == 0:
                dm = z[0]
            else:
                dm = z[-1]
            vz = 0.0
        regs = [math.log(t[idx + 1] - t[idx]) for idx in range(i0, min(i1, len(t) - 1)) if 0.20 < (t[idx + 1] - t[idx]) <= 2.50]
        pace = statistics.median(regs) if len(regs) >= 3 else math.nan
        a0 = bisect.bisect_left(t, b0 - 60.0)
        a1 = bisect.bisect_right(t, b1 + 60.0)
        out.append({"p": pd / 30.0, "pace": pace, "nreg": len(regs), "dm": dm, "dkm": dm / 1000.0, "vz": vz, "near": (a1 - a0) >= 1})
    return out


def gauss(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge(Xtr: list[list[float]], ytr: list[float], Xte: list[list[float]], lam: float = 1.0) -> list[float]:
    n = len(Xtr)
    p = len(Xtr[0])
    mu = [sum(Xtr[i][j] for i in range(n)) / n for j in range(p)]
    sd = [math.sqrt(sum((Xtr[i][j] - mu[j]) ** 2 for i in range(n)) / (n - 1)) for j in range(p)]
    sd = [s if s > 0.0 else 1.0 for s in sd]
    Ztr = [[(Xtr[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(n)]
    Zte = [[(Xte[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(len(Xte))]
    ym = sum(ytr) / n
    yc = [v - ym for v in ytr]
    A = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
    b = [0.0] * p
    for i in range(n):
        zi = Ztr[i]
        yi = yc[i]
        for r in range(p):
            zr = zi[r]
            b[r] += zr * yi
            for c in range(p):
                A[r][c] += zr * zi[c]
    beta = gauss(A, b)
    return [ym + sum(z[j] * beta[j] for j in range(p)) for z in Zte]


def lodo_py(rows: list[dict], ck: str):
    dates = sorted({r["d"] for r in rows})
    m0s, m1s, rels = [], [], []
    for dt in dates:
        tr = [r for r in rows if r["d"] != dt]
        te = [r for r in rows if r["d"] == dt]
        p0 = ridge([r["x0"] for r in tr], [r["y"] for r in tr], [r["x0"] for r in te])
        p1 = ridge([r["x0"] + [r[ck]] for r in tr], [r["y"] for r in tr], [r["x0"] + [r[ck]] for r in te])
        yt = [r["y"] for r in te]
        m0 = sum((a - b) ** 2 for a, b in zip(yt, p0)) / len(yt)
        m1 = sum((a - b) ** 2 for a, b in zip(yt, p1)) / len(yt)
        m0s.append(m0)
        m1s.append(m1)
        rels.append(100.0 * (m0 - m1) / m0)
    return len(rows), len(dates), sum(m0s) / len(dates), sum(m1s) / len(dates), sum(rels) / len(dates)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    clall = Path(args.data_dir) / "clall.txt"
    sha_ok(clall)

    need = set()
    for a, b in PAIRS:
        need.add("sw15_078c" if a == "sw15_078c2" else a)
        need.add("sw15_078c" if b == "sw15_078c2" else b)
    raw = {k: [] for k in need}
    with clall.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) < 4:
                continue
            tg = p[2].strip('"')
            if tg not in raw or p[1] == "NA" or p[3] == "NA":
                continue
            tv, zv = float(p[1]), float(p[3])
            if math.isfinite(tv) and math.isfinite(zv):
                raw[tg].append((tv, zv))
    tags = {}
    for k, pts in raw.items():
        pts.sort(key=lambda x: x[0])
        ded = []
        for tv, zv in pts:
            if not ded or tv > ded[-1][0]:
                ded.append((tv, zv))
        tags[k] = ded
    c = tags["sw15_078c"]
    tags["sw15_078c"] = [x for x in c if x[0] <= SKIP]
    tags["sw15_078c2"] = [x for x in c if x[0] > SKIP]

    rows = []
    for (a, b), off in sorted(PAIRS.items()):
        p1 = usual_py(tags[a])
        p2 = usual_py([(t + off, z) for t, z in tags[b]])
        t1 = [x[0] for x in p1]
        t2 = [x[0] for x in p2]
        s1 = shared_py(t1, t2)
        s2 = shared_py(t2, t1)
        p1 = [x for x, fl in zip(p1, s1) if not fl]
        p2 = [x for x, fl in zip(p2, s2) if not fl]
        if len(p1) < 10 or len(p2) < 10:
            continue
        t0 = max(p1[0][0], p2[0][0])
        te = min(p1[-1][0], p2[-1][0])
        nb = int(math.floor((te - t0) / 30.0))
        if nb < 4:
            continue
        b1 = bins_py([x[0] for x in p1], [x[1] for x in p1], t0, nb)
        b2 = bins_py([x[0] for x in p2], [x[1] for x in p2], t0, nb)
        dt = a[:8]
        for bA, bB in ((b1, b2), (b2, b1)):
            for k in range(nb - 2):
                ak, ak1, ak2, bk, bk1 = bA[k], bA[k + 1], bA[k + 2], bB[k], bB[k + 1]
                if not (ak["dm"] >= 100.0 and bk["dm"] >= 100.0 and bk1["dm"] >= 100.0):
                    continue
                if not (ak1["near"] and bk1["near"]) or math.isnan(bk["pace"]):
                    continue
                rows.append({"d": dt, "x0": [bk["p"], bk["pace"], bk["dkm"], bk["vz"]], "y": bk1["p"], "ck": ak["p"], "ck1": ak1["p"], "ck2": ak2["p"], "an": ak["nreg"]})

    g1 = [r for r in rows if r["an"] >= 3]
    ns = [r for r in rows if r["d"] != "sw19_241"]
    tasks = [
        ("primary_k", rows, "ck"),
        ("placebo_k1", rows, "ck1"),
        ("placebo_k2", rows, "ck2"),
        ("guard_g1", g1, "ck"),
        ("posthoc_no_sonar_k", ns, "ck"),
        ("posthoc_no_sonar_k1", ns, "ck1"),
        ("posthoc_no_sonar_k2", ns, "ck2"),
    ]
    md = 0.0
    for name, sub, ck in tasks:
        nb, nd, m0, m1, rel = lodo_py(sub, ck)
        exp = ref[name]
        assert nb == exp["n_bins"], f"{name} n_bins {nb} != {exp['n_bins']}"
        assert nd == exp["n_dates"], f"{name} n_dates {nd} != {exp['n_dates']}"
        for x, y in ((m0, exp["eq_mse0"]), (m1, exp["eq_mse1"]), (rel, exp["eq_rel_gain"])):
            d = abs(x - y)
            md = max(md, d)
            assert d < 1e-9, f"{name} diff {d}"
    print(f"check.py PASSED ({len(tasks)} LODO evaluations verified, max abs diff = {md:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
