#!/usr/bin/env python3
"""Residual-profile surrogate test of coda tempo-rhythm coupling (S02, S782M, S01, S19A).

Implements experiments/residual-profile-tempo-coupling/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = {
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("med.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S19A": ("S19A.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}

NOISE_TYPES = {"", "NOISE", "*NOISE*", "#N/A", "NA", "NAN"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_date(raw: str, fmt: str) -> str | None:
    s = (raw or "").strip()
    if not s:
        return None
    if fmt == "ymd":
        parts = s.split("-")
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    if fmt == "mdy":
        parts = s.split("/")
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            m, d, y = int(parts[0]), int(parts[1]), int(parts[2])
            if y < 100:
                y += 2000 if y < 70 else 1900
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    if fmt == "dmy":
        sep = "-" if "-" in s else "/"
        parts = s.split(sep)
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            if len(parts[0]) == 4:
                y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
            else:
                a, b, y = int(parts[0]), int(parts[1]), int(parts[2])
                if y < 100:
                    y += 2000 if y < 70 else 1900
                if b > 12 and a <= 12:
                    m, d = a, b
                else:
                    d, m = a, b
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    return None


def parse_ici_list(row: dict[str, str], m: int, prefix: str) -> list[float] | None:
    vals: list[float] = []
    for k in range(1, m + 1):
        raw = row.get(f"{prefix}{k}", "")
        if raw is None:
            return None
        s = raw.strip()
        if not s:
            return None
        try:
            v = float(s)
        except ValueError:
            return None
        if not math.isfinite(v) or v <= 0.0:
            return None
        vals.append(v)
    return vals


def is_valid_ctype(raw: str) -> str | None:
    s = (raw or "").strip()
    if s.upper() in NOISE_TYPES or "NOISE" in s.upper():
        return None
    return s


def load_catalogues(data_dir: Path) -> dict[str, list[dict]]:
    paths = {}
    for key, (fname, expected) in EXPECTED_SHA256.items():
        p = data_dir / fname
        if not p.exists():
            raise FileNotFoundError(f"Missing {key} file: {p}")
        got = sha256_file(p)
        if got != expected:
            raise ValueError(f"SHA-256 mismatch for {key}: got {got}, expected {expected}")
        paths[key] = p

    out: dict[str, list[dict]] = {"S02": [], "S782M": [], "S01": [], "S19A": []}

    # S02: pacific_coda_data.csv
    with paths["S02"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = norm_date(row.get("date", ""), "ymd")
            ct = is_valid_ctype(row.get("coda_type", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(row.get("nclicks", "")))
            except ValueError:
                continue
            if nc < 4:
                continue
            icis = parse_ici_list(row, nc - 1, "ICI")
            if icis is None:
                continue
            grp = (row.get("clan_name", "") or "").strip() or dt
            out["S02"].append({"date": dt, "group": grp, "ctype": ct, "icis": icis})

    # S782M: med.csv
    with paths["S782M"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = norm_date(row.get("date", ""), "mdy")
            ct = is_valid_ctype(row.get("codatype", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(row.get("nclicks", "")))
            except ValueError:
                continue
            if nc < 4:
                continue
            icis = parse_ici_list(row, nc - 1, "ICI")
            if icis is None:
                continue
            contam = (row.get("codacontam", "") or "").strip().lower()
            out["S782M"].append({"date": dt, "group": dt, "ctype": ct, "icis": icis, "clean": contam == "clean"})

    # S01: DominicaCodas.csv (also build codaNUM2018 -> date map for S19A)
    coda_num_to_date: dict[str, str] = {}
    with paths["S01"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = norm_date(row.get("Date", ""), "dmy")
            cnum = (row.get("codaNUM2018", "") or "").strip()
            if dt and cnum:
                coda_num_to_date[cnum] = dt
            ct = is_valid_ctype(row.get("CodaType", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(row.get("nClicks", "")))
            except ValueError:
                continue
            if nc < 4:
                continue
            icis = parse_ici_list(row, nc - 1, "ICI")
            if icis is None:
                continue
            grp = (row.get("Unit", "") or "").strip() or dt
            out["S01"].append({"date": dt, "group": grp, "ctype": ct, "icis": icis})

    # S19A: S19A.csv (Focal in ('1', '1.0'), modal tag date from S01, cross-tag dedup <= 0.002 s)
    s19a_raw = []
    tag_date_counts: dict[str, Counter] = defaultdict(Counter)
    with paths["S19A"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            focal = (row.get("Focal", "") or "").strip()
            if focal not in ("1", "1.0"):
                continue
            tag = (row.get("Tag", "") or "").strip()
            cnum = (row.get("codaNUM2018", "") or "").strip()
            if tag and cnum in coda_num_to_date:
                tag_date_counts[tag][coda_num_to_date[cnum]] += 1
            ct = is_valid_ctype(row.get("guy_coda_type", ""))
            if not tag or not ct:
                continue
            # Count consecutive positive ICIs
            icis = []
            for k in range(1, 41):
                raw_v = row.get(f"ICI{k}", "")
                if raw_v is None or raw_v.strip() == "":
                    break
                try:
                    v = float(raw_v.strip())
                except ValueError:
                    break
                if not math.isfinite(v) or v <= 0.0:
                    break
                icis.append(v)
            if len(icis) < 3:
                continue
            s19a_raw.append({"tag": tag, "ctype": ct, "icis": icis})

    tag_modal_date = {
        tag: cnt.most_common(1)[0][0]
        for tag, cnt in tag_date_counts.items()
        if cnt
    }
    # Cross-tag deduplication within (date, m) at max|ICI_a - ICI_b| <= 0.002 s
    # Keep lexicographically first tag.
    s19a_dated = []
    for rec in s19a_raw:
        dt = tag_modal_date.get(rec["tag"])
        if not dt:
            continue
        s19a_dated.append({
            "date": dt,
            "group": rec["tag"],
            "ctype": rec["ctype"],
            "icis": rec["icis"],
            "m": len(rec["icis"]),
        })
    # Sort deterministically by (date, m, group) so lexicographically first tag is kept
    s19a_dated.sort(key=lambda r: (r["date"], r["m"], r["group"]))
    kept_by_dm: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for rec in s19a_dated:
        key = (rec["date"], rec["m"])
        prevs = kept_by_dm[key]
        is_dup = False
        for prev in prevs:
            if prev["group"] == rec["group"]:
                continue
            if max(abs(a - b) for a, b in zip(prev["icis"], rec["icis"])) <= 0.002:
                is_dup = True
                break
        if not is_dup:
            prevs.append(rec)
            out["S19A"].append({
                "date": rec["date"],
                "group": rec["group"],
                "ctype": rec["ctype"],
                "icis": rec["icis"],
            })

    return out


def rankdata_average(x: np.ndarray) -> np.ndarray:
    xr = np.round(x, 12)
    order = np.argsort(xr, kind="mergesort")
    ranks = np.empty(len(xr), dtype=np.float64)
    sx = xr[order]
    n = len(xr)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and sx[j + 1] == sx[i]:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        ranks[order[i : j + 1]] = avg_rank
        i = j + 1
    return ranks


def spearman_corr(x: np.ndarray, y: np.ndarray) -> float | None:
    rx = rankdata_average(x)
    ry = rankdata_average(y)
    dx = rx - rx.mean()
    dy = ry - ry.mean()
    denom = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    if denom == 0.0:
        return None
    return float(np.dot(dx, dy) / denom)


def shape_spread(log_icis: np.ndarray, metric: str) -> float:
    if metric == "sd_ddof1":
        return float(np.std(log_icis, ddof=1))
    if metric == "sd_ddof0":
        return float(np.std(log_icis, ddof=0))
    if metric == "iqr":
        q25, q75 = np.quantile(log_icis, [0.25, 0.75], method="linear")
        return float(q75 - q25)
    raise ValueError(f"Unknown metric: {metric}")


def classify_ctypes(records: list[dict]) -> dict[str, str]:
    by_ct: dict[str, list[float]] = defaultdict(list)
    for r in records:
        L = np.log(np.asarray(r["icis"], dtype=np.float64))
        by_ct[r["ctype"]].append(float(np.std(L, ddof=1)))
    classes = {}
    for ct, vals in by_ct.items():
        med = float(np.median(vals))
        classes[ct] = "even" if med < 0.25 else "uneven"
    return classes


def sign_flip_pvalue(date_vals: np.ndarray, rng: np.random.Generator, n_flips: int = 10000) -> float:
    d = len(date_vals)
    if d == 0:
        return 1.0
    obs = abs(float(date_vals.mean()))
    if d <= 16:
        # Exact 2^d sign flips
        count = 0
        total = 1 << d
        for mask in range(total):
            s = 0.0
            for idx in range(d):
                s += date_vals[idx] if ((mask >> idx) & 1) else -date_vals[idx]
            if abs(s / d) >= obs - 1e-15:
                count += 1
        return count / total
    signs = rng.choice([-1.0, 1.0], size=(n_flips, d))
    means = np.abs(signs @ date_vals) / d
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_flips + 1))


def bootstrap_ci(date_vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    d = len(date_vals)
    if d == 0:
        return (math.nan, math.nan)
    idx = rng.integers(0, d, size=(n_boot, d))
    means = date_vals[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975], method="linear")
    return (float(lo), float(hi))


def evaluate_cohort(
    records: list[dict],
    ctype_class: dict[str, str],
    target_class: str,
    metric: str = "sd_ddof1",
    min_ici_guard: float | None = None,
    exclude_ctypes: set[str] | None = None,
    n_perm: int = 1000,
    seed: int = 20261224,
) -> dict:
    # Group into (date, group, ctype, m) cells
    cells_raw: dict[tuple[str, str, str, int], list[dict]] = defaultdict(list)
    for r in records:
        if ctype_class.get(r["ctype"]) != target_class:
            continue
        if exclude_ctypes and r["ctype"] in exclude_ctypes:
            continue
        if min_ici_guard is not None and min(r["icis"]) <= min_ici_guard:
            continue
        key = (r["date"], r["group"], r["ctype"], len(r["icis"]))
        cells_raw[key].append(r)

    # Filter n >= 10 and precompute ranked T and ranked S per cell
    cells = []
    for key in sorted(cells_raw.keys()):
        recs = cells_raw[key]
        if len(recs) < 10:
            continue
        T = np.empty(len(recs), dtype=np.float64)
        S = np.empty(len(recs), dtype=np.float64)
        for i, rec in enumerate(recs):
            L = np.log(np.asarray(rec["icis"], dtype=np.float64))
            T[i] = float(L.mean())
            S[i] = shape_spread(L, metric)
        rT = rankdata_average(T)
        rS = rankdata_average(S)
        dT = rT - rT.mean()
        dS = rS - rS.mean()
        nT = math.sqrt(float(np.dot(dT, dT)))
        nS = math.sqrt(float(np.dot(dS, dS)))
        if nT == 0.0 or nS == 0.0:
            continue
        uT = dT / nT
        uS = dS / nS
        obs_rho = float(np.dot(uT, uS))
        cells.append({
            "date": key[0],
            "group": key[1],
            "ctype": key[2],
            "m": key[3],
            "n": len(recs),
            "uT": uT,
            "uS": uS,
            "obs_rho": obs_rho,
        })

    if not cells:
        return {
            "n_codas": 0,
            "n_cells": 0,
            "n_dates": 0,
            "obs_mean_rho": math.nan,
            "null_mean": math.nan,
            "null_sd": math.nan,
            "delta_rho": math.nan,
            "p_perm": 1.0,
            "p_date": 1.0,
            "ci_lo": math.nan,
            "ci_hi": math.nan,
        }

    # Equal-date aggregation
    date_to_cells: dict[str, list[int]] = defaultdict(list)
    for idx, c in enumerate(cells):
        date_to_cells[c["date"]].append(idx)
    dates = sorted(date_to_cells.keys())
    n_dates = len(dates)
    cell_weights = np.empty(len(cells), dtype=np.float64)
    date_obs = np.empty(n_dates, dtype=np.float64)
    for d_idx, dt in enumerate(dates):
        c_idxs = date_to_cells[dt]
        w = 1.0 / (n_dates * len(c_idxs))
        s = 0.0
        for ci in c_idxs:
            cell_weights[ci] = w
            s += cells[ci]["obs_rho"]
        date_obs[d_idx] = s / len(c_idxs)

    obs_mean_rho = float(date_obs.mean())

    # Residual-profile permutation null: permute uS against uT inside each cell
    rng = np.random.default_rng(seed)
    null_means = np.zeros(n_perm, dtype=np.float64)
    for ci, c in enumerate(cells):
        uT = c["uT"]
        uS = c["uS"]
        n = c["n"]
        w = cell_weights[ci]
        # Vectorized permutation across n_perm draws
        # Generate n_perm random permutations of indices 0..n-1
        perm_vals = np.empty(n_perm, dtype=np.float64)
        for k in range(n_perm):
            perm_vals[k] = float(np.dot(uT, rng.permutation(uS)))
        null_means += w * perm_vals

    null_mean = float(null_means.mean())
    null_sd = float(null_means.std(ddof=1)) if n_perm > 1 else 0.0
    delta_rho = obs_mean_rho - null_mean
    p_perm = float((1 + np.sum(np.abs(null_means - null_mean) >= abs(delta_rho) - 1e-15)) / (n_perm + 1))

    rng_date = np.random.default_rng(seed + 1)
    p_date = sign_flip_pvalue(date_obs, rng_date, n_flips=10000)
    ci_lo, ci_hi = bootstrap_ci(date_obs, rng_date, n_boot=2000)

    return {
        "n_codas": int(sum(c["n"] for c in cells)),
        "n_cells": int(len(cells)),
        "n_dates": int(n_dates),
        "obs_mean_rho": obs_mean_rho,
        "null_mean": null_mean,
        "null_sd": null_sd,
        "delta_rho": delta_rho,
        "p_perm": p_perm,
        "p_date": p_date,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
    }


def decide_verdict(uneven_primary: dict[str, dict], uneven_guarded: dict[str, dict]) -> tuple[str, dict[str, bool]]:
    oceans = ["S02", "S782M", "S01"]
    primary_pass = {}
    full_pass = {}
    for cat in oceans:
        p = uneven_primary[cat]
        g = uneven_guarded[cat]
        p_ok = (
            p["n_dates"] > 0
            and p["p_perm"] <= 0.0125
            and p["p_date"] <= 0.0125
            and abs(p["delta_rho"]) >= 0.05
        )
        same_sign = (p["delta_rho"] * g["delta_rho"]) > 0.0
        g_ok = (
            g["n_dates"] > 0
            and g["p_perm"] <= 0.025
            and g["p_date"] <= 0.025
            and same_sign
        )
        primary_pass[cat] = p_ok
        full_pass[cat] = p_ok and g_ok

    n_primary = sum(primary_pass.values())
    n_full = sum(full_pass.values())
    if n_full >= 2:
        return "COUPLED_CROSS_OCEAN", full_pass
    if n_primary == 0:
        return "UNCOUPLED_OR_NULL", full_pass
    return "PARTIAL_OR_MIXED", full_pass


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)

    # 1. No-coupling surrogate: correlated multivariate shape covariance + independent tempo
    # Generate 20 dates x 2 cells/date x 80 codas/cell with strong subtype/covariance structure
    # in residual log-profiles R, completely independent of tempo T.
    base_profile_a = np.array([-0.6, -0.5, 0.5, 0.6])
    base_profile_b = np.array([-0.2, 0.1, -0.1, 0.2])
    cov_R = np.array([
        [0.08, 0.05, -0.04, -0.05],
        [0.05, 0.08, -0.05, -0.04],
        [-0.04, -0.05, 0.08, 0.05],
        [-0.05, -0.04, 0.05, 0.08],
    ])
    recs_null = []
    for d in range(20):
        dt = f"2020-01-{d+1:02d}"
        for g in ("A", "B"):
            for i in range(80):
                tempo = float(rng.normal(-1.5, 0.35))
                # Mixture of two subtypes + correlated noise (purely tempo-independent)
                base = base_profile_a if (i % 2 == 0) else base_profile_b
                R = base + rng.multivariate_normal(np.zeros(4), cov_R)
                R = R - R.mean()
                icis = np.exp(tempo + R).tolist()
                recs_null.append({"date": dt, "group": g, "ctype": "5U", "icis": icis})

    ctype_null = classify_ctypes(recs_null)
    assert ctype_null["5U"] == "uneven", f"Expected uneven, got {ctype_null}"
    res_null = evaluate_cohort(recs_null, ctype_null, "uneven", n_perm=500, seed=101)
    print(
        f"  [No-coupling surrogate] obs={res_null['obs_mean_rho']:+.4f}, "
        f"delta={res_null['delta_rho']:+.4f}, p_perm={res_null['p_perm']:.4f}, p_date={res_null['p_date']:.4f}"
    )
    assert res_null["p_perm"] > 0.10, f"No-coupling surrogate falsely fired: p_perm={res_null['p_perm']}"
    assert abs(res_null["delta_rho"]) < 0.05, f"No-coupling surrogate bias too large: {res_null['delta_rho']}"

    # 2. Planted tempo-shape coupling: slower codas (higher tempo) have stretched residual profiles
    recs_pos = []
    for d in range(20):
        dt = f"2020-01-{d+1:02d}"
        for g in ("A", "B"):
            for i in range(30):
                tempo = float(rng.normal(-1.5, 0.35))
                scale = max(0.3, 1.0 + 0.6 * (tempo + 1.5))
                R = scale * base_profile_a + rng.normal(0.0, 0.05, size=4)
                R = R - R.mean()
                icis = np.exp(tempo + R).tolist()
                recs_pos.append({"date": dt, "group": g, "ctype": "5U", "icis": icis})

    ctype_pos = classify_ctypes(recs_pos)
    res_pos = evaluate_cohort(recs_pos, ctype_pos, "uneven", n_perm=500, seed=102)
    print(
        f"  [Planted coupling]      obs={res_pos['obs_mean_rho']:+.4f}, "
        f"delta={res_pos['delta_rho']:+.4f}, p_perm={res_pos['p_perm']:.4f}, p_date={res_pos['p_date']:.4f}"
    )
    assert res_pos["p_perm"] < 0.01, f"Planted coupling missed: p_perm={res_pos['p_perm']}"
    assert res_pos["delta_rho"] > 0.30, f"Planted coupling effect too small: {res_pos['delta_rho']}"
    print("Self-test PASSED.")


def fmt_row(label: str, r: dict) -> str:
    return (
        f"{label:26s} | n={r['n_codas']:5d} cells={r['n_cells']:3d} dates={r['n_dates']:3d} | "
        f"obs={r['obs_mean_rho']:+.4f} null={r['null_mean']:+.4f} (sd={r['null_sd']:.4f}) "
        f"delta={r['delta_rho']:+.4f} | p_perm={r['p_perm']:.4f} p_date={r['p_date']:.4f} "
        f"CI=[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Residual-profile surrogate test of coda tempo-rhythm coupling.")
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json-out", type=str, default="")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    data_dir = Path(args.data_dir)
    cats = load_catalogues(data_dir)
    ctypes = {k: classify_ctypes(v) for k, v in cats.items()}

    results: dict[str, dict] = {
        "uneven_primary": {},
        "even_primary": {},
        "uneven_guard_minici": {},
        "even_guard_minici": {},
        "uneven_ddof0": {},
        "uneven_iqr": {},
        "s01_uneven_excl_113": {},
        "s01_uneven_excl_113_minici": {},
    }

    for k in ("S02", "S782M", "S01", "S19A"):
        results["uneven_primary"][k] = evaluate_cohort(cats[k], ctypes[k], "uneven", metric="sd_ddof1")
        results["even_primary"][k] = evaluate_cohort(cats[k], ctypes[k], "even", metric="sd_ddof1")
        results["uneven_guard_minici"][k] = evaluate_cohort(
            cats[k], ctypes[k], "uneven", metric="sd_ddof1", min_ici_guard=0.050
        )
        results["even_guard_minici"][k] = evaluate_cohort(
            cats[k], ctypes[k], "even", metric="sd_ddof1", min_ici_guard=0.050
        )
        results["uneven_ddof0"][k] = evaluate_cohort(cats[k], ctypes[k], "uneven", metric="sd_ddof0")
        results["uneven_iqr"][k] = evaluate_cohort(cats[k], ctypes[k], "uneven", metric="iqr")

    results["s01_uneven_excl_113"] = evaluate_cohort(
        cats["S01"], ctypes["S01"], "uneven", metric="sd_ddof1", exclude_ctypes={"1+1+3"}
    )
    results["s01_uneven_excl_113_minici"] = evaluate_cohort(
        cats["S01"], ctypes["S01"], "uneven", metric="sd_ddof1", min_ici_guard=0.050, exclude_ctypes={"1+1+3"}
    )

    # Post hoc sensitivity: S782M restricted to codacontam == 'clean' (matching T-2459)
    s782m_clean = [r for r in cats["S782M"] if r.get("clean")]
    s782m_clean_ctypes = classify_ctypes(s782m_clean)
    results["s782m_clean_uneven"] = evaluate_cohort(s782m_clean, s782m_clean_ctypes, "uneven", metric="sd_ddof1")
    results["s782m_clean_uneven_minici"] = evaluate_cohort(
        s782m_clean, s782m_clean_ctypes, "uneven", metric="sd_ddof1", min_ici_guard=0.050
    )

    verdict, pass_map = decide_verdict(results["uneven_primary"], results["uneven_guard_minici"])
    results["verdict"] = verdict
    results["ocean_full_pass"] = pass_map

    # Post hoc verdict with S782M codacontam == 'clean'
    posthoc_prim = dict(results["uneven_primary"], S782M=results["s782m_clean_uneven"])
    posthoc_guard = dict(results["uneven_guard_minici"], S782M=results["s782m_clean_uneven_minici"])
    verdict_clean, pass_map_clean = decide_verdict(posthoc_prim, posthoc_guard)
    results["verdict_posthoc_s782m_clean"] = verdict_clean
    results["ocean_full_pass_posthoc_clean"] = pass_map_clean

    print("=== PRIMARY: UNEVEN CODAS (SD ddof=1) ===")
    for k in ("S02", "S782M", "S01", "S19A"):
        print(fmt_row(f"{k} uneven", results["uneven_primary"][k]))

    print("\n=== COMPARISON: EVEN CODAS (SD ddof=1) ===")
    for k in ("S02", "S782M", "S01", "S19A"):
        print(fmt_row(f"{k} even", results["even_primary"][k]))

    print("\n=== GUARD 1: min_ICI > 0.050 s (UNEVEN) ===")
    for k in ("S02", "S782M", "S01", "S19A"):
        print(fmt_row(f"{k} uneven >50ms", results["uneven_guard_minici"][k]))
    print(fmt_row("S01 excl 1+1+3", results["s01_uneven_excl_113"]))
    print(fmt_row("S01 excl 1+1+3 >50ms", results["s01_uneven_excl_113_minici"]))

    print("\n=== GUARD 2: ddof=0 (UNEVEN) ===")
    for k in ("S02", "S782M", "S01", "S19A"):
        print(fmt_row(f"{k} uneven ddof0", results["uneven_ddof0"][k]))

    print("\n=== GUARD 3: IQR linear quantile (UNEVEN) ===")
    for k in ("S02", "S782M", "S01", "S19A"):
        print(fmt_row(f"{k} uneven IQR", results["uneven_iqr"][k]))

    print("\n=== POST HOC: S782M codacontam == 'clean' (matching T-2459) ===")
    print(fmt_row("S782M clean uneven", results["s782m_clean_uneven"]))
    print(fmt_row("S782M clean uneven >50ms", results["s782m_clean_uneven_minici"]))

    print(f"\nVERDICT (frozen, all S782M rows): {verdict} (full_pass={pass_map})")
    print(f"VERDICT (post hoc S782M clean):   {verdict_clean} (full_pass={pass_map_clean})")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
