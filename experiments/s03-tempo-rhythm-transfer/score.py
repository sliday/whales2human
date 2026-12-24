#!/usr/bin/env python3
"""Primary scorer for T-2462: Out-of-decade transfer of Pacific tempo-rhythm coupling to S03 (2023 Galapagos)."""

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
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}

INVALID = {"", "NA", "N/A", "#N/A", "NAN", "NULL", "NOISE", "NONE"}
SEED = 20261224
N_PERM = 10000
N_BOOT = 10000
MIN_ICI = 0.005


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, Path]:
    files = {
        "S03": data_dir / "s03_galapagos_2023.csv",
        "S02": data_dir / "pacific_coda_data.csv",
    }
    if not files["S03"].exists():
        alt = data_dir / "codasp.galapagos.20260423.csv"
        if alt.exists():
            files["S03"] = alt
    for k, p in files.items():
        if not p.exists():
            raise FileNotFoundError(f"Missing {k}: {p}")
        got = sha256_file(p)
        if got != EXPECTED_SHA256[k]:
            raise ValueError(f"SHA-256 mismatch for {k}: got {got}, expected {EXPECTED_SHA256[k]}")
    return files


def load_s02_gal(path: Path) -> tuple[pd.DataFrame, dict[int, dict[str, np.ndarray]]]:
    df = pd.read_csv(path, low_memory=False)
    df = df[df["loc"].fillna("").astype(str).str.strip() == "GAL"].copy()
    ici_cols = sorted(
        [c for c in df.columns if c.startswith("ICI") and c[3:].isdigit()],
        key=lambda c: int(c[3:]),
    )
    ici_mat = df[ici_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    nclicks = pd.to_numeric(df["nclicks"], errors="coerce").to_numpy()
    dates = df["date"].fillna("").astype(str).str.strip().to_numpy()
    ctypes = df["coda_type"].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).to_numpy()

    rows = []
    z_by_nt: dict[tuple[int, str], list[np.ndarray]] = {}
    for i in range(len(df)):
        nc = nclicks[i]
        if not np.isfinite(nc):
            continue
        nci = int(round(nc))
        if nci < 4 or nci > 40 or abs(nc - nci) > 1e-6:
            continue
        m = nci - 1
        if m > len(ici_cols):
            continue
        dt = dates[i]
        ct = ctypes[i]
        if dt.upper() in INVALID:
            continue
        vals = ici_mat[i, :m]
        if not np.all(np.isfinite(vals)) or np.any(vals <= MIN_ICI):
            continue
        logs = np.log(vals)
        mean_l = float(np.mean(logs))
        tempo = round(mean_l, 12)
        spread = round(float(np.std(logs, ddof=1)), 12)
        q75, q25 = np.percentile(logs, [75.0, 25.0])
        iqr = round(float(q75 - q25), 12)
        rows.append((dt, nci, ct, tempo, spread, iqr))
        if ct.upper() not in INVALID:
            z_by_nt.setdefault((nci, ct), []).append(logs - mean_l)

    templates: dict[int, dict[str, np.ndarray]] = {}
    for (nci, ct), vecs in sorted(z_by_nt.items()):
        if len(vecs) >= 10:
            templates.setdefault(nci, {})[ct] = np.mean(np.vstack(vecs), axis=0)

    out_df = pd.DataFrame(rows, columns=["date", "nclicks", "coda_type", "tempo", "spread", "iqr"])
    return out_df, templates


def assign_nearest_template(
    z_vec: np.ndarray, nci: int, templates: dict[int, dict[str, np.ndarray]]
) -> str:
    cands = templates.get(nci)
    if not cands:
        return ""
    best_ct = ""
    best_d = float("inf")
    for ct, tmpl in sorted(cands.items()):
        d = float(np.sum((z_vec - tmpl) ** 2))
        if d < best_d:
            best_d = d
            best_ct = ct
    return best_ct


def load_s03(path: Path, templates: dict[int, dict[str, np.ndarray]]) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    ici_cols = sorted(
        [c for c in df.columns if c.startswith("ICI") and c[3:].isdigit()],
        key=lambda c: int(c[3:]),
    )
    ici_mat = df[ici_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    dates = df["date"].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).to_numpy()
    vowels = df["autovbycoda"].fillna("").astype(str).str.strip().to_numpy()

    rows = []
    for i in range(len(df)):
        dt = dates[i]
        if dt.upper() in INVALID:
            continue
        row_icis = ici_mat[i]
        finite_mask = np.isfinite(row_icis)
        m = int(np.sum(finite_mask))
        nci = m + 1
        if nci < 4 or nci > 40:
            continue
        # Ensure contiguous ICI1..ICIm
        vals = row_icis[:m]
        if not np.all(np.isfinite(vals)) or np.any(vals <= MIN_ICI):
            continue
        logs = np.log(vals)
        mean_l = float(np.mean(logs))
        tempo = round(mean_l, 12)
        med_tempo = round(float(np.median(logs)), 12)
        spread = round(float(np.std(logs, ddof=1)), 12)
        q75, q25 = np.percentile(logs, [75.0, 25.0])
        iqr = round(float(q75 - q25), 12)
        assigned = assign_nearest_template(logs - mean_l, nci, templates)
        rows.append((dt, nci, assigned, vowels[i], tempo, med_tempo, spread, iqr, float(np.min(vals)), logs.tolist()))

    return pd.DataFrame(
        rows,
        columns=["date", "nclicks", "assigned_type", "vowel", "tempo", "med_tempo", "spread", "iqr", "min_ici", "log_icis"],
    )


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


def eval_grouping(df: pd.DataFrame, group_cols: list[str], min_n: int, y_col: str = "spread", x_col: str = "tempo") -> dict:
    cell_rows = []
    for keys, g in df.groupby(["date"] + group_cols, sort=True):
        if len(g) < min_n:
            continue
        dt = keys[0] if isinstance(keys, tuple) else keys
        t = g[x_col].to_numpy(dtype=float)
        y = g[y_col].to_numpy(dtype=float)
        if np.std(t) == 0.0 or np.std(y) == 0.0:
            continue
        rho = float(stats.spearmanr(t, y).statistic)
        cell_rows.append((dt, len(g), rho))

    if not cell_rows:
        return {"n_cells": 0, "n_dates": 0, "n_codas": 0, "mean_rho": None, "ci_lo": None, "ci_hi": None, "p_signflip": None}

    cdf = pd.DataFrame(cell_rows, columns=["date", "n_codas", "rho"])
    by_date = cdf.groupby("date", sort=True)["rho"].mean().to_numpy(dtype=float)
    lo, hi = boot_ci(by_date)
    return {
        "n_cells": int(len(cdf)),
        "n_dates": int(len(by_date)),
        "n_codas": int(cdf["n_codas"].sum()),
        "mean_rho": float(np.mean(by_date)),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_signflip": sign_flip_p(by_date),
        "n_pos_dates": int(np.sum(by_date > 0)),
        "n_neg_dates": int(np.sum(by_date < 0)),
    }


def gap_shuffle_null(
    df: pd.DataFrame,
    group_cols: list[str],
    min_n: int,
    *,
    y_col: str = "spread",
    x_col: str = "tempo",
    n_shuf: int = 1000,
    seed: int = SEED,
) -> dict:
    """Post hoc within-cell gap-position shuffle null: independently permute each gap
    position across the codas of each qualifying cell (preserving marginal gap
    distributions while removing all cross-gap coupling)."""
    cells: list[tuple[str, np.ndarray]] = []
    obs_by_date: dict[str, list[float]] = {}
    for keys, g in df.groupby(["date"] + group_cols, sort=True):
        if len(g) < min_n:
            continue
        dt = keys[0] if isinstance(keys, tuple) else keys
        t = g[x_col].to_numpy(dtype=float)
        y = g[y_col].to_numpy(dtype=float)
        if np.std(t) == 0.0 or np.std(y) == 0.0:
            continue
        rho = float(stats.spearmanr(t, y).statistic)
        obs_by_date.setdefault(dt, []).append(rho)
        cells.append((dt, np.asarray(g["log_icis"].tolist(), dtype=float)))

    if not cells:
        return {"obs_mean_rho": None, "shuffle_mean": None, "shuffle_sd": None, "p_one_sided_lt": None, "n_shuf": n_shuf}

    obs_mean = float(np.mean([np.mean(v) for v in obs_by_date.values()]))
    rng = np.random.default_rng(seed)
    shuf_means = np.empty(n_shuf, dtype=float)

    for s_idx in range(n_shuf):
        by_date: dict[str, list[float]] = {}
        for dt, mat in cells:
            n_rows, m = mat.shape
            perm_mat = np.empty_like(mat)
            for j in range(m):
                perm_mat[:, j] = mat[rng.permutation(n_rows), j]
            if x_col == "tempo":
                tx = np.mean(perm_mat, axis=1)
            else:
                tx = np.median(perm_mat, axis=1)
            if y_col == "spread":
                ty = np.std(perm_mat, axis=1, ddof=1)
            else:
                q75, q25 = np.percentile(perm_mat, [75.0, 25.0], axis=1)
                ty = q75 - q25
            if np.std(tx) == 0.0 or np.std(ty) == 0.0:
                continue
            by_date.setdefault(dt, []).append(float(stats.spearmanr(tx, ty).statistic))
        shuf_means[s_idx] = float(np.mean([np.mean(v) for v in by_date.values()]))

    p_lt = float((1 + np.sum(shuf_means <= obs_mean + 1e-12)) / (n_shuf + 1))
    return {
        "obs_mean_rho": obs_mean,
        "shuffle_mean": float(np.mean(shuf_means)),
        "shuffle_sd": float(np.std(shuf_means, ddof=1)),
        "p_one_sided_lt": p_lt,
        "n_shuf": n_shuf,
    }


def run_self_test() -> None:
    rng = np.random.default_rng(123)
    base_a = np.array([0.12, 0.12, 0.40, 0.40])
    base_b = np.array([0.25, 0.25, 0.25, 0.25])
    za = np.log(base_a) - np.mean(np.log(base_a))
    zb = np.log(base_b) - np.mean(np.log(base_b))
    templates = {5: {"A": za, "B": zb}}

    # Scale invariance check on template assignment
    for c in [0.5, 1.0, 2.5]:
        z_scaled = np.log(c * base_a) - np.mean(np.log(c * base_a))
        assert assign_nearest_template(z_scaled, 5, templates) == "A"

    # Synthetic isometric data -> rho near 0
    rows = []
    for d in range(20):
        for _ in range(25):
            c = np.exp(rng.normal(0.0, 0.30))
            icis = c * base_a * np.exp(rng.normal(0.0, 0.03, size=4))
            logs = np.log(icis)
            rows.append((f"d{d}", 5, assign_nearest_template(logs - logs.mean(), 5, templates), "a", round(float(logs.mean()), 12), round(float(logs.std(ddof=1)), 12), 0.0))
    sdf = pd.DataFrame(rows, columns=["date", "nclicks", "assigned_type", "vowel", "tempo", "spread", "iqr"])
    r = eval_grouping(sdf, ["assigned_type"], min_n=8, y_col="spread")
    assert abs(r["mean_rho"]) < 0.10, f"Expected isometric rho near 0, got {r['mean_rho']}"
    print(f"SELF-TEST PASS: template scale-invariance verified, isometric rho={r['mean_rho']:+.4f}")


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
    s02_gal, templates = load_s02_gal(files["S02"])
    s03 = load_s03(files["S03"], templates)
    s03_tmpl = s03[s03["assigned_type"] != ""].copy()
    s03_vow = s03[s03["vowel"].isin(["a", "i"])].copy()

    s03_min05 = s03[s03["min_ici"] > 0.05].copy()

    results = {
        "counts": {
            "s02_gal_eligible": int(len(s02_gal)),
            "s02_gal_templates": int(sum(len(v) for v in templates.values())),
            "s03_eligible": int(len(s03)),
            "s03_template_assigned": int(len(s03_tmpl)),
            "s03_min_ici_gt_005": int(len(s03_min05)),
        },
        "s03_primary_nclicks_ge8_sd": eval_grouping(s03, ["nclicks"], 8, "spread"),
        "s03_primary_nclicks_ge8_iqr": eval_grouping(s03, ["nclicks"], 8, "iqr"),
        "s03_nclicks_ge5_sd": eval_grouping(s03, ["nclicks"], 5, "spread"),
        "s03_nclicks_ge10_sd": eval_grouping(s03, ["nclicks"], 10, "spread"),
        "s03_secondary_template_ge8_sd": eval_grouping(s03_tmpl, ["assigned_type"], 8, "spread"),
        "s03_secondary_template_ge8_iqr": eval_grouping(s03_tmpl, ["assigned_type"], 8, "iqr"),
        "s03_secondary_template_ge5_sd": eval_grouping(s03_tmpl, ["assigned_type"], 5, "spread"),
        "s03_vowel_guard_ge5_sd": eval_grouping(s03_vow, ["nclicks", "vowel"], 5, "spread"),
        "s03_vowel_a_ge5_sd": eval_grouping(s03[s03["vowel"] == "a"], ["nclicks"], 5, "spread"),
        "s03_vowel_i_ge5_sd": eval_grouping(s03[s03["vowel"] == "i"], ["nclicks"], 5, "spread"),
        "s02_gal_ref_nclicks_ge8_sd": eval_grouping(s02_gal, ["nclicks"], 8, "spread"),
        "s02_gal_ref_codatype_ge10_sd": eval_grouping(
            s02_gal[~s02_gal["coda_type"].str.upper().isin(INVALID)], ["coda_type"], 10, "spread"
        ),
        "posthoc_median_vs_iqr_ge8": eval_grouping(s03, ["nclicks"], 8, "iqr", x_col="med_tempo"),
        "posthoc_min_ici_gt_005_ge8_sd": eval_grouping(s03_min05, ["nclicks"], 8, "spread"),
        "posthoc_gap_shuffle_null_1000": {
            "s03_primary_nclicks_ge8_sd": gap_shuffle_null(s03, ["nclicks"], 8, y_col="spread"),
            "s03_primary_nclicks_ge8_iqr": gap_shuffle_null(s03, ["nclicks"], 8, y_col="iqr"),
            "s03_nclicks_ge5_sd": gap_shuffle_null(s03, ["nclicks"], 5, y_col="spread"),
            "s03_nclicks_ge10_sd": gap_shuffle_null(s03, ["nclicks"], 10, y_col="spread"),
            "s03_secondary_template_ge8_sd": gap_shuffle_null(s03_tmpl, ["assigned_type"], 8, y_col="spread"),
            "s03_secondary_template_ge8_iqr": gap_shuffle_null(s03_tmpl, ["assigned_type"], 8, y_col="iqr"),
            "s03_secondary_template_ge5_sd": gap_shuffle_null(s03_tmpl, ["assigned_type"], 5, y_col="spread"),
            "s03_vowel_guard_ge5_sd": gap_shuffle_null(s03_vow, ["nclicks", "vowel"], 5, y_col="spread"),
            "s03_vowel_a_ge5_sd": gap_shuffle_null(s03[s03["vowel"] == "a"], ["nclicks"], 5, y_col="spread"),
            "s03_vowel_i_ge5_sd": gap_shuffle_null(s03[s03["vowel"] == "i"], ["nclicks"], 5, y_col="spread"),
            "posthoc_median_vs_iqr_ge8": gap_shuffle_null(s03, ["nclicks"], 8, y_col="iqr", x_col="med_tempo"),
            "posthoc_min_ici_gt_005_ge8_sd": gap_shuffle_null(s03_min05, ["nclicks"], 8, y_col="spread"),
        },
    }

    print(json.dumps(results, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
