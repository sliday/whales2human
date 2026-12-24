"""Independent pure-Python (stdlib-only) checker for T-2446.

Built directly from experiments/search-irregularity-coupling/plan.md without
importing score.py, numpy, or pandas. Solves ridge normal equations via
Gaussian elimination with partial pivoting.

Run from repo root:
  python3 -I experiments/search-irregularity-coupling/check.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import itertools
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

CLALL_SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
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
BIN_S = 30.0


def check_sha(path: Path) -> None:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != CLALL_SHA256:
        raise ValueError("SHA mismatch for clall.txt")


def percentile_linear(vals: list[float], q: float) -> float:
    s = sorted(vals)
    pos = (q / 100.0) * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return s[lo]
    return s[lo] + (pos - lo) * (s[hi] - s[lo])


def drop_shared(xs: list[float], zs: list[float], ys: list[float], tol: float = 0.15):
    ox, oz = [], []
    n = len(ys)
    for x, z in zip(xs, zs):
        i = bisect.bisect_left(ys, x)
        dl = abs(x - ys[i - 1]) if i > 0 else math.inf
        dr = abs(ys[i] - x) if i < n else math.inf
        if min(dl, dr) > tol:
            ox.append(x)
            oz.append(z)
    return ox, oz


def bin_feats(ts: list[float], zs: list[float], t0: float, n_bins: int):
    out = {}
    for k in range(n_bins):
        lo, hi = t0 + k * BIN_S, t0 + (k + 1) * BIN_S
        i0 = bisect.bisect_left(ts, lo)
        i1 = bisect.bisect_left(ts, hi)
        if i1 - i0 < 8:
            continue
        w = ts[i0:i1]
        zw = zs[i0:i1]
        if any(math.isnan(v) for v in zw):
            continue
        reg = [w[j + 1] - w[j] for j in range(len(w) - 1)]
        reg = [g for g in reg if 0.25 <= g <= 2.50]
        if len(reg) < 6:
            continue
        lg = [math.log(g) for g in reg]
        irr = percentile_linear(lg, 75.0) - percentile_linear(lg, 25.0)
        out[k] = (irr, statistics.median(lg), statistics.median(zw), (zw[-1] - zw[0]) / (w[-1] - w[0]))
    return out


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
            if r != col:
                f = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge_lodo(rows: list[dict], keys: list[str], lam: float = 1.0):
    dates = sorted({r["date"] for r in rows})
    mse_d = {}
    p = len(keys)
    for d in dates:
        tr = [r for r in rows if r["date"] != d]
        te = [r for r in rows if r["date"] == d]
        mus = [sum(r[k] for r in tr) / len(tr) for k in keys]
        sds = [math.sqrt(sum((r[k] - mus[j]) ** 2 for r in tr) / len(tr)) for j, k in enumerate(keys)]
        sds = [s if s > 1e-12 else 1.0 for s in sds]
        AtA = [[0.0] * (p + 1) for _ in range(p + 1)]
        Aty = [0.0] * (p + 1)
        for r in tr:
            z = [1.0] + [(r[k] - mus[j]) / sds[j] for j, k in enumerate(keys)]
            y = r["irr_Bnext"]
            for i in range(p + 1):
                Aty[i] += z[i] * y
                for j in range(p + 1):
                    AtA[i][j] += z[i] * z[j]
        for i in range(1, p + 1):
            AtA[i][i] += lam
        beta = solve_linear(AtA, Aty)
        se = 0.0
        for r in te:
            z = [1.0] + [(r[k] - mus[j]) / sds[j] for j, k in enumerate(keys)]
            se += (r["irr_Bnext"] - sum(b * zv for b, zv in zip(beta, z))) ** 2
        mse_d[d] = se / len(te)
    return mse_d


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--compare-json", type=Path)
    args = ap.parse_args()

    clall = args.data_dir / "clall.txt"
    check_sha(clall)
    need = {a for a, _, _, _ in PAIRS} | {b for _, b, _, _ in PAIRS}
    raw: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with clall.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) >= 4:
                t = p[2].strip('"')
                if t in need:
                    raw[t].append((float(p[1]), float(p[3]) if p[3] != "NA" else math.nan))

    clicks = {}
    for t, rows in raw.items():
        rows.sort(key=lambda r: r[0])
        ut, uz = [], []
        last = None
        for s, z in rows:
            if s != last:
                ut.append(s)
                uz.append(z)
                last = s
        clicks[t] = (ut, uz)

    data = []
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
        ta_c, za_c = drop_shared(ta, za, tb_al)
        tb_c, zb_c = drop_shared(tb_al, zb, ta)
        t0 = max(ta_c[0], tb_c[0])
        t1 = min(ta_c[-1], tb_c[-1])
        n_bins = int((t1 - t0) // BIN_S)
        fa = bin_feats(ta_c, za_c, t0, n_bins)
        fb = bin_feats(tb_c, zb_c, t0, n_bins)
        for fs, fl in ((fa, fb), (fb, fa)):
            for k in range(n_bins - 1):
                if k in fs and k in fl and (k + 1) in fl:
                    data.append({
                        "date": d, "irr_A": fs[k][0],
                        "irr_B": fl[k][0], "med_log_ici_B": fl[k][1], "med_z_B": fl[k][2], "dz_B": fl[k][3],
                        "irr_Bnext": fl[k + 1][0],
                    })

    base_k = ["irr_B", "med_log_ici_B", "med_z_B", "dz_B"]
    m0 = ridge_lodo(data, base_k)
    m1 = ridge_lodo(data, base_k + ["irr_A"])
    dates = sorted(m0.keys())
    diffs = [m0[d] - m1[d] for d in dates]
    dmse = sum(diffs) / len(diffs)
    obs = dmse
    p_exact = sum(1 for s in itertools.product((-1.0, 1.0), repeat=len(dates)) if sum(v * si for v, si in zip(diffs, s)) / len(dates) >= obs - 1e-12) / (1 << len(dates))
    print(f"CHECKER n={len(data)} ({len(dates)}d), dMSE={dmse:+.8f}, exact_p={p_exact:.6f}")

    if args.compare_json:
        ref = json.loads(args.compare_json.read_text(encoding="utf-8"))["primary"]
        assert len(data) == ref["n"]
        assert abs(dmse - ref["dmse"]) < 1e-9
        assert abs(p_exact - ref["p_exact"]) < 1e-12
        print("INDEPENDENT_CHECK PASS (exact agreement < 1e-9)")


if __name__ == "__main__":
    main()
