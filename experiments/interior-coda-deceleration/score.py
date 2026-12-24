#!/usr/bin/env python3
"""Primary scorer for T-2471: Gradual interior coda deceleration vs. sharp terminal step across 5 cohorts."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

INVALID = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}
SEED = 20261224
N_PERM = 10000
N_BOOT = 10000
MIN_ICI = 0.005
EVEN_THR = 0.25


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, Path]:
    files = {
        "S02": data_dir / "pacific_coda_data.csv",
        "S03": data_dir / "s03_galapagos_2023.csv",
        "S782M": data_dir / "med.csv",
        "S01": data_dir / "DominicaCodas.csv",
        "S19A": data_dir / "S19A.csv",
    }
    if not files["S03"].exists() and (data_dir / "codasp.galapagos.20260423.csv").exists():
        files["S03"] = data_dir / "codasp.galapagos.20260423.csv"
    if not files["S19A"].exists() and (data_dir / "dswp-2014-2016-retagged-maor-2025.csv").exists():
        files["S19A"] = data_dir / "dswp-2014-2016-retagged-maor-2025.csv"
    for k, p in files.items():
        if not p.exists():
            raise FileNotFoundError(f"Missing {k}: {p}")
        got = sha256_file(p)
        if got != EXPECTED_SHA256[k]:
            raise ValueError(f"SHA-256 mismatch for {k}: {got}")
    return files


def ols_slope_unit_interval(y: np.ndarray) -> float:
    k = len(y)
    x = np.linspace(0.0, 1.0, k)
    xm = 0.5
    ym = float(np.mean(y))
    dx = x - xm
    return float(np.dot(dx, y - ym) / np.dot(dx, dx))


def compute_coda_metrics(icis: np.ndarray) -> tuple[float, float, float, float, float]:
    logs = np.log(icis)
    sd = float(np.std(logs, ddof=1))
    s_full = ols_slope_unit_interval(logs)
    s_int = ols_slope_unit_interval(logs[:-1])
    d_term = float(logs[-1] - np.mean(logs[:-1]))
    f_pos = 1.0 if s_int > 0.0 else (0.0 if s_int < 0.0 else 0.5)
    return sd, s_int, d_term, s_full, f_pos


def load_cohort(key: str, path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    ici_cols = sorted(
        [c for c in df.columns if c.startswith("ICI") and c[3:].isdigit()],
        key=lambda c: int(c[3:]),
    )
    ici_mat = df[ici_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)

    if key == "S02":
        dates = df["date"].fillna("").astype(str).str.strip().to_numpy()
        cells = df["coda_type"].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).to_numpy()
        nclicks = pd.to_numeric(df["nclicks"], errors="coerce").to_numpy()
        grp_keys = dates
    elif key == "S03":
        dates = df["date"].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).to_numpy()
        nclicks = np.sum(np.isfinite(ici_mat), axis=1) + 1
        cells = nclicks.astype(int).astype(str)
        grp_keys = dates
    elif key == "S782M":
        mask = df["codacontam"].fillna("").astype(str).str.strip().str.lower() == "clean"
        df = df[mask].reset_index(drop=True)
        ici_mat = df[ici_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        dates = df["date"].fillna("").astype(str).str.strip().to_numpy()
        cells = df["codatype"].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).to_numpy()
        nclicks = pd.to_numeric(df["nclicks"], errors="coerce").to_numpy()
        grp_keys = dates
    elif key == "S01":
        dates = df["Date"].fillna("").astype(str).str.strip().str.replace("/", "-", regex=False).to_numpy()
        cells = df["CodaType"].fillna("").astype(str).str.strip().to_numpy()
        nclicks = pd.to_numeric(df["nClicks"], errors="coerce").to_numpy()
        grp_keys = dates
    elif key == "S19A":
        foc = pd.to_numeric(df["Focal"], errors="coerce")
        tags = df["Tag"].fillna("").astype(str).str.strip()
        df = df[(foc == 1.0) & (tags != "sw133b")].reset_index(drop=True)
        ici_mat = df[ici_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        grp_keys = df["Tag"].fillna("").astype(str).str.strip().to_numpy()
        dates = np.array([t[:-1] for t in grp_keys])
        cells = df["guy_coda_type"].fillna("").astype(str).str.strip().to_numpy()
        nclicks = pd.to_numeric(df["nClicks"], errors="coerce").to_numpy()
    else:
        raise ValueError(key)

    rows = []
    max_m = len(ici_cols)
    for i in range(len(df)):
        nc = nclicks[i]
        if not np.isfinite(nc):
            continue
        nci = int(round(nc))
        if nci < 5 or nci > 40 or abs(nc - nci) > 1e-6:
            continue
        m = nci - 1
        if m > max_m:
            continue
        dt = dates[i]
        ct = cells[i]
        ct_up = ct.upper()
        if dt.upper() in INVALID or ct_up in INVALID or "NOISE" in ct_up:
            continue
        vals = ici_mat[i, :m]
        if not np.all(np.isfinite(vals)) or np.any(vals <= MIN_ICI):
            continue
        sd, s_int, d_term, s_full, f_pos = compute_coda_metrics(vals)
        rows.append((dt, grp_keys[i], ct, nci, sd, s_int, d_term, s_full, f_pos))

    out = pd.DataFrame(
        rows,
        columns=["date", "grp_key", "cell_type", "nclicks", "sd", "s_int", "d_term", "s_full", "f_pos"],
    )
    if key == "S03":
        out["is_even"] = out["sd"] < EVEN_THR
    else:
        med_sd = out.groupby("cell_type")["sd"].median().to_dict()
        out["is_even"] = out["cell_type"].map(lambda c: med_sd[c] < EVEN_THR)
    return out


def sign_flip_p(vals: np.ndarray, seed: int = SEED, n_perm: int = N_PERM) -> float:
    n = len(vals)
    if n == 0:
        return float("nan")
    obs = abs(float(np.mean(vals)))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_perm, n))
    means = np.abs(signs @ vals / n)
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_perm + 1))


def boot_ci(vals: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT) -> tuple[float, float]:
    n = len(vals)
    if n == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return (float(lo), float(hi))


def summarize_subset(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"n_codas": 0, "n_cells": 0, "n_dates": 0}
    cell_means = (
        df.groupby(["date", "grp_key", "cell_type"], sort=True)[["s_int", "d_term", "s_full", "f_pos"]]
        .mean()
        .reset_index()
    )
    date_means = cell_means.groupby("date", sort=True)[["s_int", "d_term", "s_full", "f_pos"]].mean()
    out: dict = {
        "n_codas": int(len(df)),
        "n_cells": int(len(cell_means)),
        "n_dates": int(len(date_means)),
    }
    for col in ("s_int", "d_term", "s_full", "f_pos"):
        vals = date_means[col].to_numpy(dtype=float)
        lo, hi = boot_ci(vals)
        out[col] = {
            "mean": float(np.mean(vals)),
            "ci_lo": lo,
            "ci_hi": hi,
            "p_signflip": sign_flip_p(vals) if col != "f_pos" else sign_flip_p(vals - 0.5),
            "n_pos_dates": int(np.sum(vals > (0.5 if col == "f_pos" else 0.0))),
            "n_neg_dates": int(np.sum(vals < (0.5 if col == "f_pos" else 0.0))),
        }
    return out


def run_self_test() -> None:
    # 1. Gradual ramp: ln(ICI) increases linearly by +0.20 across 4 interior gaps -> s_int = +0.20
    ramp = np.exp(np.array([-1.6, -1.5, -1.4, -1.3, -1.2]))
    _, s_int, d_term, s_full, _ = compute_coda_metrics(ramp)
    assert abs(s_int - 0.30) < 1e-12 and d_term > 0.20
    # 2. Sharp terminal step only: first 4 gaps flat, last gap +0.30 -> s_int = 0, d_term = +0.30
    step = np.exp(np.array([-1.5, -1.5, -1.5, -1.5, -1.2]))
    _, s_int2, d_term2, _, _ = compute_coda_metrics(step)
    assert abs(s_int2) < 1e-12 and abs(d_term2 - 0.30) < 1e-12
    print(f"SELF-TEST PASS: ramp s_int={s_int:+.3f}, step s_int={s_int2:+.3f} d_term={d_term2:+.3f}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir required")

    files = verify_inputs(args.data_dir)
    results = {}
    dfs = {}
    for key in ["S02", "S03", "S782M", "S01", "S19A"]:
        df = load_cohort(key, files[key])
        dfs[key] = df
        results[key] = {
            "even": summarize_subset(df[df["is_even"]]),
            "all": summarize_subset(df),
            "uneven": summarize_subset(df[~df["is_even"]]),
        }

    # Post hoc Dominica (S01 / S19A) coda-type and period breakdown
    s01_even = dfs["S01"][dfs["S01"]["is_even"]].copy()
    s19_even = dfs["S19A"][dfs["S19A"]["is_even"]].copy()
    s01_med_sd = dfs["S01"].groupby("cell_type")["sd"].median().to_dict()
    s01_even["type_med_sd"] = s01_even["cell_type"].map(s01_med_sd)
    s01_even["year"] = pd.to_numeric(s01_even["date"].str.split("-").str[-1], errors="coerce")

    by_type_s01 = {}
    for ct, g in sorted(s01_even.groupby("cell_type"), key=lambda kv: -len(kv[1])):
        if len(g) >= 20:
            by_type_s01[str(ct)] = {
                "n_codas": int(len(g)),
                "n_dates": int(g["date"].nunique()),
                "type_med_sd": float(s01_med_sd[ct]),
                "coda_mean_s_int": float(g["s_int"].mean()),
                "coda_mean_d_term": float(g["d_term"].mean()),
                "equal_date": summarize_subset(g),
            }

    results["posthoc_dominica_breakdown"] = {
        "S01_even_without_5R1": summarize_subset(s01_even[s01_even["cell_type"] != "5R1"]),
        "S19A_even_without_5R1": summarize_subset(s19_even[s19_even["cell_type"] != "5R1"]),
        "S01_even_type_med_sd_lt_010": summarize_subset(s01_even[s01_even["type_med_sd"] < 0.10]),
        "S01_even_pre_2014": summarize_subset(s01_even[s01_even["year"] < 2014]),
        "S01_even_by_type_n_ge_20": by_type_s01,
    }
    print(json.dumps(results, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
