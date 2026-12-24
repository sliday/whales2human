#!/usr/bin/env python3
"""Primary scorer for T-2472: Regular search-train acoustics vs. 3D kinematics forecasting imminent buzzes (S299R)."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXPECTED_SHA256 = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SEED = 20261224
N_PERM = 10000
N_BOOT = 10000
LAMBDA = 1.0

KIN_COLS = ["depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "ln_dur"]
AC_COLS = ["ln_ici_med", "ln_accel", "zpeak0"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_input(data_dir: Path) -> Path:
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        alt = data_dir / "Supplement_data.csv"
        if alt.exists():
            p = alt
    if not p.exists():
        raise FileNotFoundError(f"Missing S299R CSV in {data_dir}")
    got = sha256_file(p)
    if got != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch for S299R: {got}")
    return p


SONAR_TYPES = {"CAS", "HPS", "MPS"}


def load_data(path: Path, *, pre_sonar_only: bool = True) -> pd.DataFrame:
    raw = pd.read_csv(path, low_memory=False)
    raw["sfromtot"] = pd.to_numeric(raw["sfromtot"], errors="coerce")
    raw["duration_num"] = pd.to_numeric(raw["duration"], errors="coerce")

    # Compute previous-event history per tag sorted by sfromtot (for post hoc buzz-history control)
    raw = raw.sort_values(["ind", "sfromtot"], kind="mergesort").reset_index(drop=True)
    prev_ind = raw["ind"].shift(1)
    prev_label = raw["label"].shift(1)
    prev_end = raw["sfromtot"].shift(1) + raw["duration_num"].shift(1)
    same_ind = raw["ind"] == prev_ind
    raw["prev_is_buzz"] = np.where(same_ind & (prev_label == "BUZZ"), 1.0, 0.0)
    prev_gap = np.where(same_ind, raw["sfromtot"] - prev_end, np.nan)
    raw["ln_prev_gap"] = np.log(np.clip(prev_gap, 1.0, None))
    raw["has_prev"] = same_ind & np.isfinite(prev_gap)

    # First active sonar exposure (CAS, HPS, MPS) per tag
    first_sonar = (
        raw[raw["ExposureType"].isin(SONAR_TYPES)]
        .groupby("ind")["sfromtot"]
        .min()
        .to_dict()
    )

    df = raw[(raw["ExposureType"] == "BP") & (raw["label"] == "RC") & (raw["nextLabel"].isin(["BUZZ", "RC"]))].copy()
    if pre_sonar_only:
        cutoff = df["ind"].map(lambda ind: first_sonar.get(ind, float("inf")))
        df = df[df["sfromtot"] < cutoff].copy()

    num_cols = [
        "depth_last",
        "vspeed_mean",
        "pitch_mean",
        "odba_rms",
        "fluken",
        "duration",
        "ICI_med",
        "ICI_first",
        "zpeak0",
    ]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=num_cols)
    df = df[
        (df["ICI_med"] >= 0.20)
        & (df["ICI_med"] <= 2.50)
        & (df["ICI_first"] >= 0.20)
        & (df["ICI_first"] <= 2.50)
        & (df["duration"] > 0.0)
    ].copy()
    df["ln_dur"] = np.log(df["duration"])
    df["ln_ici_med"] = np.log(df["ICI_med"])
    df["ln_accel"] = np.log(df["ICI_first"]) - df["ln_ici_med"]
    df["y"] = (df["nextLabel"] == "BUZZ").astype(float)
    df["day_cluster"] = df["ind"].astype(str).str.strip().str.rstrip("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    return df.reset_index(drop=True)


def sigmoid(z: np.ndarray) -> np.ndarray:
    return np.where(z >= 0, 1.0 / (1.0 + np.exp(-z)), np.exp(z) / (1.0 + np.exp(z)))


def fit_logistic_ridge_nr(X: np.ndarray, y: np.ndarray, lam: float = LAMBDA) -> np.ndarray:
    """Newton-Raphson fit for L2-regularized logistic regression with unpenalized intercept."""
    n, p = X.shape
    Xb = np.column_stack([np.ones(n), X])
    w = np.zeros(p + 1, dtype=float)
    reg = np.diag([0.0] + [lam] * p)
    for _ in range(50):
        pr = sigmoid(Xb @ w)
        grad = Xb.T @ (pr - y) + reg @ w
        W = np.clip(pr * (1.0 - pr), 1e-12, 0.25)
        H = (Xb.T * W) @ Xb + reg
        step = np.linalg.solve(H, grad)
        w -= step
        if float(np.max(np.abs(step))) < 1e-11:
            break
    return w


def log_loss(y: np.ndarray, p: np.ndarray) -> float:
    p = np.clip(p, 1e-15, 1.0 - 1e-15)
    return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))


def auroc(y: np.ndarray, score: np.ndarray) -> float:
    pos = score[y == 1.0]
    neg = score[y == 0.0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    # Mann-Whitney U with exact tie handling
    diff = pos[:, None] - neg[None, :]
    return float((np.sum(diff > 0) + 0.5 * np.sum(diff == 0)) / (len(pos) * len(neg)))


def sign_flip_p(vals: np.ndarray, seed: int = SEED, n_perm: int = N_PERM) -> float:
    n = len(vals)
    obs = abs(float(np.mean(vals)))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_perm, n))
    means = np.abs(signs @ vals / n)
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_perm + 1))


def boot_ci(vals: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT) -> tuple[float, float]:
    n = len(vals)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return (float(lo), float(hi))


def eval_lodo(df: pd.DataFrame, base_cols: list[str], full_cols: list[str]) -> dict:
    clusters = sorted(df["day_cluster"].unique())
    fold_rows = []
    all_y, all_p0, all_p1 = [], [], []

    for cl in clusters:
        tr = df[df["day_cluster"] != cl]
        te = df[df["day_cluster"] == cl]
        y_tr = tr["y"].to_numpy(dtype=float)
        y_te = te["y"].to_numpy(dtype=float)

        def fit_pred(cols: list[str]) -> np.ndarray:
            Xtr = tr[cols].to_numpy(dtype=float)
            Xte = te[cols].to_numpy(dtype=float)
            mu = np.mean(Xtr, axis=0)
            sd = np.std(Xtr, axis=0)
            sd = np.where(sd == 0.0, 1.0, sd)
            w = fit_logistic_ridge_nr((Xtr - mu) / sd, y_tr, LAMBDA)
            Xte_b = np.column_stack([np.ones(len(Xte)), (Xte - mu) / sd])
            return sigmoid(Xte_b @ w)

        p0 = fit_pred(base_cols)
        p1 = fit_pred(full_cols)
        ll0 = log_loss(y_te, p0)
        ll1 = log_loss(y_te, p1)
        auc0 = auroc(y_te, p0)
        auc1 = auroc(y_te, p1)
        fold_rows.append(
            {
                "cluster": cl,
                "n": int(len(te)),
                "n_buzz": int(np.sum(y_te)),
                "ll_base": ll0,
                "ll_full": ll1,
                "dll": ll0 - ll1,
                "auc_base": auc0,
                "auc_full": auc1,
                "dauc": auc1 - auc0,
            }
        )
        all_y.append(y_te)
        all_p0.append(p0)
        all_p1.append(p1)

    dlls = np.array([r["dll"] for r in fold_rows], dtype=float)
    daucs = np.array([r["dauc"] for r in fold_rows], dtype=float)
    lo, hi = boot_ci(dlls)
    y_cat = np.concatenate(all_y)
    p0_cat = np.concatenate(all_p0)
    p1_cat = np.concatenate(all_p1)

    return {
        "n_clusters": int(len(clusters)),
        "equal_day_ll_base": float(np.mean([r["ll_base"] for r in fold_rows])),
        "equal_day_ll_full": float(np.mean([r["ll_full"] for r in fold_rows])),
        "equal_day_dll": float(np.mean(dlls)),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_signflip": sign_flip_p(dlls),
        "n_pos_clusters": int(np.sum(dlls > 0)),
        "n_neg_clusters": int(np.sum(dlls < 0)),
        "pooled_ll_base": log_loss(y_cat, p0_cat),
        "pooled_ll_full": log_loss(y_cat, p1_cat),
        "pooled_dll": log_loss(y_cat, p0_cat) - log_loss(y_cat, p1_cat),
        "equal_day_auc_base": float(np.mean([r["auc_base"] for r in fold_rows])),
        "equal_day_auc_full": float(np.mean([r["auc_full"] for r in fold_rows])),
        "equal_day_dauc": float(np.mean(daucs)),
        "folds": fold_rows,
    }


def run_self_test() -> None:
    rng = np.random.default_rng(77)
    n = 1500
    clusters = np.repeat([f"c{i}" for i in range(15)], 100)
    kin = rng.normal(0, 1, size=(n, 2))
    ac_sig = rng.normal(0, 1, size=n)
    ac_noise = rng.normal(0, 1, size=n)
    p_true = sigmoid(-0.5 + 0.8 * kin[:, 0] + 1.2 * ac_sig)
    y = (rng.uniform(0, 1, size=n) < p_true).astype(float)
    sdf = pd.DataFrame(
        {"day_cluster": clusters, "k1": kin[:, 0], "k2": kin[:, 1], "ac_sig": ac_sig, "ac_noise": ac_noise, "y": y}
    )
    r_noise = eval_lodo(sdf, ["k1", "k2"], ["k1", "k2", "ac_noise"])
    r_sig = eval_lodo(sdf, ["k1", "k2"], ["k1", "k2", "ac_sig"])
    assert abs(r_noise["equal_day_dll"]) < 0.01, f"Noise dll too large: {r_noise['equal_day_dll']}"
    assert r_sig["equal_day_dll"] > 0.05, f"Signal dll too small: {r_sig['equal_day_dll']}"
    print(f"SELF-TEST PASS: noise dLL={r_noise['equal_day_dll']:+.5f}, signal dLL={r_sig['equal_day_dll']:+.5f}")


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

    p = verify_input(args.data_dir)
    df = load_data(p, pre_sonar_only=True)
    df_all_bp = load_data(p, pre_sonar_only=False)

    # Full-sample standardized coefficients for interpretation (pre-exposure primary cohort)
    X_all = df[KIN_COLS + AC_COLS].to_numpy(dtype=float)
    mu = np.mean(X_all, axis=0)
    sd = np.std(X_all, axis=0)
    w_all = fit_logistic_ridge_nr((X_all - mu) / sd, df["y"].to_numpy(dtype=float), LAMBDA)
    coef_map = {col: float(w_all[i + 1]) for i, col in enumerate(KIN_COLS + AC_COLS)}

    # Post hoc previous-buzz history controls on pre-exposure cohort
    df_hist = df[df["has_prev"]].copy().reset_index(drop=True)
    hist_cols = KIN_COLS + ["prev_is_buzz", "ln_prev_gap"]
    df_nobuzz = df[df["prev_is_buzz"] == 0.0].copy().reset_index(drop=True)

    results = {
        "counts": {
            "n_trains": int(len(df)),
            "n_buzz": int(df["y"].sum()),
            "n_rc": int(len(df) - df["y"].sum()),
            "n_tags": int(df["ind"].nunique()),
            "n_day_clusters": int(df["day_cluster"].nunique()),
        },
        "primary_kin_vs_full": eval_lodo(df, KIN_COLS, KIN_COLS + AC_COLS),
        "guard_timing_only": eval_lodo(df, KIN_COLS, KIN_COLS + ["ln_ici_med", "ln_accel"]),
        "ablation_pace_only": eval_lodo(df, KIN_COLS, KIN_COLS + ["ln_ici_med"]),
        "ablation_accel_only": eval_lodo(df, KIN_COLS, KIN_COLS + ["ln_accel"]),
        "ablation_level_only": eval_lodo(df, KIN_COLS, KIN_COLS + ["zpeak0"]),
        "guard_no_duration_full": eval_lodo(df, KIN_COLS[:-1], KIN_COLS[:-1] + AC_COLS),
        "guard_no_duration_timing": eval_lodo(df, KIN_COLS[:-1], KIN_COLS[:-1] + ["ln_ici_med", "ln_accel"]),
        "posthoc_prev_buzz_history_full": eval_lodo(df_hist, hist_cols, hist_cols + AC_COLS),
        "posthoc_prev_buzz_history_accel": eval_lodo(df_hist, hist_cols, hist_cols + ["ln_accel"]),
        "posthoc_non_post_buzz_accel": eval_lodo(df_nobuzz, KIN_COLS, KIN_COLS + ["ln_accel"]),
        "posthoc_non_post_buzz_n": int(len(df_nobuzz)),
        "all_bp_rows_counts": {
            "n_trains": int(len(df_all_bp)),
            "n_buzz": int(df_all_bp["y"].sum()),
            "n_tags": int(df_all_bp["ind"].nunique()),
            "n_day_clusters": int(df_all_bp["day_cluster"].nunique()),
        },
        "all_bp_rows_primary": eval_lodo(df_all_bp, KIN_COLS, KIN_COLS + AC_COLS),
        "all_bp_rows_accel_only": eval_lodo(df_all_bp, KIN_COLS, KIN_COLS + ["ln_accel"]),
        "full_sample_std_coefs": coef_map,
    }
    # Print compact summary without per-fold clutter
    compact = {k: ({kk: vv for kk, vv in v.items() if kk != "folds"} if isinstance(v, dict) else v) for k, v in results.items()}
    print(json.dumps(compact, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
