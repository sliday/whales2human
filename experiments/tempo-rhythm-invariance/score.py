#!/usr/bin/env python3
"""Primary scorer for T-2459: Tempo-vs-rhythm invariance across three oceans and single callers.

Tests whether a sperm whale coda's scale-free relative rhythm spread SD(ln ICI)
stays invariant when the same coda type is produced faster vs. slower within
the same date (and within single tagged callers in S19A).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

INVALID_TYPES = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}
SEED = 20261224
N_PERM = 10000
N_BOOT = 10000
MIN_ICI = 0.005
MIN_CELL_N = 10
EVEN_THRESHOLD = 0.25


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, Path]:
    files = {
        "S02": data_dir / "pacific_coda_data.csv",
        "S01": data_dir / "DominicaCodas.csv",
        "S782M": data_dir / "med.csv",
        "S19A": data_dir / "S19A.csv",
    }
    if not files["S19A"].exists():
        alt = data_dir / "dswp-2014-2016-retagged-maor-2025.csv"
        if alt.exists():
            files["S19A"] = alt
    for key, path in files.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing required input {key}: {path}")
        digest = sha256_file(path)
        if digest != EXPECTED_SHA256[key]:
            raise ValueError(
                f"SHA-256 mismatch for {key} ({path}): got {digest}, expected {EXPECTED_SHA256[key]}"
            )
    return files


def extract_codas(
    df: pd.DataFrame,
    *,
    date_col: str,
    type_col: str,
    nclicks_col: str,
    ici_prefix: str = "ICI",
    group_col: str | None = None,
    clan_col: str | None = None,
) -> pd.DataFrame:
    ici_cols = sorted(
        [c for c in df.columns if c.startswith(ici_prefix) and c[len(ici_prefix) :].isdigit()],
        key=lambda c: int(c[len(ici_prefix) :]),
    )
    max_ici_cols = len(ici_cols)
    ici_mat = df[ici_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)

    nclicks = pd.to_numeric(df[nclicks_col], errors="coerce").to_numpy()
    dates = df[date_col].fillna("").astype(str).str.strip().to_numpy()
    ctypes = df[type_col].fillna("").astype(str).str.strip().to_numpy()
    groups = df[group_col].fillna("").astype(str).str.strip().to_numpy() if group_col else dates
    clans = df[clan_col].fillna("").astype(str).str.strip().to_numpy() if clan_col else np.full(len(df), "")

    records = []
    for i in range(len(df)):
        nc = nclicks[i]
        if not np.isfinite(nc):
            continue
        nc_int = int(round(nc))
        if nc_int < 4 or nc_int > 40 or abs(nc - nc_int) > 1e-6:
            continue
        m = nc_int - 1
        if m > max_ici_cols:
            continue
        ct = ctypes[i]
        dt = dates[i]
        ct_up = ct.upper()
        if ct_up in INVALID_TYPES or "NOISE" in ct_up or dt.upper() in INVALID_TYPES:
            continue
        vals = ici_mat[i, :m]
        if not np.all(np.isfinite(vals)) or np.any(vals <= MIN_ICI):
            continue
        logs = np.log(vals)
        tempo = round(float(np.mean(logs)), 12)
        spread = round(float(np.std(logs, ddof=1)), 12)
        q75, q25 = np.percentile(logs, [75.0, 25.0])
        iqr = round(float(q75 - q25), 12)
        records.append((dt, groups[i], ct, nc_int, tempo, spread, iqr, clans[i], vals.tolist()))

    return pd.DataFrame(
        records,
        columns=["date", "group_key", "coda_type", "nclicks", "tempo", "spread", "iqr", "clan", "icis"],
    )


def dedup_s19a_shared_codas(df: pd.DataFrame, tol: float = 0.002) -> tuple[pd.DataFrame, int]:
    """Within each date, keep a shared Focal==1 coda only once (first tag alphabetically)
    when another tag on the same date has identical nClicks and all ICIs within <= tol s."""
    keep = np.ones(len(df), dtype=bool)
    df = df.reset_index(drop=True)
    for (dt, nc), g in df.groupby(["date", "nclicks"], sort=True):
        tags = sorted(g["group_key"].unique())
        if len(tags) < 2:
            continue
        seen_vecs: list[np.ndarray] = []
        for tag in tags:
            sub = g[g["group_key"] == tag]
            vecs = np.asarray(sub["icis"].tolist(), dtype=float)
            idxs = sub.index.to_numpy()
            if seen_vecs:
                prev = np.vstack(seen_vecs)
                for pos, v in enumerate(vecs):
                    if np.any(np.all(np.abs(prev - v) <= tol, axis=1)):
                        keep[idxs[pos]] = False
            seen_vecs.append(vecs)
    n_dropped = int((~keep).sum())
    return df[keep].reset_index(drop=True), n_dropped


def load_cohort(key: str, path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    if key == "S02":
        return extract_codas(
            df,
            date_col="date",
            type_col="coda_type",
            nclicks_col="nclicks",
            clan_col="clan_name",
        )
    if key == "S01":
        df = df.copy()
        df["Date_norm"] = df["Date"].fillna("").astype(str).str.strip().str.replace("/", "-", regex=False)
        return extract_codas(
            df,
            date_col="Date_norm",
            type_col="CodaType",
            nclicks_col="nClicks",
        )
    if key == "S782M":
        if "codacontam" in df.columns:
            df = df[df["codacontam"].astype(str).str.strip().str.lower() == "clean"].copy()
        return extract_codas(
            df,
            date_col="date",
            type_col="codatype",
            nclicks_col="nclicks",
        )
    if key == "S19A":
        focal = pd.to_numeric(df["Focal"], errors="coerce")
        df = df[(focal == 1.0) & (df["Tag"].astype(str).str.strip() != "sw133b")].copy()
        df["date_key"] = df["Tag"].astype(str).str.strip().str[:-1]
        out = extract_codas(
            df,
            date_col="date_key",
            type_col="guy_coda_type",
            nclicks_col="nClicks",
            group_col="Tag",
        )
        deduped, _ = dedup_s19a_shared_codas(out, tol=0.002)
        return deduped
    raise ValueError(f"Unknown cohort {key}")


def sign_flip_pvalue(vals: np.ndarray, seed: int = SEED, n_perm: int = N_PERM) -> float:
    n = len(vals)
    if n == 0:
        return float("nan")
    obs = abs(float(np.mean(vals)))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_perm, n))
    perm_means = np.abs(signs @ vals / n)
    return float((1 + np.sum(perm_means >= obs - 1e-15)) / (n_perm + 1))


def bootstrap_ci(vals: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT) -> tuple[float, float]:
    n = len(vals)
    if n == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return (float(lo), float(hi))


def summarize_cells(cells: pd.DataFrame, col: str) -> dict:
    sub = cells.dropna(subset=[col])
    if sub.empty:
        return {
            "n_cells": 0,
            "n_dates": 0,
            "n_codas": 0,
            "mean_rho": None,
            "ci_lo": None,
            "ci_hi": None,
            "p_signflip": None,
            "n_pos_dates": 0,
            "n_neg_dates": 0,
        }
    by_date = sub.groupby("date", sort=True)[col].mean()
    vals = by_date.to_numpy(dtype=float)
    lo, hi = bootstrap_ci(vals)
    return {
        "n_cells": int(len(sub)),
        "n_dates": int(len(vals)),
        "n_codas": int(sub["n_codas"].sum()),
        "mean_rho": float(np.mean(vals)),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_signflip": sign_flip_pvalue(vals),
        "n_pos_dates": int(np.sum(vals > 0)),
        "n_neg_dates": int(np.sum(vals < 0)),
    }


def score_cohort(df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    type_medians = df.groupby("coda_type")["spread"].median().to_dict()
    df = df.copy()
    df["rhythm_class"] = df["coda_type"].map(
        lambda ct: "even" if type_medians[ct] < EVEN_THRESHOLD else "uneven"
    )

    rows = []
    for (dt, gk, ct), g in df.groupby(["date", "group_key", "coda_type"], sort=True):
        if len(g) < MIN_CELL_N:
            continue
        t = g["tempo"].to_numpy(dtype=float)
        s = g["spread"].to_numpy(dtype=float)
        q = g["iqr"].to_numpy(dtype=float)
        if np.std(t) == 0.0 or np.std(s) == 0.0:
            continue
        rho_sd = float(stats.spearmanr(t, s).statistic)
        rho_iqr = float(stats.spearmanr(t, q).statistic) if np.std(q) > 0.0 else float("nan")
        rows.append(
            {
                "date": dt,
                "group_key": gk,
                "coda_type": ct,
                "rhythm_class": g["rhythm_class"].iloc[0],
                "n_codas": int(len(g)),
                "rho_sd": rho_sd,
                "rho_iqr": rho_iqr,
                "clan": g["clan"].iloc[0],
            }
        )

    cells = pd.DataFrame(rows)
    out = {
        "n_eligible_codas": int(len(df)),
        "n_types_even": int(sum(1 for v in type_medians.values() if v < EVEN_THRESHOLD)),
        "n_types_uneven": int(sum(1 for v in type_medians.values() if v >= EVEN_THRESHOLD)),
        "sd": {
            "all": summarize_cells(cells, "rho_sd"),
            "even": summarize_cells(cells[cells["rhythm_class"] == "even"], "rho_sd"),
            "uneven": summarize_cells(cells[cells["rhythm_class"] == "uneven"], "rho_sd"),
        },
        "iqr": {
            "all": summarize_cells(cells, "rho_iqr"),
            "even": summarize_cells(cells[cells["rhythm_class"] == "even"], "rho_iqr"),
            "uneven": summarize_cells(cells[cells["rhythm_class"] == "uneven"], "rho_iqr"),
        },
    }
    return out, cells


def run_self_test() -> None:
    rng = np.random.default_rng(42)
    # 1. Exact proportional scaling: ICI_k = c * base_k * exp(eps_k) -> rho ≈ 0
    base_uneven = np.array([0.12, 0.12, 0.45, 0.45])
    rows_iso = []
    for d in range(25):
        for _ in range(30):
            c = np.exp(rng.normal(0.0, 0.25))
            icis = c * base_uneven * np.exp(rng.normal(0.0, 0.03, size=4))
            logs = np.log(icis)
            rows_iso.append((f"d{d}", f"d{d}", "1+1+3", 5, float(logs.mean()), float(logs.std(ddof=1)), float(np.percentile(logs, 75) - np.percentile(logs, 25)), ""))
    df_iso = pd.DataFrame(rows_iso, columns=["date", "group_key", "coda_type", "nclicks", "tempo", "spread", "iqr", "clan"])
    res_iso, _ = score_cohort(df_iso)
    rho_iso = res_iso["sd"]["uneven"]["mean_rho"]
    assert abs(rho_iso) < 0.10, f"Expected isometric rho near 0, got {rho_iso}"

    # 2. Biomechanical floor: ICI_k = max(0.10, c * base_k) * exp(eps_k) -> rho > 0
    rows_floor = []
    for d in range(25):
        for _ in range(30):
            c = np.exp(rng.normal(0.0, 0.35))
            icis = np.maximum(0.10, c * base_uneven) * np.exp(rng.normal(0.0, 0.02, size=4))
            logs = np.log(icis)
            rows_floor.append((f"d{d}", f"d{d}", "1+1+3", 5, float(logs.mean()), float(logs.std(ddof=1)), float(np.percentile(logs, 75) - np.percentile(logs, 25)), ""))
    df_floor = pd.DataFrame(rows_floor, columns=["date", "group_key", "coda_type", "nclicks", "tempo", "spread", "iqr", "clan"])
    res_floor, _ = score_cohort(df_floor)
    rho_floor = res_floor["sd"]["uneven"]["mean_rho"]
    assert rho_floor > 0.50, f"Expected floor rho > 0.50, got {rho_floor}"

    # 3. Fixed additive jitter on even coda: ICI_k = c * 0.25 + eps_t -> rho < 0
    rows_jit = []
    for d in range(25):
        for _ in range(30):
            c = np.exp(rng.normal(0.0, 0.35))
            icis = np.maximum(0.02, c * 0.25 + rng.normal(0.0, 0.015, size=4))
            logs = np.log(icis)
            rows_jit.append((f"d{d}", f"d{d}", "5R", 5, float(logs.mean()), float(logs.std(ddof=1)), float(np.percentile(logs, 75) - np.percentile(logs, 25)), ""))
    df_jit = pd.DataFrame(rows_jit, columns=["date", "group_key", "coda_type", "nclicks", "tempo", "spread", "iqr", "clan"])
    res_jit, _ = score_cohort(df_jit)
    rho_jit = res_jit["sd"]["even"]["mean_rho"]
    assert rho_jit < -0.30, f"Expected additive-jitter even rho < -0.30, got {rho_jit}"

    print(
        f"SELF-TEST PASS: isometric rho={rho_iso:+.4f}, "
        f"floor rho={rho_floor:+.4f}, additive-jitter rho={rho_jit:+.4f}"
    )


def compute_type_gap_elasticity(df: pd.DataFrame, coda_type: str) -> dict | None:
    """Post hoc pooled within-cell OLS slope d(ln ICI_k) / d(tempo) for a single coda type."""
    sub = df[df["coda_type"] == coda_type]
    if sub.empty:
        return None
    tc_all, lc_all, rhos = [], [], []
    n_cells, n_codas = 0, 0
    raw_icis = []
    for (_, _), g in sub.groupby(["date", "group_key"], sort=True):
        if len(g) < MIN_CELL_N:
            continue
        t = g["tempo"].to_numpy(dtype=float)
        s = g["spread"].to_numpy(dtype=float)
        if np.std(t) == 0.0 or np.std(s) == 0.0:
            continue
        mat = np.asarray(g["icis"].tolist(), dtype=float)
        logs = np.log(mat)
        tc_all.append(t - t.mean())
        lc_all.append(logs - logs.mean(axis=0, keepdims=True))
        raw_icis.append(mat)
        rhos.append(float(stats.spearmanr(t, s).statistic))
        n_cells += 1
        n_codas += len(g)
    if n_cells == 0:
        return None
    tc = np.concatenate(tc_all)
    lc = np.vstack(lc_all)
    denom = float(np.dot(tc, tc))
    slopes = [float(np.dot(tc, lc[:, k]) / denom) for k in range(lc.shape[1])]
    med_icis = [float(x) for x in np.median(np.vstack(raw_icis), axis=0)]
    return {
        "coda_type": coda_type,
        "n_cells": n_cells,
        "n_codas": n_codas,
        "mean_cell_rho": float(np.mean(rhos)),
        "median_icis": med_icis,
        "pooled_within_cell_elasticities": slopes,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, help="Directory with pinned CSV files")
    ap.add_argument("--out", type=Path, help="Optional JSON output path")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    if not args.data_dir:
        ap.error("--data-dir is required unless --self-test is set")

    files = verify_inputs(args.data_dir)
    results = {
        "cohorts": {},
        "s02_by_clan": {},
        "posthoc_s01_uneven_without_113": None,
        "posthoc_gap_elasticities": {},
    }

    loaded_dfs = {}
    for key in ["S02", "S01", "S782M", "S19A"]:
        df = load_cohort(key, files[key])
        loaded_dfs[key] = df
        res, cells = score_cohort(df)
        results["cohorts"][key] = res

        if key == "S02":
            for clan, cdf in df.groupby("clan"):
                if clan.upper() in INVALID_TYPES or len(cdf) < 100:
                    continue
                cres, _ = score_cohort(cdf)
                if cres["sd"]["all"]["n_dates"] >= 5:
                    results["s02_by_clan"][clan] = cres["sd"]
        if key == "S01":
            uneven_no_113 = cells[(cells["rhythm_class"] == "uneven") & (cells["coda_type"] != "1+1+3")]
            results["posthoc_s01_uneven_without_113"] = summarize_cells(uneven_no_113, "rho_sd")

    for cohort_key, ct in [("S782M", "47"), ("S01", "1+1+3"), ("S19A", "1+1+3"), ("S782M", "43"), ("S01", "4D"), ("S02", "81")]:
        el = compute_type_gap_elasticity(loaded_dfs[cohort_key], ct)
        if el is not None:
            results["posthoc_gap_elasticities"][f"{cohort_key}:{ct}"] = el

    print(json.dumps(results, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
