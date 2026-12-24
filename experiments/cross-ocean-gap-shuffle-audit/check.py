#!/usr/bin/env python3
"""Independent pure-Python stdlib checker for T-2578 (cross-ocean gap-shuffle audit).

Zero shared code with score.py; uses only Python standard library (csv, hashlib,
json, math, random, statistics) to verify all four SHA-256 digests, eligible coda
counts, cell/date counts, observed equal-date mean Spearman rho to < 1e-9, and
an independent 200-iteration stdlib gap-position shuffle null confirming
shuffle_mean within +/-0.02.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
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


def parse_f(s: str) -> float | None:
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
    order = sorted(range(n), key=lambda i: xs[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    rx, ry = avg_ranks(xs), avg_ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return (num / (dx * dy)) if (dx > 0.0 and dy > 0.0) else None


def read_cohort(key: str, path: Path):
    raw = []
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
                ct = (r.get("coda_type") or "").strip()
                nc_f = parse_f(r.get("nclicks") or "")
            elif key == "S782M":
                if (r.get("codacontam") or "").strip().lower() != "clean":
                    continue
                dt = (r.get("date") or "").strip()
                gk = dt
                ct = (r.get("codatype") or "").strip()
                nc_f = parse_f(r.get("nclicks") or "")
            elif key == "S01":
                dt = (r.get("Date") or "").strip().replace("/", "-")
                gk = dt
                ct = (r.get("CodaType") or "").strip()
                nc_f = parse_f(r.get("nClicks") or "")
            elif key == "S19A":
                foc = parse_f(r.get("Focal") or "")
                tag = (r.get("Tag") or "").strip()
                if foc != 1.0 or tag == "sw133b":
                    continue
                dt = tag[:-1]
                gk = tag
                ct = (r.get("guy_coda_type") or "").strip()
                nc_f = parse_f(r.get("nClicks") or "")
            else:
                raise ValueError(key)
            if nc_f is None:
                continue
            nc = int(round(nc_f))
            if nc < 4 or nc > 40 or abs(nc_f - nc) > 1e-6:
                continue
            m = nc - 1
            ct_up = ct.upper()
            if m > max_m or dt.upper() in BAD or ct_up in BAD or "NOISE" in ct_up:
                continue
            vals, logs = [], []
            ok = True
            for col in ici_cols[:m]:
                v = parse_f(r.get(col) or "")
                if v is None or v <= 0.005:
                    ok = False
                    break
                vals.append(v)
                logs.append(math.log(v))
            if not ok:
                continue
            mean_l = sum(logs) / m
            tempo = round(mean_l, 12)
            spread = round(math.sqrt(sum((x - mean_l) ** 2 for x in logs) / (m - 1)), 12)
            raw.append((dt, gk, ct, nc, tempo, spread, vals, logs))

    if key == "S19A":
        by_dn: dict[tuple[str, int], list[int]] = defaultdict(list)
        for i, rec in enumerate(raw):
            by_dn[(rec[0], rec[3])].append(i)
        keep = [True] * len(raw)
        for _, idxs in by_dn.items():
            tags = sorted({raw[i][1] for i in idxs})
            if len(tags) < 2:
                continue
            seen: list[list[float]] = []
            for tag in tags:
                t_idxs = [i for i in idxs if raw[i][1] == tag]
                if seen:
                    for i in t_idxs:
                        v = raw[i][6]
                        if any(all(abs(a - b) <= 0.002 for a, b in zip(v, sv)) for sv in seen):
                            keep[i] = False
                for i in t_idxs:
                    seen.append(raw[i][6])
        raw = [rec for i, rec in enumerate(raw) if keep[i]]

    by_ct: dict[str, list[float]] = defaultdict(list)
    for rec in raw:
        by_ct[rec[2]].append(rec[5])
    rclass = {ct: ("even" if statistics.median(v) < 0.25 else "uneven") for ct, v in by_ct.items()}
    return raw, rclass


def eval_subset(rows, n_shuf: int = 200, seed: int = 999) -> dict:
    cells: dict[tuple[str, str, str], list] = defaultdict(list)
    for rec in rows:
        cells[(rec[0], rec[1], rec[2])].append(rec)

    obs_by_date: dict[str, list[float]] = defaultdict(list)
    qual_cells = []
    n_codas = 0
    for (dt, gk, ct), recs in sorted(cells.items()):
        if len(recs) < 10:
            continue
        rho = spearman([r[4] for r in recs], [r[5] for r in recs])
        if rho is None:
            continue
        obs_by_date[dt].append(rho)
        qual_cells.append((dt, recs))
        n_codas += len(recs)

    obs_mean = sum(sum(v) / len(v) for v in obs_by_date.values()) / len(obs_by_date)

    rng = random.Random(seed)
    shuf_means = []
    for _ in range(n_shuf):
        s_by_date: dict[str, list[float]] = defaultdict(list)
        for dt, recs in qual_cells:
            by_nc: dict[int, list[list[float]]] = defaultdict(list)
            for r in recs:
                by_nc[r[3]].append(r[7])
            ts, ss = [], []
            for nc, log_rows in by_nc.items():
                m = nc - 1
                cols = [[row[j] for row in log_rows] for j in range(m)]
                for j in range(m):
                    rng.shuffle(cols[j])
                for i in range(len(log_rows)):
                    row_l = [cols[j][i] for j in range(m)]
                    ml = sum(row_l) / m
                    ts.append(round(ml, 12))
                    ss.append(round(math.sqrt(sum((x - ml) ** 2 for x in row_l) / (m - 1)), 12))
            rho = spearman(ts, ss)
            if rho is not None:
                s_by_date[dt].append(rho)
        shuf_means.append(sum(sum(v) / len(v) for v in s_by_date.values()) / len(s_by_date))

    return {
        "n_cells": len(qual_cells),
        "n_dates": len(obs_by_date),
        "n_codas": n_codas,
        "obs_mean_rho": obs_mean,
        "shuffle_mean": sum(shuf_means) / len(shuf_means),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    files = {
        "S02": args.data_dir / "pacific_coda_data.csv",
        "S782M": args.data_dir / "med.csv",
        "S01": args.data_dir / "DominicaCodas.csv",
        "S19A": args.data_dir / "S19A.csv",
    }
    if not files["S19A"].exists():
        files["S19A"] = args.data_dir / "dswp-2014-2016-retagged-maor-2025.csv"

    max_obs_diff = 0.0
    max_shuf_diff = 0.0
    for key, p in files.items():
        assert sha256(p) == EXPECTED_SHA256[key], f"{key} SHA-256 mismatch"
        rows, rclass = read_cohort(key, p)
        assert len(rows) == pri["cohorts"][key]["n_eligible_codas"], f"{key} eligible mismatch"
        for sub_name, sub_rows in [
            ("all", rows),
            ("even", [r for r in rows if rclass[r[2]] == "even"]),
            ("uneven", [r for r in rows if rclass[r[2]] == "uneven"]),
        ]:
            chk = eval_subset(sub_rows, n_shuf=200, seed=999)
            pr = pri["cohorts"][key][sub_name]
            assert chk["n_cells"] == pr["n_cells"], f"{key}.{sub_name} n_cells mismatch"
            assert chk["n_dates"] == pr["n_dates"], f"{key}.{sub_name} n_dates mismatch"
            assert chk["n_codas"] == pr["n_codas"], f"{key}.{sub_name} n_codas mismatch"
            od = abs(chk["obs_mean_rho"] - pr["obs_mean_rho"])
            sd = abs(chk["shuffle_mean"] - pr["shuffle_mean"])
            max_obs_diff = max(max_obs_diff, od)
            max_shuf_diff = max(max_shuf_diff, sd)
            assert od < 1e-9, f"{key}.{sub_name} obs diff {od} >= 1e-9"
            assert sd < 0.02, f"{key}.{sub_name} shuffle_mean diff {sd} >= 0.02"

    print(
        f"INDEPENDENT_CHECK PASS (max_obs_diff={max_obs_diff:.3e} < 1e-9, "
        f"max_shuf_diff={max_shuf_diff:.4f} < 0.02 across all 12 cohort/subset checks)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
