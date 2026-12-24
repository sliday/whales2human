#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for T-2466 (S03 spectral-tempo coupling).

Zero shared code with score.py; uses only Python stdlib to verify the SHA-256
digest, eligible count, cell/date counts, and equal-date mean Spearman rho to < 1e-9.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA256 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def parse_f(s: str) -> float | None:
    s = s.strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def avg_ranks(xs: list[float]) -> list[float]:
    n = len(xs)
    idx = sorted(range(n), key=lambda i: xs[i])
    r = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[idx[j + 1]] == xs[idx[i]]:
            j += 1
        val = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            r[idx[k]] = val
        i = j + 1
    return r


def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    rx = avg_ranks(xs)
    ry = avg_ranks(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0.0 or dy == 0.0:
        return None
    return num / (dx * dy)


def eval_rows(rows, key_fn, x_fn, y_fn, min_n: int):
    cells: dict[tuple, list[tuple[float, float]]] = defaultdict(list)
    for r in rows:
        k = key_fn(r)
        xv = x_fn(r)
        yv = y_fn(r)
        if k is None or xv is None or yv is None:
            continue
        cells[k].append((xv, yv))
    by_date: dict[str, list[float]] = defaultdict(list)
    nc, ncod = 0, 0
    for k, pairs in cells.items():
        if len(pairs) < min_n:
            continue
        rho = spearman([p[0] for p in pairs], [p[1] for p in pairs])
        if rho is None:
            continue
        by_date[k[0]].append(rho)
        nc += 1
        ncod += len(pairs)
    dmeans = [sum(v) / len(v) for v in by_date.values()]
    return {
        "n_cells": nc,
        "n_dates": len(dmeans),
        "n_codas": ncod,
        "mean_rho": (sum(dmeans) / len(dmeans)) if dmeans else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    p = args.data_dir / "s03_galapagos_2023.csv"
    if not p.exists():
        p = args.data_dir / "codasp.galapagos.20260423.csv"
    assert sha256(p) == EXPECTED_SHA256, "S03 SHA-256 mismatch"

    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        assert rd.fieldnames is not None
        ici_cols = sorted(
            [c for c in rd.fieldnames if c.startswith("ICI") and c[3:].isdigit()],
            key=lambda c: int(c[3:]),
        )
        for r in rd:
            dt = (r.get("date") or "").strip()
            if dt.endswith(".0"):
                dt = dt[:-2]
            pk1 = parse_f(r.get("mean_pk1") or "")
            pk2 = parse_f(r.get("mean_pk2") or "")
            mism = parse_f(r.get("mismatchpct") or "")
            if not dt or pk1 is None or mism is None:
                continue
            all_i = [parse_f(r.get(c) or "") for c in ici_cols]
            m = sum(1 for v in all_i if v is not None)
            nc = m + 1
            if nc < 3 or nc > 40:
                continue
            vals = all_i[:m]
            if any(v is None or v <= 0.005 for v in vals):
                continue
            tempo = round(sum(math.log(v) for v in vals) / m, 12)  # type: ignore[arg-type]
            rows.append((dt, nc, (r.get("autovbycoda") or "").strip(), tempo, round(pk1, 12), round(pk2, 12) if pk2 is not None else None, round(mism, 12)))

    assert len(rows) == pri["n_eligible_codas"]
    checks = [
        ("primary_pk1_vs_tempo_ge8", eval_rows(rows, lambda r: (r[0], r[1]), lambda r: r[3], lambda r: r[4], 8)),
        ("primary_mism_vs_tempo_ge8", eval_rows(rows, lambda r: (r[0], r[1]), lambda r: r[3], lambda r: r[6], 8)),
        ("sens_pk1_vs_tempo_ge5", eval_rows(rows, lambda r: (r[0], r[1]), lambda r: r[3], lambda r: r[4], 5)),
        ("sens_mism_vs_tempo_ge5", eval_rows(rows, lambda r: (r[0], r[1]), lambda r: r[3], lambda r: r[6], 5)),
        ("guard_pk2_vs_tempo_ge5", eval_rows(rows, lambda r: (r[0], r[1]), lambda r: r[3], lambda r: r[5], 5)),
        ("guard_pk1_vs_nclicks_by_date_ge10", eval_rows(rows, lambda r: (r[0],), lambda r: float(r[1]), lambda r: r[4], 10)),
    ]

    max_diff = 0.0
    for name, c in checks:
        p_res = pri[name]
        assert c["n_cells"] == p_res["n_cells"], f"{name} n_cells mismatch"
        assert c["n_dates"] == p_res["n_dates"], f"{name} n_dates mismatch"
        assert c["n_codas"] == p_res["n_codas"], f"{name} n_codas mismatch"
        diff = abs(c["mean_rho"] - p_res["mean_rho"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, f"{name} diff {diff} >= 1e-9"

    print(f"INDEPENDENT_CHECK PASS (max_abs_diff={max_diff:.3e} < 1e-9 across all 6 checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
