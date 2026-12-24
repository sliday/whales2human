#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for T-2462 (S03 out-of-decade transfer).

Zero shared code with score.py; uses only Python stdlib to verify both SHA-256
digests, S02-GAL templates, eligible counts, cell/date counts, and equal-date
mean Spearman rho to < 1e-9.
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

EXPECTED = {
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
BAD = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def to_float(s: str) -> float | None:
    s = s.strip()
    if not s or s.upper() in BAD:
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


def clean_str_int(s: str) -> str:
    s = s.strip()
    return s[:-2] if s.endswith(".0") else s


def build_s02_gal(path: Path):
    z_accum: dict[tuple[int, str], list[list[float]]] = defaultdict(list)
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        assert rd.fieldnames is not None
        ici_cols = sorted(
            [c for c in rd.fieldnames if c.startswith("ICI") and c[3:].isdigit()],
            key=lambda c: int(c[3:]),
        )
        for row in rd:
            if (row.get("loc") or "").strip() != "GAL":
                continue
            dt = (row.get("date") or "").strip()
            if dt.upper() in BAD:
                continue
            nc_f = to_float(row.get("nclicks") or "")
            if nc_f is None:
                continue
            nc = int(round(nc_f))
            if nc < 4 or nc > 40 or abs(nc_f - nc) > 1e-6 or nc - 1 > len(ici_cols):
                continue
            m = nc - 1
            logs = []
            ok = True
            for c in ici_cols[:m]:
                v = to_float(row.get(c) or "")
                if v is None or v <= 0.005:
                    ok = False
                    break
                logs.append(math.log(v))
            if not ok:
                continue
            mean_l = sum(logs) / m
            tempo = round(mean_l, 12)
            spread = round(math.sqrt(sum((x - mean_l) ** 2 for x in logs) / (m - 1)), 12)
            ct = clean_str_int(row.get("coda_type") or "")
            rows.append((dt, nc, ct, tempo, spread))
            if ct.upper() not in BAD:
                z_accum[(nc, ct)].append([x - mean_l for x in logs])

    templates: dict[int, dict[str, list[float]]] = defaultdict(dict)
    for (nc, ct), vecs in sorted(z_accum.items()):
        if len(vecs) >= 10:
            m = nc - 1
            templates[nc][ct] = [sum(v[k] for v in vecs) / len(vecs) for k in range(m)]
    return rows, templates


def nearest_tmpl(z: list[float], nc: int, templates: dict[int, dict[str, list[float]]]) -> str:
    cands = templates.get(nc)
    if not cands:
        return ""
    best_ct = ""
    best_d = float("inf")
    for ct in sorted(cands.keys()):
        tmpl = cands[ct]
        d = sum((a - b) ** 2 for a, b in zip(z, tmpl))
        if d < best_d:
            best_d = d
            best_ct = ct
    return best_ct


def read_s03(path: Path, templates: dict[int, dict[str, list[float]]]):
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        assert rd.fieldnames is not None
        ici_cols = sorted(
            [c for c in rd.fieldnames if c.startswith("ICI") and c[3:].isdigit()],
            key=lambda c: int(c[3:]),
        )
        for row in rd:
            dt = clean_str_int(row.get("date") or "")
            if dt.upper() in BAD:
                continue
            vals_all = [to_float(row.get(c) or "") for c in ici_cols]
            m = sum(1 for v in vals_all if v is not None)
            nc = m + 1
            if nc < 4 or nc > 40:
                continue
            vals = vals_all[:m]
            if any(v is None or v <= 0.005 for v in vals):
                continue
            logs = [math.log(v) for v in vals]  # type: ignore[arg-type]
            mean_l = sum(logs) / m
            tempo = round(mean_l, 12)
            spread = round(math.sqrt(sum((x - mean_l) ** 2 for x in logs) / (m - 1)), 12)
            z = [x - mean_l for x in logs]
            assigned = nearest_tmpl(z, nc, templates)
            rows.append((dt, nc, assigned, tempo, spread))
    return rows


def summarize(rows, key_fn, min_n: int):
    cells: dict[tuple, list[tuple[float, float]]] = defaultdict(list)
    for r in rows:
        k = key_fn(r)
        if k is None:
            continue
        cells[k].append((r[-2], r[-1]))
    by_date: dict[str, list[float]] = defaultdict(list)
    n_cells = 0
    n_codas = 0
    for k, pairs in cells.items():
        if len(pairs) < min_n:
            continue
        rho = spearman([p[0] for p in pairs], [p[1] for p in pairs])
        if rho is None:
            continue
        by_date[k[0]].append(rho)
        n_cells += 1
        n_codas += len(pairs)
    dmeans = [sum(v) / len(v) for v in by_date.values()]
    return {
        "n_cells": n_cells,
        "n_dates": len(dmeans),
        "n_codas": n_codas,
        "mean_rho": (sum(dmeans) / len(dmeans)) if dmeans else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    p03 = args.data_dir / "s03_galapagos_2023.csv"
    if not p03.exists():
        p03 = args.data_dir / "codasp.galapagos.20260423.csv"
    p02 = args.data_dir / "pacific_coda_data.csv"

    assert sha256(p03) == EXPECTED["S03"], "S03 SHA-256 mismatch"
    assert sha256(p02) == EXPECTED["S02"], "S02 SHA-256 mismatch"

    s02_rows, templates = build_s02_gal(p02)
    s03_rows = read_s03(p03, templates)

    assert len(s02_rows) == pri["counts"]["s02_gal_eligible"]
    assert len(s03_rows) == pri["counts"]["s03_eligible"]

    checks = [
        ("s03_primary_nclicks_ge8_sd", summarize(s03_rows, lambda r: (r[0], r[1]), 8)),
        ("s03_secondary_template_ge8_sd", summarize(s03_rows, lambda r: (r[0], r[2]) if r[2] else None, 8)),
        ("s03_secondary_template_ge5_sd", summarize(s03_rows, lambda r: (r[0], r[2]) if r[2] else None, 5)),
        ("s02_gal_ref_nclicks_ge8_sd", summarize(s02_rows, lambda r: (r[0], r[1]), 8)),
    ]

    max_diff = 0.0
    for name, c in checks:
        p = pri[name]
        assert c["n_cells"] == p["n_cells"], f"{name} n_cells mismatch"
        assert c["n_dates"] == p["n_dates"], f"{name} n_dates mismatch"
        assert c["n_codas"] == p["n_codas"], f"{name} n_codas mismatch"
        if c["mean_rho"] is not None:
            diff = abs(c["mean_rho"] - p["mean_rho"])
            max_diff = max(max_diff, diff)
            assert diff < 1e-9, f"{name} mean_rho diff {diff} >= 1e-9"

    print(f"INDEPENDENT_CHECK PASS (max_abs_diff={max_diff:.3e} < 1e-9 across all 4 checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
