#!/usr/bin/env python3
"""Primary scorer for T-2578: Cross-ocean coda tempo-rhythm coupling vs. within-cell gap-position shuffle null.

Implements experiments/cross-ocean-gap-shuffle-audit/plan.md verbatim across S02, S782M, S01, and S19A.

Run from repo root:
  python3 -I experiments/cross-ocean-gap-shuffle-audit/score.py --self-test
  python3 -I experiments/cross-ocean-gap-shuffle-audit/score.py --data-dir "$DATA" --out results.json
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
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

INVALID_TYPES = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}
SEED = 20261224
N_SHUF = 1000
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
        "S782M": data_dir / "med.csv",
        "S01": data_dir / "DominicaCodas.csv",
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
            raise ValueError(f"SHA-256 mismatch for {key}: got {digest}")
    return files


def extract_codas(
    df: pd.DataFrame,
    *,
    date_col: str,
    type_col: str,
    nclicks_col: str,
    group_col: str | None = None,
) -> pd.DataFrame:
    ici_cols = sorted(
        [c for c in df.columns if c.startswith("ICI") and c[3:].isdigit()],
        key=lambda c: int(c[3:]),
    )
    max_ici_cols = len(ici_cols)
    ici_mat = df[ici_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)

    nclicks = pd.to_numeric(df[nclicks_col], errors="coerce").to_numpy()
    dates = df[date_col].fillna("").astype(str).str.strip().to_numpy()
    ctypes = df[type_col].fillna("").astype(str).str.strip().to_numpy()
    groups = df[group_col].fillna("").astype(str).str.strip().to_numpy() if group_col else dates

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
        records.append((dt, groups[i], ct, nc_int, tempo, spread, iqr, float(np.min(vals)), vals.tolist(), logs.tolist()))

    return pd.DataFrame(
        records,
        columns=["date", "group_key", "coda_type", "nclicks", "tempo", "spread", "iqr", "min_ici", "icis", "log_icis"],
    )


def dedup_s19a_shared_codas(df: pd.DataFrame, tol: float = 0.002) -> tuple[pd.DataFrame, int]:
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
    return df[keep].reset_index(drop=True), int((~keep).sum())


def load_cohort(key: str, path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    if key == "S02":
        out = extract_codas(df, date_col="date", type_col="coda_type", nclicks_col="nclicks")
    elif key == "S782M":
        if "codacontam" in df.columns:
            df = df[df["codacontam"].astype(str).str.strip().str.lower() == "clean"].copy()
        out = extract_codas(df, date_col="date", type_col="codatype", nclicks_col="nclicks")
    elif key == "S01":
        df = df.copy()
        df["Date_norm"] = df["Date"].fillna("").astype(str).str.strip().str.replace("/", "-", regex=False)
        out = extract_codas(df, date_col="Date_norm", type_col="CodaType", nclicks_col="nClicks")
    elif key == "S19A":
        focal = pd.to_numeric(df["Focal"], errors="coerce")
        df = df[(focal == 1.0) & (df["Tag"].astype(str).str.strip() != "sw133b")].copy()
        df["date_key"] = df["Tag"].astype(str).str.strip().str[:-1]
        out = extract_codas(df, date_col="date_key", type_col="guy_coda_type", nclicks_col="nClicks", group_col="Tag")
        out, _ = dedup_s19a_shared_codas(out, tol=0.002)
    else:
        raise ValueError(f"Unknown cohort {key}")

    type_medians = out.groupby("coda_type")["spread"].median().to_dict()
    out["rhythm_class"] = out["coda_type"].map(lambda ct: "even" if type_medians[ct] < EVEN_THRESHOLD else "uneven")
    return out


def vectorized_spearman_rows(X: np.ndarray, Y: np.ndarray) -> np.ndarray:
    """Compute Spearman correlation row-by-row for (K, n) matrices X and Y."""
    K, n = X.shape
    rx = stats.rankdata(X, axis=1)
    ry = stats.rankdata(Y, axis=1)
    rx -= rx.mean(axis=1, keepdims=True)
    ry -= ry.mean(axis=1, keepdims=True)
    num = np.sum(rx * ry, axis=1)
    den = np.sqrt(np.sum(rx * rx, axis=1) * np.sum(ry * ry, axis=1))
    out = np.full(K, np.nan, dtype=float)
    ok = den > 0.0
    out[ok] = num[ok] / den[ok]
    return out


def score_with_gap_shuffle(
    df: pd.DataFrame,
    *,
    y_col: str = "spread",
    n_shuf: int = N_SHUF,
    seed: int = SEED,
) -> dict:
    """Compute observed equal-date mean Spearman rho and N_SHUF within-cell gap-position shuffle null."""
    cells_info = []
    obs_by_date: dict[str, list[float]] = {}
    n_codas_total = 0

    for (dt, gk, ct), g in df.groupby(["date", "group_key", "coda_type"], sort=True):
        if len(g) < MIN_CELL_N:
            continue
        t = g["tempo"].to_numpy(dtype=float)
        y = g[y_col].to_numpy(dtype=float)
        if np.std(t) == 0.0 or np.std(y) == 0.0:
            continue
        rho = float(stats.spearmanr(t, y).statistic)
        obs_by_date.setdefault(dt, []).append(rho)
        n_codas_total += len(g)

        # Group by nclicks inside the cell (usually 1 unique nclicks per coda_type)
        sub_mats = []
        for _, sg in g.groupby("nclicks", sort=True):
            sub_mats.append(np.asarray(sg["log_icis"].tolist(), dtype=float))
        cells_info.append((dt, sub_mats))

    if not cells_info:
        return {
            "n_cells": 0,
            "n_dates": 0,
            "n_codas": 0,
            "obs_mean_rho": None,
            "shuffle_mean": None,
            "shuffle_sd": None,
            "delta_rho": None,
            "p_shuf_two_sided": None,
            "p_shuf_dir": None,
            "n_shuf": n_shuf,
        }

    dates = sorted(obs_by_date.keys())
    date_to_idx = {d: i for i, d in enumerate(dates)}
    obs_mean = float(np.mean([np.mean(obs_by_date[d]) for d in dates]))

    rng = np.random.default_rng(seed)
    date_sums = np.zeros((n_shuf, len(dates)), dtype=float)
    date_cnts = np.zeros((n_shuf, len(dates)), dtype=float)

    for dt, sub_mats in cells_info:
        d_idx = date_to_idx[dt]
        t_parts = []
        y_parts = []
        for mat in sub_mats:
            n_rows, m = mat.shape
            # Generate (n_shuf, n_rows, m) shuffled matrices by permuting each column independently
            perm_mat = np.empty((n_shuf, n_rows, m), dtype=float)
            for j in range(m):
                order = np.argsort(rng.random((n_shuf, n_rows)), axis=1)
                perm_mat[:, :, j] = mat[order, j]
            t_parts.append(np.round(np.mean(perm_mat, axis=2), 12))
            if y_col == "spread":
                y_parts.append(np.round(np.std(perm_mat, axis=2, ddof=1), 12))
            else:
                q75 = np.percentile(perm_mat, 75.0, axis=2)
                q25 = np.percentile(perm_mat, 25.0, axis=2)
                y_parts.append(np.round(q75 - q25, 12))
        T_all = np.concatenate(t_parts, axis=1) if len(t_parts) > 1 else t_parts[0]
        Y_all = np.concatenate(y_parts, axis=1) if len(y_parts) > 1 else y_parts[0]
        rhos = vectorized_spearman_rows(T_all, Y_all)
        valid = np.isfinite(rhos)
        date_sums[valid, d_idx] += rhos[valid]
        date_cnts[valid, d_idx] += 1.0

    # Equal-date mean per shuffle
    with np.errstate(invalid="ignore", divide="ignore"):
        per_date = np.where(date_cnts > 0, date_sums / date_cnts, np.nan)
    shuf_means = np.nanmean(per_date, axis=1)

    shuf_mean = float(np.mean(shuf_means))
    shuf_sd = float(np.std(shuf_means, ddof=1))
    delta = obs_mean - shuf_mean
    p_two = float((1 + np.sum(np.abs(shuf_means - shuf_mean) >= abs(delta) - 1e-12)) / (n_shuf + 1))
    if delta <= 0.0:
        p_dir = float((1 + np.sum(shuf_means <= obs_mean + 1e-12)) / (n_shuf + 1))
    else:
        p_dir = float((1 + np.sum(shuf_means >= obs_mean - 1e-12)) / (n_shuf + 1))

    return {
        "n_cells": int(len(cells_info)),
        "n_dates": int(len(dates)),
        "n_codas": int(n_codas_total),
        "obs_mean_rho": obs_mean,
        "shuffle_mean": shuf_mean,
        "shuffle_sd": shuf_sd,
        "delta_rho": float(delta),
        "p_shuf_two_sided": p_two,
        "p_shuf_dir": p_dir,
        "n_shuf": n_shuf,
    }


def run_self_test() -> None:
    rng = np.random.default_rng(123)
    # 1. Independent left-skewed log-gaps -> strong negative obs_mean_rho, but delta_rho ~ 0 and p_shuf > 0.10
    rows_ind = []
    for d in range(15):
        for _ in range(25):
            # Left-skewed marginal gaps (mixture with occasional short gap)
            gaps = np.where(rng.random(4) < 0.15, rng.uniform(0.02, 0.05, 4), rng.uniform(0.20, 0.30, 4))
            logs = np.log(gaps)
            rows_ind.append((f"d{d}", f"d{d}", "T1", 5, round(float(logs.mean()), 12), round(float(logs.std(ddof=1)), 12), 0.0, float(gaps.min()), gaps.tolist(), logs.tolist()))
    df_ind = pd.DataFrame(rows_ind, columns=["date", "group_key", "coda_type", "nclicks", "tempo", "spread", "iqr", "min_ici", "icis", "log_icis"])
    r_ind = score_with_gap_shuffle(df_ind, n_shuf=300, seed=7)
    assert r_ind["obs_mean_rho"] < -0.25, f"Expected skewed obs_mean_rho < -0.25, got {r_ind['obs_mean_rho']}"
    assert r_ind["p_shuf_two_sided"] > 0.10, f"Expected independent skewed gaps p_shuf > 0.10, got {r_ind['p_shuf_two_sided']}"

    # 2. Planted cross-gap elasticity (first two gaps elastic, final gap stiff) -> strong excess beyond shuffle null
    rows_el = []
    for d in range(15):
        for _ in range(25):
            c = np.exp(rng.normal(0.0, 0.35))
            g1 = 0.15 * (c ** 1.4) * np.exp(rng.normal(0.0, 0.03))
            g2 = 0.15 * (c ** 1.4) * np.exp(rng.normal(0.0, 0.03))
            g3 = 0.35 * (c ** 0.2) * np.exp(rng.normal(0.0, 0.03))
            gaps = np.array([g1, g2, g3])
            logs = np.log(gaps)
            rows_el.append((f"d{d}", f"d{d}", "T2", 4, round(float(logs.mean()), 12), round(float(logs.std(ddof=1)), 12), 0.0, float(gaps.min()), gaps.tolist(), logs.tolist()))
    df_el = pd.DataFrame(rows_el, columns=["date", "group_key", "coda_type", "nclicks", "tempo", "spread", "iqr", "min_ici", "icis", "log_icis"])
    r_el = score_with_gap_shuffle(df_el, n_shuf=300, seed=7)
    assert r_el["p_shuf_two_sided"] < 0.01 and r_el["delta_rho"] < -0.15, f"Expected planted elasticity to exceed shuffle null, got {r_el}"

    print(
        f"SELF-TEST PASS: indep_skewed obs={r_ind['obs_mean_rho']:+.3f} vs shuf={r_ind['shuffle_mean']:+.3f} (p={r_ind['p_shuf_two_sided']:.3f}); "
        f"planted_elasticity obs={r_el['obs_mean_rho']:+.3f} vs shuf={r_el['shuffle_mean']:+.3f} (p={r_el['p_shuf_two_sided']:.4f})"
    )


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
    results: dict = {"cohorts": {}, "min_ici_gt_005": {}, "iqr": {}, "s01_uneven_without_113": None, "s01_uneven_without_113_min_ici_gt_005": None}

    for key in ["S02", "S782M", "S01", "S19A"]:
        df = load_cohort(key, files[key])
        results["cohorts"][key] = {
            "n_eligible_codas": int(len(df)),
            "all": score_with_gap_shuffle(df, y_col="spread"),
            "even": score_with_gap_shuffle(df[df["rhythm_class"] == "even"], y_col="spread"),
            "uneven": score_with_gap_shuffle(df[df["rhythm_class"] == "uneven"], y_col="spread"),
        }
        df05 = df[df["min_ici"] > 0.05]
        results["min_ici_gt_005"][key] = {
            "n_eligible_codas": int(len(df05)),
            "all": score_with_gap_shuffle(df05, y_col="spread"),
            "even": score_with_gap_shuffle(df05[df05["rhythm_class"] == "even"], y_col="spread"),
            "uneven": score_with_gap_shuffle(df05[df05["rhythm_class"] == "uneven"], y_col="spread"),
        }
        results["iqr"][key] = {
            "all": score_with_gap_shuffle(df, y_col="iqr"),
            "even": score_with_gap_shuffle(df[df["rhythm_class"] == "even"], y_col="iqr"),
            "uneven": score_with_gap_shuffle(df[df["rhythm_class"] == "uneven"], y_col="iqr"),
        }
        if key == "S01":
            sub_no113 = df[(df["rhythm_class"] == "uneven") & (df["coda_type"] != "1+1+3")]
            results["s01_uneven_without_113"] = score_with_gap_shuffle(sub_no113, y_col="spread")
            sub_no113_05 = df05[(df05["rhythm_class"] == "uneven") & (df05["coda_type"] != "1+1+3")]
            results["s01_uneven_without_113_min_ici_gt_005"] = score_with_gap_shuffle(sub_no113_05, y_col="spread")

    # Evaluate frozen verdict criteria on uneven codas across the 3 ocean catalogues
    oceans = ["S02", "S782M", "S01"]
    passed_primary = []
    passed_with_005 = []
    for k in oceans:
        u = results["cohorts"][k]["uneven"]
        u05 = results["min_ici_gt_005"][k]["uneven"]
        if u["p_shuf_two_sided"] is not None and u["p_shuf_two_sided"] <= 0.0125 and abs(u["delta_rho"]) >= 0.05:
            passed_primary.append(k)
            if (
                u05["p_shuf_two_sided"] is not None
                and u05["p_shuf_two_sided"] <= 0.025
                and (u05["delta_rho"] * u["delta_rho"] > 0)
            ):
                passed_with_005.append(k)

    if len(passed_with_005) >= 2:
        verdict = "EXCEEDS_SHUFFLE_NULL"
    elif len(passed_primary) == 0:
        verdict = "EXPLAINED_BY_SHUFFLE_NULL"
    else:
        verdict = "MIXED_OR_PARTIAL"

    results["verdict"] = verdict
    results["oceans_passing_primary"] = passed_primary
    results["oceans_passing_with_005"] = passed_with_005

    print(json.dumps(results, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
