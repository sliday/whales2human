#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for T-2471 (interior coda deceleration across 5 cohorts).

Zero shared code with score.py; uses only Python stdlib to verify all five
SHA-256 digests, eligible counts, cell/date counts, and equal-date mean s_int
and d_term to < 1e-9.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
BAD = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def to_f(s: str) -> float | None:
    s = s.strip()
    if not s or s.upper() in BAD:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def strip0(s: str) -> str:
    s = s.strip()
    return s[:-2] if s.endswith(".0") else s


def slope01(ys: list[float]) -> float:
    k = len(ys)
    xs = [i / (k - 1) for i in range(k)]
    ym = sum(ys) / k
    num = sum((x - 0.5) * (y - ym) for x, y in zip(xs, ys))
    den = sum((x - 0.5) ** 2 for x in xs)
    return num / den


def read_cohort(key: str, path: Path):
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        assert rd.fieldnames is not None
        ici_cols = sorted(
            [c for c in rd.fieldnames if c.startswith("ICI") and c[3:].isdigit()],
            key=lambda c: int(c[3:]),
        )
        max_m = len(ici_cols)
        for r in rd:
            if key == "S02":
                dt = (r.get("date") or "").strip()
                gk = dt
                ct = strip0(r.get("coda_type") or "")
                nc_f = to_f(r.get("nclicks") or "")
            elif key == "S03":
                dt = strip0(r.get("date") or "")
                gk = dt
                vals_all = [to_f(r.get(c) or "") for c in ici_cols]
                m_cnt = sum(1 for v in vals_all if v is not None)
                nc_f = float(m_cnt + 1)
                ct = str(m_cnt + 1)
            elif key == "S782M":
                if (r.get("codacontam") or "").strip().lower() != "clean":
                    continue
                dt = (r.get("date") or "").strip()
                gk = dt
                ct = strip0(r.get("codatype") or "")
                nc_f = to_f(r.get("nclicks") or "")
            elif key == "S01":
                dt = (r.get("Date") or "").strip().replace("/", "-")
                gk = dt
                ct = (r.get("CodaType") or "").strip()
                nc_f = to_f(r.get("nClicks") or "")
            elif key == "S19A":
                foc = to_f(r.get("Focal") or "")
                tag = (r.get("Tag") or "").strip()
                if foc != 1.0 or tag == "sw133b":
                    continue
                dt = tag[:-1]
                gk = tag
                ct = (r.get("guy_coda_type") or "").strip()
                nc_f = to_f(r.get("nClicks") or "")
            else:
                raise ValueError(key)

            if nc_f is None:
                continue
            nc = int(round(nc_f))
            if nc < 5 or nc > 40 or abs(nc_f - nc) > 1e-6:
                continue
            m = nc - 1
            ct_up = ct.upper()
            if m > max_m or dt.upper() in BAD or ct_up in BAD or "NOISE" in ct_up:
                continue
            logs = []
            ok = True
            for c in ici_cols[:m]:
                v = to_f(r.get(c) or "")
                if v is None or v <= 0.005:
                    ok = False
                    break
                logs.append(math.log(v))
            if not ok:
                continue
            mean_l = sum(logs) / m
            sd = math.sqrt(sum((x - mean_l) ** 2 for x in logs) / (m - 1))
            s_int = slope01(logs[:-1])
            d_term = logs[-1] - (sum(logs[:-1]) / (m - 1))
            rows.append((dt, gk, ct, sd, s_int, d_term))

    if key == "S03":
        even_rows = [x for x in rows if x[3] < 0.25]
    else:
        by_ct: dict[str, list[float]] = defaultdict(list)
        for x in rows:
            by_ct[x[2]].append(x[3])
        is_even = {ct: statistics.median(v) < 0.25 for ct, v in by_ct.items()}
        even_rows = [x for x in rows if is_even[x[2]]]
    return rows, even_rows


def agg(rows):
    cells_si: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    cells_dt: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for dt, gk, ct, _, si, dtm in rows:
        cells_si[(dt, gk, ct)].append(si)
        cells_dt[(dt, gk, ct)].append(dtm)
    by_d_si: dict[str, list[float]] = defaultdict(list)
    by_d_dt: dict[str, list[float]] = defaultdict(list)
    for (dt, gk, ct), vals in cells_si.items():
        by_d_si[dt].append(sum(vals) / len(vals))
        by_d_dt[dt].append(sum(cells_dt[(dt, gk, ct)]) / len(vals))
    d_si = [sum(v) / len(v) for v in by_d_si.values()]
    d_dt = [sum(v) / len(v) for v in by_d_dt.values()]
    return {
        "n_codas": len(rows),
        "n_cells": len(cells_si),
        "n_dates": len(d_si),
        "s_int": sum(d_si) / len(d_si),
        "d_term": sum(d_dt) / len(d_dt),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    files = {
        "S02": args.data_dir / "pacific_coda_data.csv",
        "S03": args.data_dir / "s03_galapagos_2023.csv",
        "S782M": args.data_dir / "med.csv",
        "S01": args.data_dir / "DominicaCodas.csv",
        "S19A": args.data_dir / "S19A.csv",
    }
    if not files["S03"].exists():
        files["S03"] = args.data_dir / "codasp.galapagos.20260423.csv"
    if not files["S19A"].exists():
        files["S19A"] = args.data_dir / "dswp-2014-2016-retagged-maor-2025.csv"

    max_diff = 0.0
    for key, p in files.items():
        assert sha256(p) == EXPECTED[key], f"{key} SHA-256 mismatch"
        all_r, even_r = read_cohort(key, p)
        for sub, subset_r in [("even", even_r), ("all", all_r)]:
            c = agg(subset_r)
            pr = pri[key][sub]
            assert c["n_codas"] == pr["n_codas"], f"{key}.{sub} n_codas mismatch"
            assert c["n_cells"] == pr["n_cells"], f"{key}.{sub} n_cells mismatch"
            assert c["n_dates"] == pr["n_dates"], f"{key}.{sub} n_dates mismatch"
            for m in ("s_int", "d_term"):
                diff = abs(c[m] - pr[m]["mean"])
                max_diff = max(max_diff, diff)
                assert diff < 1e-9, f"{key}.{sub}.{m} diff {diff} >= 1e-9"

    print(f"INDEPENDENT_CHECK PASS (max_abs_diff={max_diff:.3e} < 1e-9 across all 5 cohorts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
