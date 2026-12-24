#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for s299r-post-buzz-recovery.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
Solves ridge normal equations via Gaussian elimination with partial pivoting and
verifies exact counts and all LODCO MSEs / rel_gain values to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

SHA_EXP = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


def sha_check(p: Path) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != SHA_EXP:
        raise SystemExit("SHA mismatch")


def fval(s: str | None) -> float | None:
    if s is None:
        return None
    t = s.strip()
    if not t or t.upper() in ("NA", "NAN", "NULL"):
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def gauss_solve(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r == col:
                continue
            fac = M[r][col]
            if fac != 0.0:
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge_py(Xtr: list[list[float]], ytr: list[float], Xte: list[list[float]], lam: float = 1.0) -> list[float]:
    n = len(Xtr)
    p = len(Xtr[0])
    mu = [sum(Xtr[i][j] for i in range(n)) / n for j in range(p)]
    sd = []
    for j in range(p):
        v = sum((Xtr[i][j] - mu[j]) ** 2 for i in range(n)) / (n - 1)
        s = math.sqrt(v)
        sd.append(s if s > 0.0 else 1.0)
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
    beta = gauss_solve(A, b)
    return [ym + sum(z[j] * beta[j] for j in range(p)) for z in Zte]


def lodco_py(rows: list[dict], ykey: str, cue_fn) -> tuple[int, int, float, float, float]:
    cls = sorted({r["cl"] for r in rows})
    m0s, m1s, rels = [], [], []
    for cl in cls:
        tr = [r for r in rows if r["cl"] != cl]
        te = [r for r in rows if r["cl"] == cl]
        X0_tr = [r["x0"] for r in tr]
        X0_te = [r["x0"] for r in te]
        X1_tr = [r["x0"] + [cue_fn(r)] for r in tr]
        X1_te = [r["x0"] + [cue_fn(r)] for r in te]
        y_tr = [r[ykey] for r in tr]
        y_te = [r[ykey] for r in te]
        p0 = ridge_py(X0_tr, y_tr, X0_te)
        p1 = ridge_py(X1_tr, y_tr, X1_te)
        m0 = sum((a - b) ** 2 for a, b in zip(y_te, p0)) / len(y_te)
        m1 = sum((a - b) ** 2 for a, b in zip(y_te, p1)) / len(y_te)
        m0s.append(m0)
        m1s.append(m1)
        rels.append(100.0 * (m0 - m1) / m0)
    return len(rows), len(cls), sum(m0s) / len(cls), sum(m1s) / len(cls), sum(rels) / len(cls)


def filter_cl10(rows: list[dict]) -> list[dict]:
    cnt: dict[str, int] = defaultdict(int)
    for r in rows:
        cnt[r["cl"]] += 1
    return [r for r in rows if cnt[r["cl"]] >= 10]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    p = Path(args.data_dir) / "s299r_supplement.csv"
    if not p.exists():
        p = Path(args.data_dir) / "Supplement_data.csv"
    sha_check(p)

    by_tag: dict[str, list[dict]] = defaultdict(list)
    first_sonar: dict[str, float] = {}
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind", "") or "").strip()
            t0 = fval(r.get("sfromtot"))
            et = (r.get("ExposureType", "") or "").strip()
            if not ind or t0 is None:
                continue
            if et in ("CAS", "HPS", "MPS"):
                if ind not in first_sonar or t0 < first_sonar[ind]:
                    first_sonar[ind] = t0
                continue
            if et != "BP":
                continue
            dur = fval(r.get("duration"))
            if dur is None:
                continue
            by_tag[ind].append({
                "ind": ind, "cl": ind[:8], "t0": t0, "dur": dur,
                "lab": (r.get("label", "") or "").strip(),
                "nlab": (r.get("nextLabel", "") or "").strip(),
                "df": fval(r.get("depth_first")), "pf": fval(r.get("pitch_first")),
                "vs": fval(r.get("vspeed_mean")), "od": fval(r.get("odba_rms")),
                "fl": fval(r.get("fluken")), "i1": fval(r.get("ICI_first")), "im": fval(r.get("ICI_med")),
            })

    def build_elig(strict_pre: bool) -> list[dict]:
        out = []
        for ind in sorted(by_tag):
            cut = first_sonar.get(ind, math.inf) if strict_pre else math.inf
            arr = sorted([x for x in by_tag[ind] if x["t0"] < cut], key=lambda x: x["t0"])
            for i in range(1, len(arr)):
                c, pr = arr[i], arr[i - 1]
                if c["lab"] != "RC" or pr["lab"] not in ("BUZZ", "RC"):
                    continue
                gap = c["t0"] - (pr["t0"] + pr["dur"])
                if not (0.0 <= gap <= 300.0) or c["dur"] <= 0.0:
                    continue
                if any(c[k] is None for k in ("df", "pf", "vs", "od", "fl", "i1", "im")):
                    continue
                if not (0.20 <= c["i1"] <= 2.50 and 0.20 <= c["im"] <= 2.50):
                    continue
                out.append({
                    "cl": c["cl"], "gap": gap, "df": c["df"],
                    "pb": 1.0 if pr["lab"] == "BUZZ" else 0.0,
                    "nlab": c["nlab"],
                    "x0": [c["df"], c["pf"], c["vs"], c["od"], c["fl"], math.log(c["dur"]), math.log(gap + 1.0)],
                    "y_first": math.log(c["i1"]),
                    "y_med": math.log(c["im"]),
                    "y_accel": math.log(c["i1"]) - math.log(c["im"]),
                })
        return filter_cl10(out)

    elig = build_elig(True)
    elig_all_bp = build_elig(False)

    tasks = [
        ("p1", elig, "y_first", lambda r: r["pb"]),
        ("s1", elig, "y_med", lambda r: r["pb"]),
        ("s2", elig, "y_accel", lambda r: r["pb"]),
        ("fut_placebo", filter_cl10([r for r in elig if r["nlab"] in ("BUZZ", "RC")]), "y_first", lambda r: 1.0 if r["nlab"] == "BUZZ" else 0.0),
        ("g_gap", filter_cl10([r for r in elig if r["gap"] <= 60.0]), "y_first", lambda r: r["pb"]),
        ("g_deep", filter_cl10([r for r in elig if r["df"] >= 200.0]), "y_first", lambda r: r["pb"]),
        ("p1_all_bp", elig_all_bp, "y_first", lambda r: r["pb"]),
    ]

    max_diff = 0.0
    for key, sub, yk, fn in tasks:
        nt, nc, m0, m1, rel = lodco_py(sub, yk, fn)
        exp = ref[key]
        assert nt == exp["n_trains"], f"{key} n_trains {nt} != {exp['n_trains']}"
        assert nc == exp["n_clusters"], f"{key} n_clusters {nc} != {exp['n_clusters']}"
        for a, b in ((m0, exp["eq_mse0"]), (m1, exp["eq_mse1"]), (rel, exp["eq_rel_gain"])):
            d = abs(a - b)
            max_diff = max(max_diff, d)
            assert d < 1e-9, f"{key} diff {d}"

    print(f"check.py PASSED ({len(tasks)} LODCO evaluations verified, max abs diff = {max_diff:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
