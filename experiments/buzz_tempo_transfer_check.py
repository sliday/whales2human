"""Strictly blind independent verifier for T-1400 (buzz-tempo-transfer-plan.md).

Implements the frozen plan from scratch using an independent numerical ridge
formulation (augmented SVD least squares via np.linalg.lstsq, cross-checked
against QR decomposition) with zero normal-equation solves.
"""
from __future__ import annotations

import argparse
import bisect
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
import hashlib
import io
import math
from pathlib import Path
from statistics import median
import zipfile

import numpy as np
from scipy.io import loadmat

SEED = 20261222
N_BOOT = 10_000
N_ROT = 1_999
RIDGE_LAMBDA = 0.01

PAIRED_NORWAY_TAGS = frozenset({
    "sw05_199a", "sw05_199b", "sw05_199c",
    "sw17_182a", "sw17_182b",
    "sw17_186a", "sw17_186b",
})


# ---------------------------------------------------------------------------
# 1. Input integrity
# ---------------------------------------------------------------------------

def verify_checksums(root: Path, sha_file: Path) -> None:
    lines = [ln.strip() for ln in sha_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(lines) != 8:
        raise ValueError(f"Expected 8 SHA-256 lines in {sha_file}, got {len(lines)}")
    for line in lines:
        expected, rel = line.split()
        target = root / rel
        if not target.is_file():
            raise FileNotFoundError(f"Missing pinned input: {target}")
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {rel}: expected {expected}, got {actual}")
    print(f"[CHECKSUMS] Verified all {len(lines)} pinned SHA-256 digests OK.")


# ---------------------------------------------------------------------------
# 2. Independent numerical ridge solver (SVD + QR cross-check) & metrics
# ---------------------------------------------------------------------------

def group_weights(groups: list | np.ndarray) -> np.ndarray:
    counts = Counter(groups)
    n_groups = len(counts)
    return np.array([1.0 / (n_groups * counts[g]) for g in groups], dtype=float)


def group_indices(groups: list | np.ndarray) -> dict:
    out = defaultdict(list)
    for idx, g in enumerate(groups):
        out[g].append(idx)
    return dict(out)


@dataclass(frozen=True)
class RidgeModel:
    features: tuple[str, ...]
    mu: np.ndarray          # (p,)
    sd: np.ndarray          # (p,)
    beta_z: np.ndarray      # (p, k_targets)
    slope: np.ndarray       # (p, k_targets) = beta_z / sd[:, None]
    intercept: np.ndarray   # (k_targets,)

    def raw_linear(self, rows: list[dict]) -> np.ndarray:
        if not self.features:
            return np.broadcast_to(self.intercept, (len(rows), len(self.intercept))).copy()
        x = np.array([[r[f] for f in self.features] for r in rows], dtype=float)
        return (x - self.mu) @ self.slope + self.intercept

    def predict(self, rows: list[dict]) -> np.ndarray:
        lin = self.raw_linear(rows)
        # col 0: log1p(pause) clipped at [0, inf); col 1: binary (>6s) clipped at [0, 1]
        out = lin.copy()
        out[:, 0] = np.maximum(0.0, out[:, 0])
        if out.shape[1] > 1:
            out[:, 1] = np.clip(out[:, 1], 0.0, 1.0)
        return out


def fit_ridge_svd(
    rows: list[dict],
    features: tuple[str, ...],
    target_key: str = "pause",
    group_key: str = "group",
    lam: float = RIDGE_LAMBDA,
) -> RidgeModel:
    w = group_weights([r[group_key] for r in rows])
    y_sec = np.array([r[target_key] for r in rows], dtype=float)
    targets = np.column_stack([np.log1p(y_sec), (y_sec > 6.0).astype(float)])
    intercept = w @ targets
    p = len(features)
    if p == 0:
        return RidgeModel(
            features=(),
            mu=np.zeros(0),
            sd=np.ones(0),
            beta_z=np.zeros((0, 2)),
            slope=np.zeros((0, 2)),
            intercept=intercept,
        )

    x = np.array([[r[f] for f in features] for r in rows], dtype=float)
    mu = w @ x
    var = w @ ((x - mu) ** 2)
    sd = np.sqrt(var)
    if np.any(sd <= 0.0):
        bad = [features[i] for i in range(p) if sd[i] <= 0.0]
        raise ValueError(f"Zero variance training predictor(s): {bad}")
    z = (x - mu) / sd

    # Augmented least-squares formulation: min || [sqrt(W) Z; sqrt(lam) I] b - [sqrt(W)(y - ybar); 0] ||_2^2
    sw = np.sqrt(w)
    a_aug = np.vstack([z * sw[:, None], math.sqrt(lam) * np.eye(p)])
    b_aug = np.vstack([(targets - intercept) * sw[:, None], np.zeros((p, 2))])

    # Primary independent solver: SVD via np.linalg.lstsq
    beta_svd, _, _, _ = np.linalg.lstsq(a_aug, b_aug, rcond=None)

    # Internal independent cross-check: reduced QR + triangular solve
    q_mat, r_mat = np.linalg.qr(a_aug, mode="reduced")
    beta_qr = np.linalg.solve(r_mat, q_mat.T @ b_aug)
    if float(np.max(np.abs(beta_svd - beta_qr))) > 1e-11:
        raise RuntimeError("SVD and QR ridge solutions diverged")

    slope = beta_svd / sd[:, None]
    return RidgeModel(
        features=features,
        mu=mu,
        sd=sd,
        beta_z=beta_svd,
        slope=slope,
        intercept=intercept,
    )


def compute_errors(y_sec: np.ndarray, pred: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    y_log = np.log1p(y_sec)
    mse = (y_log - pred[:, 0]) ** 2
    mae = np.abs(np.expm1(pred[:, 0]) - y_sec)
    brier = ((y_sec > 6.0).astype(float) - pred[:, 1]) ** 2
    return mse, mae, brier


def group_bootstrap_ci(
    group_base: np.ndarray,
    group_gain: np.ndarray,
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> tuple[tuple[float, float], tuple[float, float]]:
    g = len(group_gain)
    rng = np.random.default_rng(seed)
    idx = rng.integers(g, size=(n_boot, g))
    bg = group_gain[idx].mean(axis=1)
    bb = group_base[idx].mean(axis=1)
    brel = 100.0 * bg / bb
    ci_abs = (float(np.quantile(bg, 0.025)), float(np.quantile(bg, 0.975)))
    ci_rel = (float(np.quantile(brel, 0.025)), float(np.quantile(brel, 0.975)))
    return ci_abs, ci_rel


def paired_delta_bootstrap_ci(
    group_delta: np.ndarray,
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> tuple[float, float]:
    g = len(group_delta)
    rng = np.random.default_rng(seed)
    idx = rng.integers(g, size=(n_boot, g))
    bd = group_delta[idx].mean(axis=1)
    return (float(np.quantile(bd, 0.025)), float(np.quantile(bd, 0.975)))


def within_dive_rotation(
    rows: list[dict],
    fixed_lin: np.ndarray,
    slope_per_row: np.ndarray,
    rate_key: str,
    target_key: str = "pause",
    group_key: str = "group",
    dive_key: str = "dive",
    order_key: str = "order_sort",
    n_rot: int = N_ROT,
    seed: int = SEED,
) -> tuple[float, int, float]:
    w = group_weights([r[group_key] for r in rows])
    y_log = np.log1p(np.array([r[target_key] for r in rows], dtype=float))
    rates = np.array([r[rate_key] for r in rows], dtype=float)
    obs_loss = float(w @ (np.maximum(0.0, fixed_lin) - y_log) ** 2)

    dives = group_indices([r[dive_key] for r in rows])
    rng = np.random.default_rng(seed)
    null_losses = np.zeros(n_rot, dtype=float)

    for d_id in sorted(dives):
        ix = dives[d_id]
        order = sorted(ix, key=lambda i: rows[i][order_key])
        m = len(order)
        v = rates[order]
        f0 = fixed_lin[order]
        sl = slope_per_row[order]
        wo = w[order]
        yo = y_log[order]
        costs = np.empty(m, dtype=float)
        for s in range(m):
            z = f0 + (np.roll(v, s) - v) * sl
            costs[s] = float(wo @ (np.maximum(0.0, z) - yo) ** 2)
        shifts = rng.integers(m, size=n_rot)
        null_losses += costs[shifts]

    hits = 1 + int(np.sum(null_losses <= obs_loss + 1e-12))
    pval = hits / (n_rot + 1)
    return pval, hits, float(null_losses.mean())


def summarize_predictions(
    rows: list[dict],
    pred_base: np.ndarray,
    pred_full: np.ndarray,
    fixed_full_lin: np.ndarray,
    slope_per_row: np.ndarray,
    rate_key: str,
    target_key: str = "pause",
    group_key: str = "group",
    dive_key: str = "dive",
    order_key: str = "order_sort",
    n_boot: int = N_BOOT,
    n_rot: int = N_ROT,
    seed: int = SEED,
) -> dict:
    y_sec = np.array([r[target_key] for r in rows], dtype=float)
    w = group_weights([r[group_key] for r in rows])
    mse_b, mae_b, bri_b = compute_errors(y_sec, pred_base)
    mse_f, mae_f, bri_f = compute_errors(y_sec, pred_full)

    eq_base = float(w @ mse_b)
    eq_full = float(w @ mse_f)
    eq_gain = eq_base - eq_full
    rel_pct = 100.0 * eq_gain / eq_base if eq_base > 0 else math.nan

    pooled_base = float(mse_b.mean())
    pooled_full = float(mse_f.mean())
    pooled_gain = pooled_base - pooled_full
    pooled_rel = 100.0 * pooled_gain / pooled_base if pooled_base > 0 else math.nan

    mae_base = float(w @ mae_b)
    mae_full = float(w @ mae_f)
    brier_base = float(w @ bri_b)
    brier_full = float(w @ bri_f)

    groups = group_indices([r[group_key] for r in rows])
    g_names = sorted(groups)
    g_base = np.array([mse_b[groups[g]].mean() for g in g_names], dtype=float)
    g_full = np.array([mse_f[groups[g]].mean() for g in g_names], dtype=float)
    g_gain = g_base - g_full
    wins = int(np.sum(g_gain > 0))
    n_groups = len(g_names)
    n_dives = len({r[dive_key] for r in rows})

    if n_groups > 1:
        l1o = (g_gain.sum() - g_gain) / (n_groups - 1)
        l1o_min = float(l1o.min())
        l1o_max = float(l1o.max())
        l1o_drop_min_group = g_names[int(np.argmin(l1o))]
        l1o_drop_max_group = g_names[int(np.argmax(l1o))]
        ci_abs, ci_rel = group_bootstrap_ci(g_base, g_gain, n_boot=n_boot, seed=seed)
    else:
        l1o_min = l1o_max = math.nan
        l1o_drop_min_group = None
        l1o_drop_max_group = None
        ci_abs = (math.nan, math.nan)
        ci_rel = (math.nan, math.nan)

    rot_p, rot_hits, rot_null_mean = within_dive_rotation(
        rows=rows,
        fixed_lin=fixed_full_lin,
        slope_per_row=slope_per_row,
        rate_key=rate_key,
        target_key=target_key,
        group_key=group_key,
        dive_key=dive_key,
        order_key=order_key,
        n_rot=n_rot,
        seed=seed,
    )

    return dict(
        n=len(rows),
        n_groups=n_groups,
        n_dives=n_dives,
        eq_base=eq_base,
        eq_full=eq_full,
        eq_gain=eq_gain,
        rel_pct=rel_pct,
        pooled_base=pooled_base,
        pooled_full=pooled_full,
        pooled_gain=pooled_gain,
        pooled_rel=pooled_rel,
        mae_base=mae_base,
        mae_full=mae_full,
        brier_base=brier_base,
        brier_full=brier_full,
        wins=wins,
        ci_abs=ci_abs,
        ci_rel=ci_rel,
        l1o_min=l1o_min,
        l1o_max=l1o_max,
        l1o_drop_min_group=l1o_drop_min_group,
        l1o_drop_max_group=l1o_drop_max_group,
        rot_p=rot_p,
        rot_hits=rot_hits,
        rot_null_mean=rot_null_mean,
        slope_mean=float(slope_per_row.mean()),
        group_names=g_names,
        group_gain=g_gain,
        group_base=g_base,
    )


def eval_transfer(
    train_rows: list[dict],
    test_rows: list[dict],
    base_feats: tuple[str, ...],
    rate_key: str,
    target_key: str = "pause",
    train_target_key: str | None = None,
    n_boot: int = N_BOOT,
    n_rot: int = N_ROT,
    seed: int = SEED,
) -> tuple[dict, RidgeModel, RidgeModel]:
    tk_tr = target_key if train_target_key is None else train_target_key
    m_base = fit_ridge_svd(train_rows, base_feats, target_key=tk_tr)
    m_full = fit_ridge_svd(train_rows, base_feats + (rate_key,), target_key=tk_tr)
    p_base = m_base.predict(test_rows)
    p_full = m_full.predict(test_rows)
    fixed_lin = m_full.raw_linear(test_rows)[:, 0]
    slopes = np.full(len(test_rows), float(m_full.slope[-1, 0]), dtype=float)
    res = summarize_predictions(
        rows=test_rows,
        pred_base=p_base,
        pred_full=p_full,
        fixed_full_lin=fixed_lin,
        slope_per_row=slopes,
        rate_key=rate_key,
        target_key=target_key,
        n_boot=n_boot,
        n_rot=n_rot,
        seed=seed,
    )
    res["beta_z_rate"] = float(m_full.beta_z[-1, 0])
    res["slope_rate"] = float(m_full.slope[-1, 0])
    return res, m_base, m_full


def eval_loo(
    rows: list[dict],
    base_feats: tuple[str, ...],
    rate_key: str,
    target_key: str = "pause",
    group_key: str = "group",
    n_boot: int = N_BOOT,
    n_rot: int = N_ROT,
    seed: int = SEED,
) -> tuple[dict, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = len(rows)
    pred_base = np.empty((n, 2), dtype=float)
    pred_full = np.empty((n, 2), dtype=float)
    fixed_lin = np.empty(n, dtype=float)
    slopes = np.empty(n, dtype=float)
    fold_slopes = []

    groups = group_indices([r[group_key] for r in rows])
    for g in sorted(groups):
        test_ix = groups[g]
        test_set = set(test_ix)
        tr_rows = [rows[i] for i in range(n) if i not in test_set]
        te_rows = [rows[i] for i in test_ix]
        mb = fit_ridge_svd(tr_rows, base_feats, target_key=target_key, group_key=group_key)
        mf = fit_ridge_svd(tr_rows, base_feats + (rate_key,), target_key=target_key, group_key=group_key)
        pred_base[test_ix] = mb.predict(te_rows)
        pred_full[test_ix] = mf.predict(te_rows)
        fixed_lin[test_ix] = mf.raw_linear(te_rows)[:, 0]
        sl = float(mf.slope[-1, 0])
        slopes[test_ix] = sl
        fold_slopes.append(sl)

    res = summarize_predictions(
        rows=rows,
        pred_base=pred_base,
        pred_full=pred_full,
        fixed_full_lin=fixed_lin,
        slope_per_row=slopes,
        rate_key=rate_key,
        target_key=target_key,
        group_key=group_key,
        n_boot=n_boot,
        n_rot=n_rot,
        seed=seed,
    )
    res["slope_rate_mean_folds"] = float(np.mean(fold_slopes))
    res["slope_rate_min_fold"] = float(np.min(fold_slopes))
    res["slope_rate_max_fold"] = float(np.max(fold_slopes))
    return res, pred_base, pred_full, fixed_lin, slopes


def eval_placebo_transfer(
    train_pairs: list[dict],
    test_pairs: list[dict],
    base_feats: tuple[str, ...],
    rate_key: str,
    fwd_key: str = "pause",
    bwd_key: str = "prior_pause",
    group_key: str = "group",
    fixed_forward_model: bool = False,
) -> dict:
    # Forward: fit on train_pairs predicting fwd_key, score on test_pairs predicting fwd_key
    mb_fwd = fit_ridge_svd(train_pairs, base_feats, target_key=fwd_key, group_key=group_key)
    mf_fwd = fit_ridge_svd(train_pairs, base_feats + (rate_key,), target_key=fwd_key, group_key=group_key)

    if fixed_forward_model:
        mb_bwd, mf_bwd = mb_fwd, mf_fwd
    else:
        mb_bwd = fit_ridge_svd(train_pairs, base_feats, target_key=bwd_key, group_key=group_key)
        mf_bwd = fit_ridge_svd(train_pairs, base_feats + (rate_key,), target_key=bwd_key, group_key=group_key)

    y_fwd = np.log1p(np.array([r[fwd_key] for r in test_pairs], dtype=float))
    y_bwd = np.log1p(np.array([r[bwd_key] for r in test_pairs], dtype=float))

    err_b_fwd = (y_fwd - mb_fwd.predict(test_pairs)[:, 0]) ** 2
    err_f_fwd = (y_fwd - mf_fwd.predict(test_pairs)[:, 0]) ** 2
    err_b_bwd = (y_bwd - mb_bwd.predict(test_pairs)[:, 0]) ** 2
    err_f_bwd = (y_bwd - mf_bwd.predict(test_pairs)[:, 0]) ** 2

    groups = group_indices([r[group_key] for r in test_pairs])
    g_names = sorted(groups)
    g_fwd = np.array([(err_b_fwd[groups[g]] - err_f_fwd[groups[g]]).mean() for g in g_names])
    g_bwd = np.array([(err_b_bwd[groups[g]] - err_f_bwd[groups[g]]).mean() for g in g_names])
    g_base_fwd = np.array([err_b_fwd[groups[g]].mean() for g in g_names])
    g_base_bwd = np.array([err_b_bwd[groups[g]].mean() for g in g_names])
    g_delta = g_fwd - g_bwd

    gain_fwd = float(g_fwd.mean())
    gain_bwd = float(g_bwd.mean())
    delta = float(g_delta.mean())
    ci_delta = paired_delta_bootstrap_ci(g_delta) if len(g_names) > 1 else (math.nan, math.nan)
    return dict(
        n_pairs=len(test_pairs),
        n_groups=len(g_names),
        gain_fwd=gain_fwd,
        rel_fwd=100.0 * gain_fwd / float(g_base_fwd.mean()),
        gain_bwd=gain_bwd,
        rel_bwd=100.0 * gain_bwd / float(g_base_bwd.mean()),
        delta=delta,
        ci_delta=ci_delta,
        slope_fwd=float(mf_fwd.slope[-1, 0]),
        slope_bwd=float(mf_bwd.slope[-1, 0]),
    )


def eval_placebo_loo(
    pair_rows: list[dict],
    base_feats: tuple[str, ...],
    rate_key: str,
    fwd_key: str = "pause",
    bwd_key: str = "prior_pause",
    group_key: str = "group",
    fixed_forward_model: bool = False,
) -> dict:
    n = len(pair_rows)
    pf_b = np.empty(n, dtype=float)
    pf_f = np.empty(n, dtype=float)
    pb_b = np.empty(n, dtype=float)
    pb_f = np.empty(n, dtype=float)

    groups = group_indices([r[group_key] for r in pair_rows])
    g_names = sorted(groups)
    for g in g_names:
        te_ix = groups[g]
        te_set = set(te_ix)
        tr = [pair_rows[i] for i in range(n) if i not in te_set]
        te = [pair_rows[i] for i in te_ix]
        mb_fwd = fit_ridge_svd(tr, base_feats, target_key=fwd_key, group_key=group_key)
        mf_fwd = fit_ridge_svd(tr, base_feats + (rate_key,), target_key=fwd_key, group_key=group_key)
        pf_b[te_ix] = mb_fwd.predict(te)[:, 0]
        pf_f[te_ix] = mf_fwd.predict(te)[:, 0]
        if fixed_forward_model:
            pb_b[te_ix] = pf_b[te_ix]
            pb_f[te_ix] = pf_f[te_ix]
        else:
            mb_bwd = fit_ridge_svd(tr, base_feats, target_key=bwd_key, group_key=group_key)
            mf_bwd = fit_ridge_svd(tr, base_feats + (rate_key,), target_key=bwd_key, group_key=group_key)
            pb_b[te_ix] = mb_bwd.predict(te)[:, 0]
            pb_f[te_ix] = mf_bwd.predict(te)[:, 0]

    y_fwd = np.log1p(np.array([r[fwd_key] for r in pair_rows], dtype=float))
    y_bwd = np.log1p(np.array([r[bwd_key] for r in pair_rows], dtype=float))
    err_b_fwd = (y_fwd - pf_b) ** 2
    err_f_fwd = (y_fwd - pf_f) ** 2
    err_b_bwd = (y_bwd - pb_b) ** 2
    err_f_bwd = (y_bwd - pb_f) ** 2

    g_fwd = np.array([(err_b_fwd[groups[g]] - err_f_fwd[groups[g]]).mean() for g in g_names])
    g_bwd = np.array([(err_b_bwd[groups[g]] - err_f_bwd[groups[g]]).mean() for g in g_names])
    g_base_fwd = np.array([err_b_fwd[groups[g]].mean() for g in g_names])
    g_base_bwd = np.array([err_b_bwd[groups[g]].mean() for g in g_names])
    g_delta = g_fwd - g_bwd
    ci_delta = paired_delta_bootstrap_ci(g_delta) if len(g_names) > 1 else (math.nan, math.nan)
    return dict(
        n_pairs=n,
        n_groups=len(g_names),
        gain_fwd=float(g_fwd.mean()),
        rel_fwd=100.0 * float(g_fwd.mean()) / float(g_base_fwd.mean()),
        gain_bwd=float(g_bwd.mean()),
        rel_bwd=100.0 * float(g_bwd.mean()) / float(g_base_bwd.mean()),
        delta=float(g_delta.mean()),
        ci_delta=ci_delta,
    )


def print_summary(label: str, r: dict) -> None:
    print(
        f"  {label}: N={r['n']}, groups={r['n_groups']}, dives={r['n_dives']} | "
        f"eqMSE {r['eq_base']:.6f} -> {r['eq_full']:.6f} "
        f"(gain={r['eq_gain']:+.6f}, rel={r['rel_pct']:+.2f}%) | "
        f"pooled {r['pooled_base']:.6f} -> {r['pooled_full']:.6f} ({r['pooled_rel']:+.2f}%)"
    )
    print(
        f"    MAE(s) {r['mae_base']:.4f}->{r['mae_full']:.4f} | "
        f"Brier(>6s) {r['brier_base']:.6f}->{r['brier_full']:.6f} | "
        f"wins={r['wins']}/{r['n_groups']} | slope={r['slope_mean']:+.6f}"
    )
    print(
        f"    95% boot CI abs=[{r['ci_abs'][0]:+.6f}, {r['ci_abs'][1]:+.6f}] "
        f"rel=[{r['ci_rel'][0]:+.2f}%, {r['ci_rel'][1]:+.2f}%] | "
        f"L1O=[{r['l1o_min']:+.6f}, {r['l1o_max']:+.6f}] (drop_min={r['l1o_drop_min_group']}, drop_max={r['l1o_drop_max_group']}) | "
        f"rot p={r['rot_p']:.4f} ({r['rot_hits']}/{N_ROT + 1})"
    )


def print_placebo(label: str, p: dict) -> None:
    print(
        f"  {label}: n_pairs={p['n_pairs']}, groups={p['n_groups']} | "
        f"gain_fwd={p['gain_fwd']:+.6f} ({p['rel_fwd']:+.2f}%) | "
        f"gain_bwd={p['gain_bwd']:+.6f} ({p['rel_bwd']:+.2f}%) | "
        f"Delta={p['delta']:+.6f} 95%CI=[{p['ci_delta'][0]:+.6f}, {p['ci_delta'][1]:+.6f}]"
    )


# ---------------------------------------------------------------------------
# 3. Online causal finite-state detector (zero lookahead past t_fire)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class OnlineTrigger:
    buzz_start_idx: int
    next_click_idx: int
    t_start: float
    t_last: float
    t_fire: float
    duration_on: float
    rate_on: float
    log_rate_on: float
    log_duration_on: float


def run_online_detector(
    times: np.ndarray,
    g_buzz: float = 0.25,
    k_min: int = 10,
    tau: float = 0.50,
    allow_zero_gaps: bool = False,
) -> list[OnlineTrigger]:
    n = len(times)
    if n < 2:
        return []
    state = 0  # 0=IDLE, 1=ACTIVE
    streak = 0
    buzz_start_idx: int | None = None
    triggers: list[OnlineTrigger] = []

    for j in range(1, n):
        gap = float(times[j] - times[j - 1])
        if gap < 0.0:
            raise ValueError("Click stream is not sorted")
        if state == 0:
            if gap < g_buzz:
                if streak == 0:
                    buzz_start_idx = j - 1
                streak += 1
                if streak >= k_min:
                    state = 1
            else:
                streak = 0
                buzz_start_idx = None
        else:
            if gap >= tau:
                assert buzz_start_idx is not None
                seg = times[buzz_start_idx:j]
                diffs = np.diff(seg)
                if not allow_zero_gaps and np.any(diffs <= 0.0):
                    raise ValueError("Non-strictly increasing clicks inside active buzz")
                with np.errstate(divide="ignore"):
                    rate_on = float(np.median(1.0 / diffs))
                dur_on = float(seg[-1] - seg[0])
                t_fire = float(times[j - 1]) + tau
                if dur_on > 0.0 and math.isfinite(rate_on) and rate_on > 0.0:
                    triggers.append(
                        OnlineTrigger(
                            buzz_start_idx=buzz_start_idx,
                            next_click_idx=j,
                            t_start=float(seg[0]),
                            t_last=float(seg[-1]),
                            t_fire=t_fire,
                            duration_on=dur_on,
                            rate_on=rate_on,
                            log_rate_on=math.log(rate_on),
                            log_duration_on=math.log(dur_on),
                        )
                    )
                state = 0
                streak = 0
                buzz_start_idx = None
    return triggers


# ---------------------------------------------------------------------------
# 4. Pre-scoring synthetic self-tests (Plan Section 6)
# ---------------------------------------------------------------------------

def run_synthetic_self_tests() -> None:
    print("\n=== PRE-SCORING SYNTHETIC SELF-TESTS (Section 6) ===")

    # 1. Online causality invariance
    t_base = np.concatenate([
        np.cumsum(np.full(15, 0.02)),            # fast buzz 0.02..0.30
        [0.30 + 0.80],                           # gap 0.80 >= 0.50 -> fires at 0.30 + 0.50 = 0.80
        1.10 + np.cumsum(np.full(12, 0.03)),     # later clicks after t_fire
        [2.50],
    ])
    tr_a = run_online_detector(t_base, g_buzz=0.25, k_min=10, tau=0.50)
    t_pert = t_base.copy()
    # Perturb every click strictly after t_fire (0.80): change 1.10 -> 0.85, scramble later clicks
    t_pert[15:] = np.array([0.85, 0.90, 0.91, 0.92, 0.93, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99, 1.00, 1.01, 9.99])
    tr_b = run_online_detector(t_pert, g_buzz=0.25, k_min=10, tau=0.50)
    assert tr_a[0] == tr_b[0], f"Causality violation: {tr_a[0]} != {tr_b[0]}"
    print("  [PASS] 1. Online causality invariance (bit-for-bit identical trigger & features).")

    # 2. Premature-closure accounting
    seg1 = np.arange(12, dtype=float) * 0.02                # 0.00 .. 0.22
    seg2 = 0.22 + 0.60 + np.arange(12, dtype=float) * 0.015  # internal gap 0.60 >= 0.50; 0.82 .. 0.985
    t_reg = seg2[-1] + 2.00                                  # clean end gap 2.00 >= 0.50
    stream = np.concatenate([seg1, seg2, [t_reg]])
    tr = run_online_detector(stream, g_buzz=0.25, k_min=10, tau=0.50)
    assert len(tr) == 2
    # Premature trigger at 0.22 + 0.50 = 0.72
    assert abs(tr[0].t_fire - 0.72) < 1e-12
    assert tr[0].next_click_idx == 12
    p_rem_any_0 = float(stream[tr[0].next_click_idx] - tr[0].t_fire)
    p_rem_reg_0 = float(t_reg - tr[0].t_fire)
    assert abs(p_rem_any_0 - 0.10) < 1e-12
    assert abs(p_rem_reg_0 - (t_reg - 0.72)) < 1e-12
    # Clean trigger at 0.985 + 0.50 = 1.485
    assert abs(tr[1].t_fire - (seg2[-1] + 0.50)) < 1e-12
    assert tr[1].next_click_idx == len(stream) - 1
    assert abs((t_reg - tr[1].t_fire) - 1.50) < 1e-12
    print("  [PASS] 2. Premature-closure accounting (exact t_fire, P_rem_reg, P_rem_any).")

    # Helper to build synthetic worlds A, B, C
    def make_world(kind: str, seed_w: int) -> list[dict]:
        rng = np.random.default_rng(seed_w)
        rows = []
        for g in range(20):
            for d in range(8):
                dive_id = f"G{g:02d}_D{d:02d}"
                z_dive = rng.normal(0.0, 0.8)  # shared dive latent factor
                for k in range(1, 16):
                    dur = rng.normal(2.0, 0.4)
                    dep = rng.normal(500.0, 100.0)
                    if kind == "A":
                        rate = rng.normal(3.5, 0.4)
                        y_log = max(0.0, 1.8 - 0.65 * (rate - 3.5) + 0.2 * dur + rng.normal(0.0, 0.35))
                    elif kind == "B":
                        rate = 3.5 + 0.6 * z_dive + rng.normal(0.0, 0.25)
                        y_log = max(0.0, 1.8 - 0.55 * z_dive + 0.2 * dur + rng.normal(0.0, 0.35))
                    else:  # World C pure null
                        rate = rng.normal(3.5, 0.4)
                        y_log = max(0.0, 1.8 + 0.2 * dur + rng.normal(0.0, 0.35))
                    rows.append(dict(
                        group=f"G{g:02d}",
                        dive=dive_id,
                        order_sort=k,
                        log_duration=dur,
                        depth_m=dep,
                        log_order=math.log1p(k),
                        log_rate=rate,
                        pause=math.expm1(y_log),
                    ))
        # Attach prior_pause for consecutive in-dive pairs
        lookup = {(r["dive"], r["order_sort"]): r["pause"] for r in rows}
        for r in rows:
            r["prior_pause"] = lookup.get((r["dive"], r["order_sort"] - 1), math.nan)
        return rows

    base_syn = ("log_duration", "depth_m", "log_order")
    # World A: true causal tempo effect
    wa = make_world("A", 101)
    ra, *_ = eval_loo(wa, base_syn, "log_rate", n_boot=1000, n_rot=499, seed=101)
    pa = eval_placebo_loo([r for r in wa if math.isfinite(r["prior_pause"])], base_syn, "log_rate")
    assert ra["slope_mean"] < 0 and ra["rel_pct"] >= 1.0 and ra["rot_p"] <= 0.01 and pa["delta"] > 0
    print(f"  [PASS] 3. World A (true causal): slope={ra['slope_mean']:+.3f}, rel={ra['rel_pct']:+.2f}%, rot_p={ra['rot_p']:.4f}, Delta={pa['delta']:+.4f}")

    # World B: shared dive-state confound
    wb = make_world("B", 202)
    rb, *_ = eval_loo(wb, base_syn, "log_rate", n_boot=1000, n_rot=499, seed=202)
    pb = eval_placebo_loo([r for r in wb if math.isfinite(r["prior_pause"])], base_syn, "log_rate")
    assert rb["rot_p"] > 0.05 and abs(pb["delta"]) < 0.03 and pb["gain_bwd"] > 0
    print(f"  [PASS] 4. World B (dive confound): rel={rb['rel_pct']:+.2f}%, rot_p={rb['rot_p']:.4f}, fwd={pb['gain_fwd']:+.4f}, bwd={pb['gain_bwd']:+.4f}, Delta={pb['delta']:+.4f}")

    # World C: pure null
    wc = make_world("C", 303)
    rc, *_ = eval_loo(wc, base_syn, "log_rate", n_boot=1000, n_rot=499, seed=303)
    assert abs(rc["rel_pct"]) < 1.0 and rc["rot_p"] > 0.05
    print(f"  [PASS] 5. World C (pure null): rel={rc['rel_pct']:+.2f}%, rot_p={rc['rot_p']:.4f}")


# ---------------------------------------------------------------------------
# 5. Data loaders
# ---------------------------------------------------------------------------

def parse_float(val: str) -> float:
    if val is None or val == "" or val in ("NA", "NaN", "nan"):
        return math.nan
    return float(val)


def load_dswp(root: Path) -> tuple[list[dict], dict[str, np.ndarray]]:
    clicks_raw: dict[str, list[float]] = defaultdict(list)
    with (root / "S590Z/data/dswp/buzz_clicks.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ev_id = r["event_id"]
            seq = clicks_raw[ev_id]
            if int(r["click_index"]) != len(seq) + 1:
                raise ValueError(f"Non-sequential click_index in {ev_id}")
            seq.append(float(r["click_time_from_buzz_start_s"]))
    clicks = {k: np.array(v, dtype=float) for k, v in clicks_raw.items()}

    events: list[dict] = []
    pauses_by_dive_k: dict[tuple[str, str, int], float] = {}
    with (root / "S590Z/data/dswp/buzz_events.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ev_id = r["event_id"]
            dep = r["deployment_id"]
            ind = r["individual_id"]
            dive_id = r["dive_id"]
            k = int(r["buzz_order_in_dive"])
            dur = parse_float(r["buzz_duration_s"])
            med_rate = parse_float(r["median_click_rate_hz"])
            max_rate = parse_float(r["max_click_rate_hz"])
            depth = parse_float(r["avg_depth_m"])
            vel = parse_float(r["pre_buzz_vertical_velocity_m_s"])
            pause = parse_float(r["post_buzz_pause_s"])
            pauses_by_dive_k[(dep, dive_id, k)] = pause

            t = clicks[ev_id]
            strict_inc = bool(len(t) >= 2 and np.all(np.diff(t) > 0.0))

            # Complete 0.5-s bins: 0 <= floor(t / 0.5) < floor(dur / 0.5)
            m_bins = int(math.floor(dur / 0.5))
            log_rate_bin05 = math.nan
            log_rate_bin05_nonempty = math.nan
            bin05_reason = "ok"
            if m_bins < 2:
                bin05_reason = "m_lt_2"
            else:
                counts = [0] * m_bins
                for x in t:
                    bi = int(math.floor(x / 0.5))
                    if 0 <= bi < m_bins:
                        counts[bi] += 1
                bin_rates = [c / 0.5 for c in counts]
                med_all = float(median(bin_rates))
                if med_all > 0.0:
                    log_rate_bin05 = math.log(med_all)
                else:
                    bin05_reason = "med_le_0"
                ne_rates = [c / 0.5 for c in counts if c > 0]
                if ne_rates:
                    log_rate_bin05_nonempty = math.log(float(median(ne_rates)))

            events.append(dict(
                event_id=ev_id,
                deployment_id=dep,
                group=ind,
                dive=(dep, dive_id),
                k=k,
                order_sort=k,
                duration_s=dur,
                log_duration=math.log(dur) if dur > 0 else math.nan,
                depth_m=depth,
                velocity=vel,
                log_order=math.log1p(k),
                pause=pause,
                log_rate_med=math.log(med_rate) if (math.isfinite(med_rate) and med_rate > 0) else math.nan,
                log_rate_max=math.log(max_rate) if (math.isfinite(max_rate) and max_rate > 0) else math.nan,
                log_rate_bin05=log_rate_bin05,
                log_rate_bin05_nonempty=log_rate_bin05_nonempty,
                bin05_reason=bin05_reason,
                m_bins=m_bins,
                strict_inc=strict_inc,
            ))

    for r in events:
        dep, did = r["dive"]
        r["prior_pause"] = pauses_by_dive_k.get((dep, did, r["k"] - 1), math.nan)
    return events, clicks


def load_ceti(root: Path) -> list[dict]:
    rows: list[dict] = []
    with (root / "S590Z/data/ceti2024/buzz_features.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            unit = r["unit_id"]
            dive_id = r["dive_id"]
            k = int(r["buzz_order_in_dive"])
            dur = parse_float(r["buzz_duration_s"])
            med_rate = parse_float(r["median_click_rate_hz"])
            depth = parse_float(r["depth_mean_m"])
            vel = parse_float(r["pre_buzz_vertical_speed_mps"])
            pause = parse_float(r["post_buzz_pause_s"])
            rows.append(dict(
                group=unit,
                dive=(unit, dive_id),
                k=k,
                order_sort=k,
                log_duration=math.log(dur) if dur > 0 else math.nan,
                depth_m=depth,
                velocity=vel,
                log_order=math.log1p(k),
                log_rate_med=math.log(med_rate) if (math.isfinite(med_rate) and med_rate > 0) else math.nan,
                pause=pause,
            ))
    return rows


def millis_dec(val: str) -> int:
    return int(round(Decimal(val) * 1000))


def load_norway(root: Path) -> tuple[list[dict], Counter, dict[str, dict]]:
    zip_path = root / "S101B/Data_Sheet_1.ZIP"
    s299_path = root / "S299R/Supplement_data.csv"

    # Load S299R trains per tag
    s299_trains: dict[str, list[tuple[int, int, str, str, int]]] = defaultdict(list)
    with s299_path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            s = millis_dec(r["sfromtot"])
            e = s + millis_dec(r["duration"])
            s299_trains[r["ind"]].append((s, e, r[""], r["label"], int(r["ClickN"])))
    for seq in s299_trains.values():
        seq.sort(key=lambda x: x[0])

    # Load S101B ltab full 0.5-s bins
    ltab_starts: dict[str, list[int]] = defaultdict(list)
    ltab_rates: dict[str, list[float]] = defaultdict(list)
    ltab_tmp: dict[str, list[tuple[int, float]]] = defaultdict(list)
    counts = Counter()

    with zipfile.ZipFile(zip_path) as zf:
        with zf.open("IsojunnoMiller_2018_ltab.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
                counts["ltab_total"] += 1
                ind = r["ind"]
                if not ind or ind == "NA":
                    counts["ltab_na_ind"] += 1
                    continue
                dur = parse_float(r["duration"])
                if not (math.isfinite(dur) and abs(dur - 0.5) < 1e-6):
                    counts["ltab_not_05"] += 1
                    continue
                cr = parse_float(r["clickrate"])
                if not (math.isfinite(cr) and cr > 0.0):
                    counts["ltab_bad_rate"] += 1
                    continue
                s_ms = millis_dec(r["sfromtot"])
                ltab_tmp[ind].append((s_ms, cr))
                counts["ltab_valid_05"] += 1

        for ind, pairs in ltab_tmp.items():
            pairs.sort(key=lambda x: x[0])
            ltab_starts[ind] = [p[0] for p in pairs]
            ltab_rates[ind] = [p[1] for p in pairs]

        by_ind: dict[str, list[dict]] = defaultdict(list)
        with zf.open("IsojunnoMiller_2018_btab.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
                counts["btab_total"] += 1
                ind = r["ind"]
                if not ind or ind == "NA":
                    counts["btab_na_ind"] += 1
                    continue
                sfrom = parse_float(r["sfromtot"])
                dur = parse_float(r["duration"])
                if not (math.isfinite(sfrom) and math.isfinite(dur) and dur > 0.0):
                    counts["btab_bad_time_dur"] += 1
                    continue
                counts["btab_valid_ind"] += 1
                s_ms = millis_dec(r["sfromtot"])
                e_ms = s_ms + millis_dec(r["duration"])
                by_ind[ind].append(dict(
                    key=r[""],
                    ind=ind,
                    sfromtot=sfrom,
                    duration_s=dur,
                    s_ms=s_ms,
                    e_ms=e_ms,
                    pause=parse_float(r["pausedurl"]),
                    depth_m=parse_float(r["depth_mean"]),
                    rMax=parse_float(r["rMax"]),
                    vspeed_mean=parse_float(r["vspeed_mean"]),
                    odba_rms=parse_float(r["odba_rms"]),
                    pitch_var=parse_float(r["pitch_var"]),
                    filtBool1=r["filtBool1"],
                    buzztype=r["buzztype"],
                ))

    def s299_follow(ind: str, start: int, end: int) -> tuple[str, float]:
        if ind not in s299_trains:
            return "not_in_s299r", math.nan
        seq = s299_trains[ind]
        if sum(x[3] == "BUZZ" and x[0] == start and x[1] == end for x in seq) != 1:
            return "unmatched", math.nan
        if any(x[0] < end < x[1] for x in seq):
            return "crossing", math.nan
        later = [x for x in seq if x[0] >= end and x[1] > x[0]]
        if not later:
            return "absent", math.nan
        first = later[0]
        if len(later) > 1 and later[1][0] == first[0]:
            return "tie", math.nan
        if first[3] != "RC":
            return "other", math.nan
        if first[4] < 5 or 200 * first[4] > (first[1] - first[0]):
            return "quality", math.nan
        return "valid_RC", (first[0] - end) / 1000.0

    all_rows: list[dict] = []
    s299_audit = Counter()

    for ind in sorted(by_ind):
        seq = sorted(by_ind[ind], key=lambda x: x["sfromtot"])
        dive_idx = 0
        k_in_dive = 0
        prev_end_s: float | None = None
        prev_pause: float = math.nan
        starts = ltab_starts[ind]
        rates_arr = ltab_rates[ind]

        for r in seq:
            if prev_end_s is None or (r["sfromtot"] - prev_end_s) > 600.0:
                dive_idx += 1
                k_in_dive = 1
                prior_p = math.nan
            else:
                k_in_dive += 1
                prior_p = prev_pause

            # Match complete 0.5-s ltab bins: b_start_ms <= bin_start_ms and bin_start_ms + 500 <= b_end_ms
            lo = bisect.bisect_left(starts, r["s_ms"])
            hi = bisect.bisect_right(starts, r["e_ms"] - 500)
            matched_rates = rates_arr[lo:hi]
            n_bins = len(matched_rates)
            if n_bins >= 2:
                med_r = float(median(matched_rates))
                log_rate_bin05 = math.log(med_r) if med_r > 0.0 else math.nan
            else:
                log_rate_bin05 = math.nan

            st_rc, rc_delay = s299_follow(ind, r["s_ms"], r["e_ms"])
            if ind in s299_trains:
                s299_audit[st_rc] += 1

            row = dict(
                key=r["key"],
                group=ind,
                dive=(ind, dive_idx),
                k=k_in_dive,
                order_sort=r["sfromtot"],
                sfromtot=r["sfromtot"],
                duration_s=r["duration_s"],
                log_duration=math.log(r["duration_s"]),
                depth_m=r["depth_m"],
                log_order=math.log1p(k_in_dive),
                pause=r["pause"],
                prior_pause=prior_p,
                prior_log_pause=math.log1p(prior_p) if (math.isfinite(prior_p) and prior_p >= 0.0) else math.nan,
                n_bins=n_bins,
                log_rate_bin05=log_rate_bin05,
                log_rate_rmax=math.log(r["rMax"]) if (math.isfinite(r["rMax"]) and r["rMax"] > 0.0) else math.nan,
                vspeed_mean=r["vspeed_mean"],
                log1p_odba=math.log1p(r["odba_rms"]) if (math.isfinite(r["odba_rms"]) and r["odba_rms"] >= 0.0) else math.nan,
                sqrt_pitch_var=math.sqrt(r["pitch_var"]) if (math.isfinite(r["pitch_var"]) and r["pitch_var"] >= 0.0) else math.nan,
                filtBool1=r["filtBool1"],
                buzztype=r["buzztype"],
                s299_status=st_rc,
                s299_delay=rc_delay,
            )
            all_rows.append(row)
            prev_end_s = r["sfromtot"] + r["duration_s"]
            prev_pause = r["pause"] if (math.isfinite(r["pause"]) and r["pause"] >= 0.0) else math.nan

    return all_rows, counts, {"s299_all_15tags": dict(s299_audit)}


def extract_prey_traces(pi_field) -> list[np.ndarray]:
    if not isinstance(pi_field, np.ndarray) or pi_field.size == 0:
        return []
    if pi_field.dtype.kind == "f" and np.isnan(pi_field).all():
        return []
    if pi_field.dtype == object:
        out = []
        for cell in pi_field.ravel():
            arr = np.asarray(cell, dtype=float)
            if arr.size > 0:
                out.append(np.atleast_2d(arr))
        return out
    return [np.atleast_2d(np.asarray(pi_field, dtype=float))]


def load_azores(root: Path) -> tuple[list[dict], list[dict], Counter]:
    wh = loadmat(root / "S744A/sw17_196a_data.mat", simplify_cells=True)["whale"]
    ec = loadmat(root / "S744A/sw17_196a_echo.mat", simplify_cells=True)["echo"]
    assert len(wh) == 27 and len(ec) == 27

    ann_rows: list[dict] = []
    dive_streams: list[dict] = []
    counts = Counter()

    for d_idx, (w, e) in enumerate(zip(wh, ec), 1):
        assert int(w["dive_no"]) == d_idx and int(e["dive_no"]) == d_idx
        clclean = np.atleast_1d(np.asarray(w["CLclean"], dtype=float)).ravel()
        clreg = np.atleast_1d(np.asarray(w["CLreg"], dtype=float)).ravel()
        cldep = np.atleast_1d(np.asarray(w["CLreg_depth"], dtype=float)).ravel()
        if len(clreg) == 0:
            clreg = np.array([], dtype=float)
            cldep = np.array([], dtype=float)
        epc = np.atleast_1d(np.asarray(w["echo_per_click"], dtype=float)).ravel()
        epc_scored = bool(len(epc) == len(clclean) and np.all(np.isfinite(epc)))
        traces = extract_prey_traces(e["prey_interpol"])

        dive_streams.append(dict(
            dive_no=d_idx,
            clclean=clclean,
            clreg=clreg,
            cldep=cldep,
        ))

        counts["dives_total"] += 1
        if not np.isfinite(w["buzz_no"]):
            counts["dives_no_buzz"] += 1
            continue
        counts["dives_with_buzz"] += 1
        bno = int(w["buzz_no"])
        trains = [w["CLbuzz"]] if bno == 1 else w["CLbuzz"]
        buzz_depths = np.atleast_1d(np.asarray(w["buzz_depth"], dtype=float)).ravel()
        assert len(trains) == bno

        # Precompute pauses for every buzz in the dive so prior_pause uses literal k-1
        dive_pauses: dict[int, float] = {}
        dive_items = []
        for k_idx, tr in enumerate(trains, 1):
            counts["buzzes_annotated"] += 1
            marks = np.atleast_1d(np.asarray(tr, dtype=float)).ravel()
            if len(marks) < 2 or not np.all(np.isfinite(marks)) or not np.all(np.diff(marks) > 0.0):
                counts["bad_clbuzz"] += 1
                continue
            bs, be = float(marks[0]), float(marks[-1])
            dur = be - bs
            if dur <= 0.0:
                counts["bad_dur"] += 1
                continue
            rate = float(np.median(1.0 / np.diff(marks)))

            # Pause = min(CLreg > marks[-1]) - marks[-1]
            nxt = clreg[clreg > be]
            pause = float(nxt[0] - be) if len(nxt) > 0 else math.nan
            dive_pauses[k_idx] = pause

            # Causal depth = latest finite CLreg_depth with CLreg <= buzz_start
            if len(clreg) > 0 and len(clreg) == len(cldep):
                mask_prev = (clreg <= bs) & np.isfinite(cldep)
                depth_causal = float(cldep[mask_prev][-1]) if np.any(mask_prev) else math.nan
            else:
                depth_causal = math.nan

            # Prey echo features on [bs - 5.0, be]
            win_lo, win_hi = bs - 5.0, be
            in_win_ranges = []
            full_tr_ranges = []
            for a in traces:
                m_pts = (a[:, 0] >= win_lo) & (a[:, 0] <= win_hi)
                if np.any(m_pts):
                    in_win_ranges.extend((a[m_pts, 1] * 750.0).tolist())
                    full_tr_ranges.extend((a[:, 1] * 750.0).tolist())
            epc_buzz = False
            if epc_scored:
                in_b = (clclean >= bs - 1e-9) & (clclean <= be + 1e-9)
                epc_buzz = bool(np.any(epc[in_b] > 0.0))
            has_prey_echo = 1.0 if (len(in_win_ranges) > 0 or epc_buzz) else 0.0
            min_range_in_win = min(in_win_ranges) if in_win_ranges else math.nan
            min_range_full_tr = min(full_tr_ranges) if full_tr_ranges else math.nan

            dive_items.append(dict(
                group=d_idx,
                dive=d_idx,
                k=k_idx,
                order_sort=k_idx,
                buzz_start=bs,
                buzz_end=be,
                duration_s=dur,
                log_duration=math.log(dur),
                depth_m=depth_causal,
                buzz_depth=float(buzz_depths[k_idx - 1]),
                log_order=math.log1p(k_idx),
                log_rate_med=math.log(rate),
                pause=pause,
                echo_scored=epc_scored,
                has_prey_echo=has_prey_echo,
                log_min_prey_range=math.log(min_range_in_win) if (math.isfinite(min_range_in_win) and min_range_in_win > 0) else math.nan,
                log_min_prey_range_full=math.log(min_range_full_tr) if (math.isfinite(min_range_full_tr) and min_range_full_tr > 0) else math.nan,
            ))

        for item in dive_items:
            item["prior_pause"] = dive_pauses.get(item["k"] - 1, math.nan)
            ann_rows.append(item)

    return ann_rows, dive_streams, counts


# ---------------------------------------------------------------------------
# 6. Build DSWP online trigger datasets
# ---------------------------------------------------------------------------

def build_dswp_online(
    dswp_events: list[dict],
    dswp_clicks: dict[str, np.ndarray],
    g_buzz: float = 0.25,
    k_min: int = 10,
    tau: float = 0.50,
    skip_non_strict: bool = True,
) -> tuple[list[dict], Counter]:
    # Group events by dive and sort chronologically by buzz_order_in_dive
    by_dive: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in dswp_events:
        by_dive[r["dive"]].append(r)

    counts = Counter()
    triggers_out: list[dict] = []

    for dive in sorted(by_dive):
        seq = sorted(by_dive[dive], key=lambda x: x["k"])
        k_online = 0
        prev_rem_reg = math.nan
        prev_rem_any = math.nan
        prev_event_id = None

        for r in seq:
            counts["total_buzzes"] += 1
            if not (math.isfinite(r["pause"]) and r["pause"] >= 0.0):
                counts["missing_pause"] += 1
                continue
            if skip_non_strict and not r["strict_inc"]:
                counts["non_strict_clicks_excluded"] += 1
                continue

            t = dswp_clicks[r["event_id"]]
            n = len(t)
            t_reg = float(t[-1]) + r["pause"]
            stream = np.concatenate([t, [t_reg]])
            trigs = run_online_detector(
                stream,
                g_buzz=g_buzz,
                k_min=k_min,
                tau=tau,
                allow_zero_gaps=not skip_non_strict,
            )
            if not trigs:
                counts["non_triggered_buzzes"] += 1
                if r["pause"] < tau:
                    counts["non_triggered_short_pause"] += 1
                else:
                    counts["non_triggered_no_kmin"] += 1
                continue

            counts["triggered_buzzes"] += 1
            if len(trigs) > 1:
                counts["multi_trigger_buzzes"] += 1

            for tr in trigs:
                k_online += 1
                is_premature = tr.next_click_idx < n
                if is_premature:
                    counts["triggers_premature"] += 1
                else:
                    counts["triggers_clean"] += 1
                counts["triggers_total"] += 1

                p_rem_reg = float(t_reg - tr.t_fire)
                p_rem_any = float(stream[tr.next_click_idx] - tr.t_fire)
                assert p_rem_reg >= -1e-12 and p_rem_any >= -1e-12
                p_rem_reg = max(0.0, p_rem_reg)
                p_rem_any = max(0.0, p_rem_any)

                triggers_out.append(dict(
                    event_id=r["event_id"],
                    group=r["group"],
                    dive=r["dive"],
                    k_buzz=r["k"],
                    k_online=k_online,
                    order_sort=k_online,
                    is_premature=is_premature,
                    same_buzz_as_prev=(prev_event_id == r["event_id"]),
                    log_duration_on=tr.log_duration_on,
                    log_rate_on=tr.log_rate_on,
                    depth_m=r["depth_m"],
                    velocity=r["velocity"],
                    log_order=math.log1p(k_online),
                    log_k_online_raw=math.log(k_online),
                    log_order_buzz=r["log_order"],
                    pause=p_rem_reg,
                    p_rem_any=p_rem_any,
                    prior_pause=prev_rem_reg,
                    prior_p_rem_any=prev_rem_any,
                ))
                prev_rem_reg = p_rem_reg
                prev_rem_any = p_rem_any
                prev_event_id = r["event_id"]

    return triggers_out, counts


def build_azores_online(
    dive_streams: list[dict],
    g_buzz: float = 0.25,
    k_min: int = 10,
    tau: float = 0.50,
) -> tuple[list[dict], Counter]:
    counts = Counter()
    rows: list[dict] = []

    for ds in dive_streams:
        d_no = ds["dive_no"]
        t = ds["clclean"]
        clreg = ds["clreg"]
        cldep = ds["cldep"]
        trigs = run_online_detector(t, g_buzz=g_buzz, k_min=k_min, tau=tau)
        counts["dives_total"] += 1
        if trigs:
            counts["dives_with_triggers"] += 1

        k_online = 0
        prev_blind_reg = math.nan
        prev_any = math.nan
        prev_ann_reg = math.nan

        for tr in trigs:
            k_online += 1
            counts["triggers_raw"] += 1

            # Strictly past-only depth at or before t[buzz_start_idx]
            if len(clreg) > 0 and len(clreg) == len(cldep):
                m_prev = (clreg <= tr.t_start) & np.isfinite(cldep)
                depth_m = float(cldep[m_prev][-1]) if np.any(m_prev) else math.nan
            else:
                depth_m = math.nan
            if not math.isfinite(depth_m):
                counts["missing_depth"] += 1

            # Primary blind target: first m >= j, m < N-1 with t[m+1] - t[m] >= g_buzz
            p_rem_reg_blind = math.nan
            for m in range(tr.next_click_idx, len(t) - 1):
                if (t[m + 1] - t[m]) >= g_buzz:
                    p_rem_reg_blind = max(0.0, float(t[m] - tr.t_fire))
                    break
            if not math.isfinite(p_rem_reg_blind):
                counts["missing_blind_reg"] += 1

            p_rem_any = max(0.0, float(t[tr.next_click_idx] - tr.t_fire))

            # Annotated CLreg audit target: min(CLreg > t_fire) - t_fire
            nxt_reg = clreg[clreg > tr.t_fire] if len(clreg) > 0 else np.array([])
            p_rem_ann_reg = max(0.0, float(nxt_reg[0] - tr.t_fire)) if len(nxt_reg) > 0 else math.nan
            if not math.isfinite(p_rem_ann_reg):
                counts["missing_ann_reg"] += 1

            rows.append(dict(
                group=d_no,
                dive=d_no,
                k_online=k_online,
                order_sort=k_online,
                log_duration_on=tr.log_duration_on,
                log_rate_on=tr.log_rate_on,
                depth_m=depth_m,
                log_order=math.log1p(k_online),
                log_k_online_raw=math.log(k_online),
                pause=p_rem_reg_blind,
                p_rem_any=p_rem_any,
                p_rem_ann_reg=p_rem_ann_reg,
                prior_pause=prev_blind_reg,
                prior_p_rem_any=prev_any,
                prior_p_rem_ann_reg=prev_ann_reg,
            ))
            prev_blind_reg = p_rem_reg_blind
            prev_any = p_rem_any
            prev_ann_reg = p_rem_ann_reg

    return rows, counts


# ---------------------------------------------------------------------------
# 7. Frozen verdict evaluators (Plan Section 5)
# ---------------------------------------------------------------------------

def verdict_test1(res: dict, placebo: dict) -> str:
    if res["n_groups"] < 15 or res["n"] < 500:
        return "Insufficient support"
    c1 = res["eq_gain"] > 0.0 and res["rel_pct"] >= 1.0
    c2 = res["ci_abs"][0] > 0.0
    c3 = res["rot_p"] <= 0.01
    c4 = res["l1o_min"] > 0.0 and placebo["delta"] > 0.0
    if c1 and c2 and c3 and c4:
        return "Transfer holds"
    fail1 = res["eq_gain"] <= 0.0 and res["ci_rel"][1] < 1.0
    fail2 = placebo["gain_bwd"] >= placebo["gain_fwd"] and placebo["gain_fwd"] <= 0.0
    if fail1 or fail2:
        return "Fails transfer"
    return "Inconclusive"


def verdict_test2(res: dict, placebo: dict) -> str:
    if res["n_groups"] < 15 or res["n"] < 1000:
        return "Insufficient support"
    c1 = res["eq_gain"] > 0.0 and res["rel_pct"] >= 1.0
    c2 = res["ci_abs"][0] > 0.0
    c3 = res["rot_p"] <= 0.01
    c4 = placebo["delta"] > 0.0
    if c1 and c2 and c3 and c4:
        return "Online forecast holds"
    fail1 = res["eq_gain"] <= 0.0 and res["ci_rel"][1] < 1.0
    fail2 = placebo["gain_bwd"] >= placebo["gain_fwd"] and placebo["ci_delta"][1] <= 0.0
    if fail1 or fail2:
        return "Fails online causal gate"
    return "Inconclusive"


# ---------------------------------------------------------------------------
# 8. Main execution
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Directory containing S590Z, S101B, S299R, S744A")
    args = parser.parse_args()
    root: Path = args.root

    sha_file = Path(__file__).with_name("buzz-tempo-transfer.sha256")
    verify_checksums(root, sha_file)
    run_synthetic_self_tests()

    dswp_all, dswp_clicks = load_dswp(root)
    ceti_all = load_ceti(root)
    norway_all, norway_counts, norway_extra = load_norway(root)
    azores_ann, azores_streams, azores_counts = load_azores(root)

    # =======================================================================
    # PART 0: Exact T-590 Reproduction Guard (DSWP -> CETI 2024)
    # =======================================================================
    print("\n=== PART 0: T-590 REPRODUCTION GUARD (DSWP -> CETI 2024) ===")
    base_t590 = ("log_duration", "depth_m", "velocity", "log_order")
    dswp_t590 = [
        r for r in dswp_all
        if all(math.isfinite(r[k]) for k in base_t590 + ("pause", "log_rate_med"))
    ]
    ceti_t590 = [
        r for r in ceti_all
        if all(math.isfinite(r[k]) for k in base_t590 + ("pause", "log_rate_med"))
    ]
    res_t590, _, m_t590_full = eval_transfer(dswp_t590, ceti_t590, base_t590, "log_rate_med")
    # Also compute exact tempo_pause.py rotation (9,999 draws, seed 20261221)
    rot_p_orig, rot_hits_orig, _ = within_dive_rotation(
        rows=ceti_t590,
        fixed_lin=m_t590_full.raw_linear(ceti_t590)[:, 0],
        slope_per_row=np.full(len(ceti_t590), float(m_t590_full.slope[-1, 0])),
        rate_key="log_rate_med",
        n_rot=9999,
        seed=20261221,
    )
    print(f"  DSWP train: N={len(dswp_t590)}, groups={len({r['group'] for r in dswp_t590})}")
    print_summary("DSWP -> CETI 2024", res_t590)
    print(f"    Exact T-590 rotation (9,999 draws, seed 20261221): p={rot_p_orig:.4f} ({rot_hits_orig}/10000)")
    assert len(dswp_t590) == 3649 and len(ceti_t590) == 227 and res_t590["n_groups"] == 10
    assert abs(res_t590["eq_base"] - 0.330244) < 1e-6 and abs(res_t590["eq_full"] - 0.319247) < 1e-6
    assert res_t590["wins"] == 9 and abs(rot_p_orig - 0.0016) < 1e-9
    print("  [PASS] T-590 reproduction guard matches exact published figures.")

    # =======================================================================
    # PART 1: Primary Test 1 (DSWP -> Norway S101B)
    # =======================================================================
    print("\n=== PART 1: PRIMARY TEST 1 (DSWP -> NORWAY S101B) ===")
    base_harm = ("log_duration", "depth_m", "log_order")

    # DSWP bin05 reconciliation
    dswp_c = Counter()
    dswp_bin05: list[dict] = []
    for r in dswp_all:
        dswp_c["total"] += 1
        if not (math.isfinite(r["pause"]) and r["pause"] >= 0.0):
            dswp_c["no_pause"] += 1
            continue
        if r["m_bins"] < 2:
            dswp_c["m_lt_2"] += 1
            continue
        if not math.isfinite(r["log_rate_bin05"]):
            dswp_c["med_bin05_le_0"] += 1
            continue
        if not all(math.isfinite(r[k]) for k in base_harm):
            dswp_c["bad_base"] += 1
            continue
        dswp_c["eligible"] += 1
        dswp_bin05.append(r)
    print(f"  DSWP bin05 reconciliation: {dict(dswp_c)}")

    # Norway reconciliation
    no_c = Counter()
    norway_elig: list[dict] = []
    for r in norway_all:
        no_c["valid_ind"] += 1
        if not (math.isfinite(r["pause"]) and r["pause"] >= 0.0):
            no_c["missing_pause"] += 1
            continue
        if not math.isfinite(r["depth_m"]):
            no_c["missing_depth"] += 1
            continue
        if r["n_bins"] < 2:
            no_c["lt_2_bins"] += 1
            continue
        if not math.isfinite(r["log_rate_bin05"]):
            no_c["med_rate_le_0"] += 1
            continue
        no_c["eligible"] += 1
        norway_elig.append(r)
    print(f"  Norway btab/ltab counts: {dict(norway_counts)}")
    print(f"  Norway exclusion flow: {dict(no_c)}")

    # DSWP log_rate_bin05 LOO-individual CV
    res_dswp_bin05_loo, *_ = eval_loo(dswp_bin05, base_harm, "log_rate_bin05")
    print_summary("DSWP log_rate_bin05 LOO (20 whales, N=3646)", res_dswp_bin05_loo)

    # Zero-shot DSWP -> Norway
    res_no_zs, _, _ = eval_transfer(dswp_bin05, norway_elig, base_harm, "log_rate_bin05")
    print_summary("Zero-shot DSWP -> Norway (primary)", res_no_zs)

    # Edge-case check: excluding B03168 (1 row missing median_click_rate_hz) from DSWP bin05
    dswp_bin05_strict = [r for r in dswp_bin05 if r["strict_inc"]]
    res_no_zs_strict, _, _ = eval_transfer(dswp_bin05_strict, norway_elig, base_harm, "log_rate_bin05")
    print(
        f"  [Edge-case check] DSWP bin05 excl B03168 (N_train={len(dswp_bin05_strict)}): "
        f"eqMSE {res_no_zs_strict['eq_base']:.6f} -> {res_no_zs_strict['eq_full']:.6f} "
        f"(gain={res_no_zs_strict['eq_gain']:+.6f}, rel={res_no_zs_strict['rel_pct']:+.2f}%)"
    )

    # Time-reversed placebo (consecutive in-dive pairs)
    dswp_bin05_pairs = [r for r in dswp_bin05 if math.isfinite(r["prior_pause"]) and r["prior_pause"] >= 0.0]
    no_pairs_phys = [r for r in norway_elig if math.isfinite(r["prior_pause"]) and r["prior_pause"] >= 0.0]
    elig_no_keys = {(r["dive"], r["k"]) for r in norway_elig}
    no_pairs_both_elig = [r for r in no_pairs_phys if (r["dive"], r["k"] - 1) in elig_no_keys]

    plac_no_refit = eval_placebo_transfer(dswp_bin05_pairs, no_pairs_phys, base_harm, "log_rate_bin05", fixed_forward_model=False)
    plac_no_fixed = eval_placebo_transfer(dswp_bin05_pairs, no_pairs_phys, base_harm, "log_rate_bin05", fixed_forward_model=True)
    plac_no_both_elig = eval_placebo_transfer(dswp_bin05_pairs, no_pairs_both_elig, base_harm, "log_rate_bin05", fixed_forward_model=False)
    print_placebo("Placebo DSWP->Norway (refit bwd, adjacent phys pairs)", plac_no_refit)
    print_placebo("Placebo DSWP->Norway (fixed fwd model on P_{k-1}, phys pairs)", plac_no_fixed)
    print_placebo("Placebo DSWP->Norway (refit bwd, both-elig adjacent pairs)", plac_no_both_elig)

    v1 = verdict_test1(res_no_zs, plac_no_refit)
    v1_fixed = verdict_test1(res_no_zs, plac_no_fixed)
    print(f"  FROZEN VERDICT Test 1: {v1} (fixed-fwd-placebo check: {v1_fixed})")

    # Within-Norway LOO-tag CV (harmonized & full movement + prior pause)
    print("\n  --- Within-Norway LOO-tag CV ---")
    res_no_loo_harm, *_ = eval_loo(norway_elig, base_harm, "log_rate_bin05")
    print_summary("Within-Norway LOO (harmonized)", res_no_loo_harm)
    plac_no_loo_harm = eval_placebo_loo(no_pairs_phys, base_harm, "log_rate_bin05", fixed_forward_model=False)
    print_placebo("Within-Norway LOO placebo (harmonized)", plac_no_loo_harm)

    base_full_no = (
        "log_duration", "depth_m", "vspeed_mean",
        "log1p_odba", "sqrt_pitch_var", "log_order", "prior_log_pause",
    )
    norway_full_rows = [
        r for r in norway_elig
        if all(math.isfinite(r[k]) for k in base_full_no)
    ]
    res_no_loo_full, *_ = eval_loo(norway_full_rows, base_full_no, "log_rate_bin05")
    print_summary("Within-Norway LOO (full movement + prior_log_pause)", res_no_loo_full)

    # Pre-registered Norway Sensitivities S1 - S6
    print("\n  --- Norway Sensitivities S1-S6 (Zero-shot DSWP -> Norway) ---")
    # S1: Exclude pausedurl == 0
    no_s1 = [r for r in norway_elig if r["pause"] > 0.0]
    res_s1, _, _ = eval_transfer(dswp_bin05, no_s1, base_harm, "log_rate_bin05")
    print_summary("S1 (exclude pausedurl == 0)", res_s1)

    # S2: S299R true RC delay on 15 covered tags
    s299_elig_status = Counter(r["s299_status"] for r in norway_elig if r["s299_status"] != "not_in_s299r")
    print(f"  S2 S299R audit (all 15-tag btab): {norway_extra['s299_all_15tags']}")
    print(f"  S2 S299R audit (primary-elig 15-tag): {dict(s299_elig_status)}")
    no_s2 = [dict(r, pause=r["s299_delay"]) for r in norway_elig if r["s299_status"] == "valid_RC"]
    res_s2, _, _ = eval_transfer(dswp_bin05, no_s2, base_harm, "log_rate_bin05")
    print_summary("S2 (S299R true RC delay, 15 tags)", res_s2)

    # S3: filtBool1 == TRUE & buzztype != NA
    no_s3 = [r for r in norway_elig if r["filtBool1"] == "TRUE" and r["buzztype"] not in ("", "NA")]
    res_s3, _, _ = eval_transfer(dswp_bin05, no_s3, base_harm, "log_rate_bin05")
    print_summary("S3 (filtBool1==TRUE & classified)", res_s3)

    # S4: 21 solitary Norway tags
    no_s4 = [r for r in norway_elig if r["group"] not in PAIRED_NORWAY_TAGS]
    res_s4, _, _ = eval_transfer(dswp_bin05, no_s4, base_harm, "log_rate_bin05")
    print_summary("S4 (21 solitary Norway tags)", res_s4)

    # S5: Peak click rate transfer (log(max_click_rate_hz) -> log(rMax))
    dswp_rmax = [
        r for r in dswp_all
        if all(math.isfinite(r[k]) for k in base_harm + ("pause", "log_rate_max")) and r["pause"] >= 0.0
    ]
    no_s5_all = [
        r for r in norway_all
        if all(math.isfinite(r[k]) for k in base_harm + ("pause", "log_rate_rmax")) and r["pause"] >= 0.0
    ]
    no_s5_in_bin05 = [r for r in norway_elig if math.isfinite(r["log_rate_rmax"])]
    dswp_s5 = [dict(r, log_rate_peak=r["log_rate_max"]) for r in dswp_rmax]
    no_s5_all_u = [dict(r, log_rate_peak=r["log_rate_rmax"]) for r in no_s5_all]
    no_s5_sub_u = [dict(r, log_rate_peak=r["log_rate_rmax"]) for r in no_s5_in_bin05]
    res_s5_all, _, _ = eval_transfer(dswp_s5, no_s5_all_u, base_harm, "log_rate_peak")
    res_s5_sub, _, _ = eval_transfer(dswp_s5, no_s5_sub_u, base_harm, "log_rate_peak")
    print(f"  S5 DSWP peak train N={len(dswp_s5)} (incl B03168; excl={sum(r['strict_inc'] for r in dswp_s5)})")
    print_summary("S5a (peak rate, all eligible Norway rMax>0)", res_s5_all)
    print_summary("S5b (peak rate, restricted to bin05 subset)", res_s5_sub)

    # S6: Non-empty 0.5-s bins on DSWP
    dswp_s6 = [
        dict(r, log_rate_bin05=r["log_rate_bin05_nonempty"])
        for r in dswp_all
        if (math.isfinite(r["pause"]) and r["pause"] >= 0.0 and r["m_bins"] >= 2
            and math.isfinite(r["log_rate_bin05_nonempty"]) and all(math.isfinite(r[k]) for k in base_harm))
    ]
    res_s6, _, _ = eval_transfer(dswp_s6, norway_elig, base_harm, "log_rate_bin05")
    print(f"  S6 DSWP non-empty bin05 train N={len(dswp_s6)}")
    print_summary("S6 (non-empty 0.5-s bins on DSWP -> Norway)", res_s6)

    # Diagnostic: Norway dive segmentation AFTER filtering to eligible vs BEFORE (all btab)
    by_ind_elig = defaultdict(list)
    for r in norway_elig:
        by_ind_elig[r["group"]].append(r)
    no_reseg = []
    for ind in sorted(by_ind_elig):
        seq = sorted(by_ind_elig[ind], key=lambda x: x["sfromtot"])
        di = 0; ki = 0; pe = None
        for r in seq:
            if pe is None or (r["sfromtot"] - pe) > 600.0:
                di += 1; ki = 1
            else:
                ki += 1
            no_reseg.append(dict(r, dive=(ind, di), k=ki, log_order=math.log1p(ki)))
            pe = r["sfromtot"] + r["duration_s"]
    res_no_reseg, _, _ = eval_transfer(dswp_bin05, no_reseg, base_harm, "log_rate_bin05")
    print(
        f"  [Edge-case check] Norway segment-after-filter: eqMSE {res_no_reseg['eq_base']:.6f} -> "
        f"{res_no_reseg['eq_full']:.6f} (gain={res_no_reseg['eq_gain']:+.6f}, rel={res_no_reseg['rel_pct']:+.2f}%)"
    )

    # =======================================================================
    # PART 2: Primary Test 2 (DSWP Online Causal Detector)
    # =======================================================================
    print("\n=== PART 2: PRIMARY TEST 2 (DSWP ONLINE CAUSAL DETECTOR) ===")
    base_online = ("log_duration_on", "depth_m", "velocity", "log_order")

    dswp_on, on_counts = build_dswp_online(dswp_all, dswp_clicks, g_buzz=0.25, k_min=10, tau=0.50, skip_non_strict=True)
    print(f"  Online trigger reconciliation (strict t[0]<...<t[N-1]): {dict(on_counts)}")

    res_on_reg, pred_on_b, pred_on_f, fix_on, sl_on = eval_loo(dswp_on, base_online, "log_rate_on", target_key="pause")
    print_summary("DSWP Online LOO P_rem_reg (primary, strict)", res_on_reg)

    # Time-reversed placebo on consecutive in-dive online triggers
    on_pairs_all = [r for r in dswp_on if math.isfinite(r["prior_pause"])]
    on_pairs_diff_buzz = [r for r in on_pairs_all if not r["same_buzz_as_prev"]]
    plac_on_refit = eval_placebo_loo(on_pairs_all, base_online, "log_rate_on", fwd_key="pause", bwd_key="prior_pause", fixed_forward_model=False)
    plac_on_fixed = eval_placebo_loo(on_pairs_all, base_online, "log_rate_on", fwd_key="pause", bwd_key="prior_pause", fixed_forward_model=True)
    plac_on_diff_buzz = eval_placebo_loo(on_pairs_diff_buzz, base_online, "log_rate_on", fwd_key="pause", bwd_key="prior_pause", fixed_forward_model=False)
    print_placebo("DSWP Online Placebo (refit bwd, all consec triggers)", plac_on_refit)
    print_placebo("DSWP Online Placebo (fixed fwd model on P_{k-1})", plac_on_fixed)
    print_placebo("DSWP Online Placebo (refit bwd, distinct-buzz pairs)", plac_on_diff_buzz)

    v2 = verdict_test2(res_on_reg, plac_on_refit)
    v2_fixed = verdict_test2(res_on_reg, plac_on_fixed)
    print(f"  FROZEN VERDICT Test 2: {v2} (fixed-fwd-placebo check: {v2_fixed})")

    # Edge-case check: including B03168 (allow_zero_gaps=True -> 3,141 triggers)
    dswp_on_inc, on_counts_inc = build_dswp_online(dswp_all, dswp_clicks, g_buzz=0.25, k_min=10, tau=0.50, skip_non_strict=False)
    res_on_inc, *_ = eval_loo(dswp_on_inc, base_online, "log_rate_on", target_key="pause")
    on_pairs_inc = [r for r in dswp_on_inc if math.isfinite(r["prior_pause"])]
    plac_on_inc = eval_placebo_loo(on_pairs_inc, base_online, "log_rate_on", fwd_key="pause", bwd_key="prior_pause", fixed_forward_model=False)
    print(f"  [Edge-case check] incl B03168: counts={dict(on_counts_inc)}")
    print_summary("DSWP Online LOO P_rem_reg (incl B03168, N=3141)", res_on_inc)
    print_placebo("DSWP Online Placebo (incl B03168)", plac_on_inc)

    # Secondary target: P_rem_any
    res_on_any, *_ = eval_loo(dswp_on, base_online, "log_rate_on", target_key="p_rem_any")
    print_summary("DSWP Online LOO P_rem_any (secondary target)", res_on_any)
    plac_on_any = eval_placebo_loo(
        [r for r in dswp_on if math.isfinite(r["prior_p_rem_any"])],
        base_online, "log_rate_on", fwd_key="p_rem_any", bwd_key="prior_p_rem_any",
    )
    print_placebo("DSWP Online Placebo P_rem_any", plac_on_any)

    # Diagnostic O3: Clean-closure-only vs matched retrospective (pause >= 0.50 s)
    print("\n  --- Online Diagnostic O3: Clean-only & Matched Retrospective (pause >= 0.50 s) ---")
    dswp_on_clean = [r for r in dswp_on if not r["is_premature"]]
    res_on_clean_refit, *_ = eval_loo(dswp_on_clean, base_online, "log_rate_on", target_key="pause")
    print_summary("O3a Clean-only LOO (refit on clean triggers)", res_on_clean_refit)

    clean_ix = [i for i, r in enumerate(dswp_on) if not r["is_premature"]]
    res_on_clean_sub = summarize_predictions(
        rows=[dswp_on[i] for i in clean_ix],
        pred_base=pred_on_b[clean_ix],
        pred_full=pred_on_f[clean_ix],
        fixed_full_lin=fix_on[clean_ix],
        slope_per_row=sl_on[clean_ix],
        rate_key="log_rate_on",
        target_key="pause",
    )
    print_summary("O3b Clean-only subset of all-trigger LOO predictions", res_on_clean_sub)

    dswp_retro_ge05 = [r for r in dswp_t590 if r["pause"] >= 0.50]
    res_retro_p, *_ = eval_loo(dswp_retro_ge05, base_t590, "log_rate_med", target_key="pause")
    print_summary("O3c Matched Retrospective LOO (pause>=0.50, target=P)", res_retro_p)
    dswp_retro_ge05_rem = [dict(r, pause=r["pause"] - 0.50) for r in dswp_retro_ge05]
    res_retro_prem, *_ = eval_loo(dswp_retro_ge05_rem, base_t590, "log_rate_med", target_key="pause")
    print_summary("O3d Matched Retrospective LOO (pause>=0.50, target=P-0.50)", res_retro_prem)

    # Diagnostic: buzz_order_in_dive instead of k_online
    base_online_bo = ("log_duration_on", "depth_m", "velocity", "log_order_buzz")
    res_on_bo, *_ = eval_loo(dswp_on, base_online_bo, "log_rate_on", target_key="pause")
    print(
        f"  [Edge-case check] buzz_order_in_dive vs k_online: eqMSE "
        f"{res_on_bo['eq_base']:.6f} -> {res_on_bo['eq_full']:.6f} "
        f"(gain={res_on_bo['eq_gain']:+.6f}, rel={res_on_bo['rel_pct']:+.2f}%)"
    )

    # Sensitivities O1 (tau = 0.30, 1.00) & O2 (g_buzz = 0.2785, K_min = 5)
    print("\n  --- Online Sensitivities O1 & O2 (DSWP LOO P_rem_reg) ---")
    for label, gb, km, tau_v in [
        ("O1a (tau=0.30, g=0.25, K=10)", 0.25, 10, 0.30),
        ("O1b (tau=1.00, g=0.25, K=10)", 0.25, 10, 1.00),
        ("O2 (tau=0.50, g=0.2785, K=5)", 0.2785, 5, 0.50),
        ("O2a (tau=0.50, g=0.2785, K=10)", 0.2785, 10, 0.50),
        ("O2b (tau=0.50, g=0.25, K=5)", 0.25, 5, 0.50),
    ]:
        rows_s, cnt_s = build_dswp_online(dswp_all, dswp_clicks, g_buzz=gb, k_min=km, tau=tau_v, skip_non_strict=True)
        res_s, *_ = eval_loo(rows_s, base_online, "log_rate_on", target_key="pause")
        p_s = eval_placebo_loo([r for r in rows_s if math.isfinite(r["prior_pause"])], base_online, "log_rate_on")
        print(
            f"  {label}: triggers={cnt_s['triggers_total']} (clean={cnt_s['triggers_clean']}, "
            f"prem={cnt_s['triggers_premature']}, non_trig_buzz={cnt_s['non_triggered_buzzes']})"
        )
        print_summary(f"  {label}", res_s)
        print_placebo(f"  {label} placebo", p_s)

    # =======================================================================
    # PART 3: Secondary Ocean Check (Azores S744A)
    # =======================================================================
    print("\n=== PART 3: SECONDARY OCEAN CHECK (AZORES S744A) ===")
    az_c = Counter()
    az_elig: list[dict] = []
    az_elig_bdepth: list[dict] = []
    for r in azores_ann:
        az_c["valid_clbuzz"] += 1
        has_p = math.isfinite(r["pause"]) and r["pause"] >= 0.0
        has_d = math.isfinite(r["depth_m"])
        if not has_p:
            az_c["no_following_clreg"] += 1
        if not has_d:
            az_c["no_preceding_clreg_depth"] += 1
        if has_p and has_d:
            az_c["eligible_causal_depth"] += 1
            az_elig.append(r)
        if has_p and math.isfinite(r["buzz_depth"]):
            az_elig_bdepth.append(dict(r, depth_m=r["buzz_depth"]))
    print(f"  Azores raw counts: {dict(azores_counts)}")
    print(f"  Azores annotated reconciliation: {dict(az_c)}")

    # Zero-shot retrospective DSWP -> Azores
    dswp_harm_med = [
        r for r in dswp_all
        if all(math.isfinite(r[k]) for k in base_harm + ("pause", "log_rate_med")) and r["pause"] >= 0.0
    ]
    res_az_zs, _, _ = eval_transfer(dswp_harm_med, az_elig, base_harm, "log_rate_med")
    print_summary("Zero-shot Retrospective DSWP -> Azores (causal depth, N=105)", res_az_zs)

    dswp_hm_pairs = [r for r in dswp_harm_med if math.isfinite(r["prior_pause"]) and r["prior_pause"] >= 0.0]
    az_pairs = [r for r in az_elig if math.isfinite(r["prior_pause"]) and r["prior_pause"] >= 0.0]
    plac_az_refit = eval_placebo_transfer(dswp_hm_pairs, az_pairs, base_harm, "log_rate_med", fixed_forward_model=False)
    plac_az_fixed = eval_placebo_transfer(dswp_hm_pairs, az_pairs, base_harm, "log_rate_med", fixed_forward_model=True)
    print_placebo("Placebo DSWP -> Azores (refit bwd)", plac_az_refit)
    print_placebo("Placebo DSWP -> Azores (fixed fwd model on P_{k-1})", plac_az_fixed)

    # Edge-case check: buzz_depth fallback (N=107, 25 dives)
    res_az_bd, _, _ = eval_transfer(dswp_harm_med, az_elig_bdepth, base_harm, "log_rate_med")
    print(
        f"  [Edge-case check] Azores buzz_depth fallback (N={res_az_bd['n']}, dives={res_az_bd['n_groups']}): "
        f"eqMSE {res_az_bd['eq_base']:.6f} -> {res_az_bd['eq_full']:.6f} "
        f"(gain={res_az_bd['eq_gain']:+.6f}, rel={res_az_bd['rel_pct']:+.2f}%, rot_p={res_az_bd['rot_p']:.4f})"
    )

    # Within-Azores LOO-dive CV (base, + has_prey_echo, + log_min_prey_range)
    print("\n  --- Within-Azores LOO-dive CV & Prey-Echo Rival ---")
    res_az_loo_base, *_ = eval_loo(az_elig, base_harm, "log_rate_med")
    print_summary("Within-Azores LOO (BASE_HARM, N=105, 24 dives)", res_az_loo_base)

    res_az_loo_echo_all, *_ = eval_loo(az_elig, base_harm + ("has_prey_echo",), "log_rate_med")
    print_summary("Within-Azores LOO (+ has_prey_echo, all N=105, 24 dives)", res_az_loo_echo_all)

    az_echo_scored = [r for r in az_elig if r["echo_scored"]]
    res_az_loo_base_sc, *_ = eval_loo(az_echo_scored, base_harm, "log_rate_med")
    res_az_loo_echo_sc, *_ = eval_loo(az_echo_scored, base_harm + ("has_prey_echo",), "log_rate_med")
    print_summary("Within-Azores LOO (BASE_HARM on echo-scored N=103, 22 dives)", res_az_loo_base_sc)
    print_summary("Within-Azores LOO (+ has_prey_echo on echo-scored N=103, 22 dives)", res_az_loo_echo_sc)

    az_with_range = [r for r in az_elig if math.isfinite(r["log_min_prey_range"])]
    res_az_loo_base_rng, *_ = eval_loo(az_with_range, base_harm, "log_rate_med")
    res_az_loo_rng, *_ = eval_loo(az_with_range, base_harm + ("log_min_prey_range",), "log_rate_med")
    res_az_loo_rng_full, *_ = eval_loo(az_with_range, base_harm + ("log_min_prey_range_full",), "log_rate_med")
    print_summary("Within-Azores LOO (BASE_HARM on range-present N=50, 18 dives)", res_az_loo_base_rng)
    print_summary("Within-Azores LOO (+ log_min_prey_range in-win, N=50, 18 dives)", res_az_loo_rng)
    print_summary("Within-Azores LOO (+ log_min_prey_range full-trace, N=50, 18 dives)", res_az_loo_rng_full)

    # 100% Blind Online Transfer: DSWP Online -> Azores CLclean
    print("\n  --- 100% Blind Online Transfer: DSWP Online -> Azores CLclean ---")
    az_on_all, az_on_counts = build_azores_online(azores_streams, g_buzz=0.25, k_min=10, tau=0.50)
    print(f"  Azores CLclean blind trigger reconciliation: {dict(az_on_counts)}")

    base_on_harm = ("log_duration_on", "depth_m", "log_order")
    az_on_blind_reg = [
        r for r in az_on_all
        if all(math.isfinite(r[k]) for k in base_on_harm + ("log_rate_on", "pause"))
    ]
    az_on_any = [
        r for r in az_on_all
        if all(math.isfinite(r[k]) for k in base_on_harm + ("log_rate_on", "p_rem_any"))
    ]
    az_on_ann_reg = [
        r for r in az_on_all
        if all(math.isfinite(r[k]) for k in base_on_harm + ("log_rate_on", "p_rem_ann_reg"))
    ]

    res_az_on_reg, _, _ = eval_transfer(dswp_on, az_on_blind_reg, base_on_harm, "log_rate_on", target_key="pause", train_target_key="pause")
    print_summary("Blind Online DSWP -> Azores P_rem_reg_blind", res_az_on_reg)

    dswp_on_pairs_h = [r for r in dswp_on if math.isfinite(r["prior_pause"])]
    az_on_pairs = [r for r in az_on_blind_reg if math.isfinite(r["prior_pause"])]
    plac_az_on_refit = eval_placebo_transfer(dswp_on_pairs_h, az_on_pairs, base_on_harm, "log_rate_on", fixed_forward_model=False)
    plac_az_on_fixed = eval_placebo_transfer(dswp_on_pairs_h, az_on_pairs, base_on_harm, "log_rate_on", fixed_forward_model=True)
    print_placebo("Placebo Blind Online DSWP -> Azores (refit bwd)", plac_az_on_refit)
    print_placebo("Placebo Blind Online DSWP -> Azores (fixed fwd model)", plac_az_on_fixed)

    # Secondary target P_rem_any (trained on DSWP P_rem_any, and check trained on DSWP P_rem_reg)
    res_az_on_any_m1, _, _ = eval_transfer(dswp_on, az_on_any, base_on_harm, "log_rate_on", target_key="p_rem_any", train_target_key="p_rem_any")
    res_az_on_any_m2, _, _ = eval_transfer(dswp_on, az_on_any, base_on_harm, "log_rate_on", target_key="p_rem_any", train_target_key="pause")
    print_summary("Blind Online DSWP -> Azores P_rem_any (trained on DSWP P_rem_any)", res_az_on_any_m1)
    print_summary("Blind Online DSWP -> Azores P_rem_any (trained on DSWP P_rem_reg)", res_az_on_any_m2)

    # Annotated CLreg audit target
    res_az_on_ann, _, _ = eval_transfer(dswp_on, az_on_ann_reg, base_on_harm, "log_rate_on", target_key="p_rem_ann_reg", train_target_key="pause")
    print_summary("Blind Online DSWP -> Azores annotated CLreg audit", res_az_on_ann)

    # Edge-case check: log(k_online) vs log1p(k_online)
    base_on_rawk = ("log_duration_on", "depth_m", "log_k_online_raw")
    res_az_on_rawk, _, _ = eval_transfer(dswp_on, az_on_blind_reg, base_on_rawk, "log_rate_on", target_key="pause", train_target_key="pause")
    print(
        f"  [Edge-case check] Azores blind online with ln(k_online) instead of ln(1+k_online): "
        f"eqMSE {res_az_on_rawk['eq_base']:.6f} -> {res_az_on_rawk['eq_full']:.6f} "
        f"(gain={res_az_on_rawk['eq_gain']:+.6f}, rel={res_az_on_rawk['rel_pct']:+.2f}%)"
    )

    print("\n[DONE] Independent verification script completed cleanly.")


if __name__ == "__main__":
    main()
