#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for T-2459.

Zero shared code with score.py; uses only Python standard library (csv, hashlib,
json, math, statistics) to independently recompute SHA-256 digests, eligible
coda counts, cell counts, date counts, and equal-date mean Spearman rho for all
four cohorts (S02, S01, S782M, S19A).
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

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

BAD_STRINGS = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}


def digest_sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def avg_ranks(xs: list[float]) -> list[float]:
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def spearman_rho(xs: list[float], ys: list[float]) -> float | None:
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


def parse_float(s: str) -> float | None:
    s = s.strip()
    if not s or s.upper() in BAD_STRINGS:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def read_cohort_rows(key: str, path: Path) -> list[tuple[str, str, str, float, float]]:
    out = []
    raw_with_icis = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames is not None
        ici_cols = sorted(
            [c for c in reader.fieldnames if c.startswith("ICI") and c[3:].isdigit()],
            key=lambda c: int(c[3:]),
        )
        max_m = len(ici_cols)

        for row in reader:
            if key == "S02":
                dt = (row.get("date") or "").strip()
                gk = dt
                ct = (row.get("coda_type") or "").strip()
                nc_f = parse_float(row.get("nclicks") or "")
            elif key == "S01":
                dt = (row.get("Date") or "").strip().replace("/", "-")
                gk = dt
                ct = (row.get("CodaType") or "").strip()
                nc_f = parse_float(row.get("nClicks") or "")
            elif key == "S782M":
                if (row.get("codacontam") or "").strip().lower() != "clean":
                    continue
                dt = (row.get("date") or "").strip()
                gk = dt
                ct = (row.get("codatype") or "").strip()
                nc_f = parse_float(row.get("nclicks") or "")
            elif key == "S19A":
                foc = parse_float(row.get("Focal") or "")
                tag = (row.get("Tag") or "").strip()
                if foc != 1.0 or tag == "sw133b":
                    continue
                dt = tag[:-1]
                gk = tag
                ct = (row.get("guy_coda_type") or "").strip()
                nc_f = parse_float(row.get("nClicks") or "")
            else:
                raise ValueError(key)

            if nc_f is None:
                continue
            nc = int(round(nc_f))
            if nc < 4 or nc > 40 or abs(nc_f - nc) > 1e-6:
                continue
            m = nc - 1
            if m > max_m:
                continue
            ct_up = ct.upper()
            if ct_up in BAD_STRINGS or "NOISE" in ct_up or dt.upper() in BAD_STRINGS:
                continue

            vals = []
            logs = []
            ok = True
            for col in ici_cols[:m]:
                v = parse_float(row.get(col) or "")
                if v is None or v <= 0.005:
                    ok = False
                    break
                vals.append(v)
                logs.append(math.log(v))
            if not ok:
                continue

            tempo = round(sum(logs) / m, 12)
            spread = round(math.sqrt(sum((x - (sum(logs) / m)) ** 2 for x in logs) / (m - 1)), 12)
            if key == "S19A":
                raw_with_icis.append((dt, gk, ct, nc, tempo, spread, vals))
            else:
                out.append((dt, gk, ct, tempo, spread))

    if key == "S19A":
        # Deduplicate shared Focal==1 codas across tags on the same date (<= 2 ms on all ICIs)
        by_dn: dict[tuple[str, int], list[int]] = defaultdict(list)
        for idx, rec in enumerate(raw_with_icis):
            by_dn[(rec[0], rec[3])].append(idx)
        keep = [True] * len(raw_with_icis)
        for (_, _), idxs in by_dn.items():
            tags = sorted({raw_with_icis[i][1] for i in idxs})
            if len(tags) < 2:
                continue
            seen: list[list[float]] = []
            for tag in tags:
                tag_idxs = [i for i in idxs if raw_with_icis[i][1] == tag]
                if seen:
                    for i in tag_idxs:
                        v = raw_with_icis[i][6]
                        if any(all(abs(a - b) <= 0.002 for a, b in zip(v, sv)) for sv in seen):
                            keep[i] = False
                for i in tag_idxs:
                    seen.append(raw_with_icis[i][6])
        for i, rec in enumerate(raw_with_icis):
            if keep[i]:
                out.append((rec[0], rec[1], rec[2], rec[4], rec[5]))
    return out


def compute_summary(rows: list[tuple[str, str, str, float, float]]) -> dict:
    by_type: dict[str, list[float]] = defaultdict(list)
    for _, _, ct, _, sp in rows:
        by_type[ct].append(sp)
    rhythm_class = {
        ct: ("even" if statistics.median(sps) < 0.25 else "uneven")
        for ct, sps in by_type.items()
    }

    cells_raw: dict[tuple[str, str, str], list[tuple[float, float]]] = defaultdict(list)
    for dt, gk, ct, tp, sp in rows:
        cells_raw[(dt, gk, ct)].append((tp, sp))

    by_subset: dict[str, dict[str, list[float]]] = {
        "all": defaultdict(list),
        "even": defaultdict(list),
        "uneven": defaultdict(list),
    }
    cell_counts = {"all": 0, "even": 0, "uneven": 0}
    coda_counts = {"all": 0, "even": 0, "uneven": 0}

    for (dt, gk, ct), pairs in cells_raw.items():
        if len(pairs) < 10:
            continue
        xs = [p[0] for p in pairs]
        ys = [p[1] for p in pairs]
        rho = spearman_rho(xs, ys)
        if rho is None:
            continue
        cls = rhythm_class[ct]
        for sub in ("all", cls):
            by_subset[sub][dt].append(rho)
            cell_counts[sub] += 1
            coda_counts[sub] += len(pairs)

    res = {}
    for sub in ("all", "even", "uneven"):
        date_means = [sum(v) / len(v) for v in by_subset[sub].values()]
        res[sub] = {
            "n_cells": cell_counts[sub],
            "n_dates": len(date_means),
            "n_codas": coda_counts[sub],
            "mean_rho": (sum(date_means) / len(date_means)) if date_means else None,
        }
    return {"n_eligible_codas": len(rows), "sd": res}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    primary = json.loads(args.primary_json.read_text(encoding="utf-8"))
    files = {
        "S02": args.data_dir / "pacific_coda_data.csv",
        "S01": args.data_dir / "DominicaCodas.csv",
        "S782M": args.data_dir / "med.csv",
        "S19A": args.data_dir / "S19A.csv",
    }
    if not files["S19A"].exists():
        files["S19A"] = args.data_dir / "dswp-2014-2016-retagged-maor-2025.csv"

    max_diff = 0.0
    for key, path in files.items():
        d = digest_sha256(path)
        assert d == EXPECTED_SHA256[key], f"Hash mismatch for {key}: {d}"
        rows = read_cohort_rows(key, path)
        chk = compute_summary(rows)
        pri = primary["cohorts"][key]
        assert chk["n_eligible_codas"] == pri["n_eligible_codas"], (
            f"{key} eligible codas mismatch: {chk['n_eligible_codas']} vs {pri['n_eligible_codas']}"
        )
        for sub in ("all", "even", "uneven"):
            c = chk["sd"][sub]
            p = pri["sd"][sub]
            assert c["n_cells"] == p["n_cells"], f"{key}.{sub} n_cells mismatch"
            assert c["n_dates"] == p["n_dates"], f"{key}.{sub} n_dates mismatch"
            assert c["n_codas"] == p["n_codas"], f"{key}.{sub} n_codas mismatch"
            if c["mean_rho"] is not None:
                diff = abs(c["mean_rho"] - p["mean_rho"])
                max_diff = max(max_diff, diff)
                assert diff < 1e-9, f"{key}.{sub} mean_rho diff {diff} >= 1e-9"

    print(f"INDEPENDENT_CHECK PASS (max_abs_diff={max_diff:.3e} < 1e-9 across all 4 cohorts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
