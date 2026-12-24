#!/usr/bin/env python3
"""Offline replay reproducing all T-1418 metrics from wearer-physics-rows.tsv.

Reads only the committed derived feature table (experiments/wearer-physics-rows.tsv)
and verifies all archive SHA-256 manifest formatting (64-hex entries) without
re-downloading audio or needing external datasets.

Reports BOTH:
  1. All 710 eligible tag codas (frozen primary run from wearer_physics.py)
  2. Clean 595-coda panel excluding source-uncertain sw140b_Coda_27 (83) and
     sw143a_Coda_8 (32), which triggers the frozen FAILED rule (plan line 89).

Also computes the planned checks omitted from the frozen primary scorer:
  - Per-fold 2-date LODO boat-clip scores (plan line 71)
  - All-row LODO models evaluated on unclipped codas (plan line 65)
  - Stratified within-(tag, lvl_q) permutation tests for BOTH M3 log-loss gain
    and M2 AUC, under BOTH feature-shuffling (frozen code) and label-shuffling
    (plan line 68)
  - Recording-grouped (file_stem) bootstrap 95% confidence intervals (plan line 76)
  - Per-tag breakdown and dual-tag 11/11 loudness check
"""
from __future__ import annotations

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

PHYS_COLS = ["env_coh", "wav_coh", "ipi_mad_log", "acf_peak", "d2m_db", "p0_share"]
COH4_COLS = ["env_coh", "wav_coh", "ipi_mad_log", "acf_peak"]
BASE_REL_COLS = ["rel_level_db", "snr_db"]
BASE_RAW_COLS = ["peak_dbfs", "snr_db"]
BASE_CLIP_COLS = ["rel_level_db", "snr_db", "clipped_frac"]
DISPUTED_SHEETS = frozenset({"sw140b_Coda_27", "sw143a_Coda_8"})


def _flt(row: dict[str, str], key: str) -> float:
    return float(row[key]) if row[key] != "" else float("nan")


def _fit_logreg(X: np.ndarray, y: np.ndarray, reg: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    Xs = (X - mu) / sd
    d = Xs.shape[1]

    def obj(params: np.ndarray) -> tuple[float, np.ndarray]:
        w, b = params[:d], params[d]
        z = np.clip(Xs @ w + b, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        nll = float(np.sum(np.logaddexp(0.0, z) - y * z) + 0.5 * reg * np.dot(w, w))
        diff = p - y
        return nll, np.append(Xs.T @ diff + reg * w, float(np.sum(diff)))

    res = minimize(obj, np.zeros(d + 1), jac=True, method="L-BFGS-B")
    return mu, sd, res.x[:d], float(res.x[d])


def _fit_logreg_fast(X: np.ndarray, y: np.ndarray, reg: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Exact damped Newton-Raphson ridge logistic regression (matches L-BFGS-B to <1e-7)."""
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    n, d = X.shape
    Z = np.empty((n, d + 1), dtype=np.float64)
    Z[:, :d] = (X - mu) / sd
    Z[:, d] = 1.0
    theta = np.zeros(d + 1, dtype=np.float64)
    pen_diag = np.full(d + 1, reg, dtype=np.float64)
    pen_diag[d] = 0.0
    eye = np.diag(pen_diag + 1e-12)
    yf = y.astype(np.float64, copy=False)
    for _ in range(25):
        z = np.clip(Z @ theta, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        grad = Z.T @ (p - yf) + pen_diag * theta
        wt = p * (1.0 - p)
        hess = (Z * wt[:, None]).T @ Z + eye
        step = np.linalg.solve(hess, grad)
        theta -= step
        if float(np.max(np.abs(step))) < 1e-9:
            break
    return mu, sd, theta[:d], float(theta[d])


def _pred(model: tuple[np.ndarray, np.ndarray, np.ndarray, float], X: np.ndarray) -> np.ndarray:
    mu, sd, w, b = model
    z = np.clip(((X - mu) / sd) @ w + b, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def _auc(y: np.ndarray, s: np.ndarray) -> float:
    y = np.asarray(y, dtype=int)
    s = np.asarray(s, dtype=np.float64)
    np_ = int(np.sum(y == 1))
    nn_ = int(np.sum(y == 0))
    if np_ == 0 or nn_ == 0:
        return float("nan")
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s), dtype=np.float64)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[order[j + 1]] == s[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return float((np.sum(ranks[y == 1]) - np_ * (np_ + 1) / 2.0) / (np_ * nn_))


def _ll_bits(y: np.ndarray, p: np.ndarray) -> float:
    p = np.clip(np.asarray(p, dtype=np.float64), 1e-6, 1.0 - 1e-6)
    y = np.asarray(y, dtype=np.float64)
    return float(-np.mean(y * np.log2(p) + (1.0 - y) * np.log2(1.0 - p)))


def _brier(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def _ba(y: np.ndarray, p: np.ndarray) -> float:
    y = np.asarray(y, dtype=int)
    pred = (np.asarray(p) >= 0.5).astype(int)
    if not np.any(y == 1) or not np.any(y == 0):
        return float("nan")
    return 0.5 * (float(np.mean(pred[y == 1] == 1)) + float(np.mean(pred[y == 0] == 0)))


def _ece10(y: np.ndarray, p: np.ndarray) -> float:
    y = np.asarray(y, dtype=np.float64)
    p = np.asarray(p, dtype=np.float64)
    n = len(y)
    if n == 0:
        return float("nan")
    tot = 0.0
    for b in range(10):
        lo, hi = b / 10.0, (b + 1) / 10.0
        m = (p >= lo) & (p <= hi if b == 9 else p < hi)
        if np.any(m):
            tot += (np.sum(m) / n) * abs(float(np.mean(y[m])) - float(np.mean(p[m])))
    return float(tot)


def _mat(pool: list[dict[str, str]], cols: list[str]) -> np.ndarray:
    return np.array([[_flt(r, c) for c in cols] for r in pool], dtype=np.float64)


def _cluster_boot_oof(
    pool: list[dict[str, str]],
    dates: list[str],
    y: np.ndarray,
    p1: np.ndarray,
    p2: np.ndarray,
    p3: np.ndarray,
    n_boot: int = 2000,
    seed: int = 2026,
) -> dict[str, tuple[float, float]]:
    """Recording-grouped (file_stem) bootstrap 95% CIs stratified by date."""
    rng = np.random.default_rng(seed)
    by_date_rec: dict[str, dict[str, list[int]]] = {d: defaultdict(list) for d in dates}
    for i, r in enumerate(pool):
        by_date_rec[r["date"]][r["file_stem"]].append(i)
    date_recs = {d: sorted(by_date_rec[d].keys()) for d in dates}
    dlls, daucs, a2s, a1s, a3s = [], [], [], [], []
    for _ in range(n_boot):
        d_dll, d_a1, d_a2, d_a3 = [], [], [], []
        ok = True
        for d in dates:
            recs = date_recs[d]
            drawn = rng.choice(recs, size=len(recs), replace=True)
            idxs = [idx for rc in drawn for idx in by_date_rec[d][rc]]
            yd = y[idxs]
            if len(np.unique(yd)) < 2:
                ok = False
                break
            d_dll.append(_ll_bits(yd, p1[idxs]) - _ll_bits(yd, p3[idxs]))
            d_a1.append(_auc(yd, p1[idxs]))
            d_a2.append(_auc(yd, p2[idxs]))
            d_a3.append(_auc(yd, p3[idxs]))
        if ok:
            dlls.append(float(np.mean(d_dll)))
            a1s.append(float(np.mean(d_a1)))
            a2s.append(float(np.mean(d_a2)))
            a3s.append(float(np.mean(d_a3)))
            daucs.append(float(np.mean(d_a3) - np.mean(d_a1)))
    ci = lambda arr: (float(np.percentile(arr, 2.5)), float(np.percentile(arr, 97.5)))
    return {
        "dLL": ci(dlls),
        "dAUC": ci(daucs),
        "M2_AUC": ci(a2s),
        "M1_AUC": ci(a1s),
        "M3_AUC": ci(a3s),
        "n_valid": (float(len(dlls)), float(n_boot)),
    }


def _perm_tests(
    pool: list[dict[str, str]],
    dates: list[str],
    lvl_q_map: dict[str, str],
    obs_dll: float,
    obs_m2_auc: float,
    n_perm: int = 1000,
    seed: int = 4207,
) -> dict[str, tuple[float, float]]:
    """Stratified within-(tag, lvl_q) permutations under BOTH feature-shuffle and label-shuffle."""
    y = np.array([int(r["is_wearer"]) for r in pool], dtype=int)
    d_arr = np.array([r["date"] for r in pool])
    Xr = _mat(pool, BASE_REL_COLS)
    Xp = _mat(pool, PHYS_COLS)
    Xc = np.hstack([Xr, Xp])
    strata: dict[tuple[str, str], list[int]] = defaultdict(list)
    for i, r in enumerate(pool):
        strata[(r["tag"], lvl_q_map[r["view_id"]])].append(i)
    strata_lists = [idxs for idxs in strata.values() if len(idxs) > 1]

    # Precompute M1_rel mean LL for feature-shuffle (Xr, y invariant)
    m1_lls = []
    for d in dates:
        tr, te = d_arr != d, d_arr == d
        m1_lls.append(_ll_bits(y[te], _pred(_fit_logreg_fast(Xr[tr], y[tr]), Xr[te])))
    m1_ll_mean = float(np.mean(m1_lls))

    # 1. Feature-shuffle (exact frozen-code design)
    rng_f = np.random.default_rng(seed)
    ge_fdll = ge_fauc = 0
    f_dlls, f_aucs = [], []
    for _ in range(n_perm):
        Xpp = Xp.copy()
        for idxs in strata_lists:
            Xpp[idxs] = Xp[rng_f.permutation(idxs)]
        Xcp = np.hstack([Xr, Xpp])
        l3s, a2s = [], []
        for d in dates:
            tr, te = d_arr != d, d_arr == d
            l3s.append(_ll_bits(y[te], _pred(_fit_logreg_fast(Xcp[tr], y[tr]), Xcp[te])))
            a2s.append(_auc(y[te], _pred(_fit_logreg_fast(Xpp[tr], y[tr]), Xpp[te])))
        g = m1_ll_mean - float(np.mean(l3s))
        a = float(np.mean(a2s))
        f_dlls.append(g)
        f_aucs.append(a)
        if g >= obs_dll:
            ge_fdll += 1
        if a >= obs_m2_auc:
            ge_fauc += 1

    # 2. Label-shuffle (literal plan line 68 design)
    rng_l = np.random.default_rng(seed)
    ge_ldll = ge_lauc = 0
    l_dlls, l_aucs = [], []
    for _ in range(n_perm):
        yp = y.copy()
        for idxs in strata_lists:
            yp[idxs] = y[rng_l.permutation(idxs)]
        l1s, l3s, a2s = [], [], []
        ok = True
        for d in dates:
            tr, te = d_arr != d, d_arr == d
            if len(np.unique(yp[tr])) < 2 or len(np.unique(yp[te])) < 2:
                ok = False
                break
            l1s.append(_ll_bits(yp[te], _pred(_fit_logreg_fast(Xr[tr], yp[tr]), Xr[te])))
            l3s.append(_ll_bits(yp[te], _pred(_fit_logreg_fast(Xc[tr], yp[tr]), Xc[te])))
            a2s.append(_auc(yp[te], _pred(_fit_logreg_fast(Xp[tr], yp[tr]), Xp[te])))
        if not ok:
            continue
        g = float(np.mean(l1s) - np.mean(l3s))
        a = float(np.mean(a2s))
        l_dlls.append(g)
        l_aucs.append(a)
        if g >= obs_dll:
            ge_ldll += 1
        if a >= obs_m2_auc:
            ge_lauc += 1

    return {
        "feat_dLL": (float(np.median(f_dlls)), (ge_fdll + 1) / (n_perm + 1)),
        "feat_M2": (float(np.median(f_aucs)), (ge_fauc + 1) / (n_perm + 1)),
        "label_dLL": (float(np.median(l_dlls)), (ge_ldll + 1) / (len(l_dlls) + 1)),
        "label_M2": (float(np.median(l_aucs)), (ge_lauc + 1) / (len(l_aucs) + 1)),
    }


def _evaluate_panel(
    pool: list[dict[str, str]],
    boat: list[dict[str, str]],
    dates: list[str],
    panel_name: str,
    check_stored_oof: bool = False,
    n_perm: int = 1000,
    n_boot: int = 2000,
) -> dict[str, object]:
    print(f"\n==================== {panel_name} (n={len(pool)}) ====================")
    for d in dates:
        sub = [r for r in pool if r["date"] == d]
        w = sum(int(r["is_wearer"]) for r in sub)
        u = [r for r in sub if r["clipped_any"] == "0"]
        uw = sum(int(r["is_wearer"]) for r in u)
        n_rec = len({r["file_stem"] for r in sub})
        print(f"  {d}: n={len(sub)}, wearers={w}, unclipped={len(u)}, uncl_wearers={uw}, recordings={n_rec}")

    # Recompute label-free per-tag loudness quartiles within this panel
    lvl_q_map: dict[str, str] = {}
    for tag in sorted({r["tag"] for r in pool}):
        sub = [r for r in pool if r["tag"] == tag]
        qs = np.quantile([_flt(r, "rel_level_db") for r in sub], [0.25, 0.5, 0.75])
        for r in sub:
            lvl_q_map[r["view_id"]] = str(int(np.searchsorted(qs, _flt(r, "rel_level_db"))))

    # Fit all-row LODO models with L-BFGS-B
    model_specs = [
        ("M0_prior", [], "m0_oof_p"),
        ("M1_raw", BASE_RAW_COLS, "m1_raw_oof_p"),
        ("M1_rel", BASE_REL_COLS, "m1_rel_oof_p"),
        ("M1_clip", BASE_CLIP_COLS, "m1_clip_oof_p"),
        ("M2_phys6", PHYS_COLS, "m2_oof_p"),
        ("M3_rel+phys6", BASE_REL_COLS + PHYS_COLS, "m3_oof_p"),
        ("M2_coh4", COH4_COLS, ""),
    ]
    oof: dict[str, dict[str, float]] = {m: {} for m, _, _ in model_specs}
    fold_models: dict[str, dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, float]]] = {d: {} for d in dates}
    max_stored_diff = 0.0

    for d in dates:
        tr = [r for r in pool if r["date"] != d]
        te = [r for r in pool if r["date"] == d]
        ytr = np.array([int(r["is_wearer"]) for r in tr], dtype=int)
        for label, cols, stored_col in model_specs:
            if not cols:
                p_te = np.full(len(te), float(np.mean(ytr)))
            else:
                mdl = _fit_logreg(_mat(tr, cols), ytr)
                fold_models[d][label] = mdl
                p_te = _pred(mdl, _mat(te, cols))
            for i, r in enumerate(te):
                oof[label][r["view_id"]] = float(p_te[i])
                if check_stored_oof and stored_col:
                    max_stored_diff = max(max_stored_diff, abs(float(p_te[i]) - _flt(r, stored_col)))

    if check_stored_oof:
        print(f"Refit OOF reproducibility max |diff| vs stored TSV: {max_stored_diff:.2e}")

    # All-row summary
    res: dict[str, tuple[list[float], ...]] = {}
    for label, _, _ in model_specs:
        aucs, bas, lls, brs, eces, ab_accs, ab_rates = [], [], [], [], [], [], []
        for d in dates:
            sub = [r for r in pool if r["date"] == d]
            y = np.array([int(r["is_wearer"]) for r in sub])
            p = np.array([oof[label][r["view_id"]] for r in sub])
            aucs.append(_auc(y, p))
            bas.append(_ba(y, p))
            lls.append(_ll_bits(y, p))
            brs.append(_brier(y, p))
            eces.append(_ece10(y, p))
            dec = (p <= 0.2) | (p >= 0.8)
            ab_rates.append(float(1.0 - np.mean(dec)))
            ab_accs.append(_ba(y[dec], p[dec]) if np.any(dec) else float("nan"))
        res[label] = (aucs, bas, lls, brs, eces, ab_accs, ab_rates)
        ab_acc_mean = float(np.nanmean(ab_accs)) if any(not np.isnan(v) for v in ab_accs) else float("nan")
        print(
            f"{label:12s} | AUC={np.mean(aucs):.4f} BA={np.mean(bas):.4f} LL={np.mean(lls):.4f} "
            f"Brier={np.mean(brs):.4f} ECE={np.mean(eces):.4f} abAcc={ab_acc_mean:.4f} abRate={np.mean(ab_rates):.3f}"
        )
        if label in ("M1_rel", "M2_phys6", "M3_rel+phys6"):
            for i, d in enumerate(dates):
                print(
                    f"    {d}: AUC={aucs[i]:.4f} BA={bas[i]:.4f} LL={lls[i]:.4f} "
                    f"Brier={brs[i]:.4f} ECE={eces[i]:.4f} abRate={ab_rates[i]:.3f}"
                )

    # Per-tag breakdown
    print("Per-tag breakdown (M1_rel / M2_phys6 / M3_rel+phys6):")
    for tag in sorted({r["tag"] for r in pool}):
        sub = [r for r in pool if r["tag"] == tag]
        y = np.array([int(r["is_wearer"]) for r in sub])
        p1 = np.array([oof["M1_rel"][r["view_id"]] for r in sub])
        p2 = np.array([oof["M2_phys6"][r["view_id"]] for r in sub])
        p3 = np.array([oof["M3_rel+phys6"][r["view_id"]] for r in sub])
        print(
            f"  {tag:6s} (n={len(sub):3d}, w={int(np.sum(y)):3d}): "
            f"M1 AUC={_auc(y, p1):.3f} LL={_ll_bits(y, p1):.3f} | "
            f"M2 AUC={_auc(y, p2):.3f} BA={_ba(y, p2):.3f} ECE={_ece10(y, p2):.3f} | "
            f"M3 AUC={_auc(y, p3):.3f} LL={_ll_bits(y, p3):.3f}"
        )

    # Univariate AUCs
    print("Univariate AUCs (equal-date mean):")
    for c in ["rel_level_db", "snr_db", "wav_coh", "env_coh", "acf_peak", "ipi_mad_ms", "d2m_db", "p0_share"]:
        vals = [
            _auc([int(r["is_wearer"]) for r in pool if r["date"] == d], [_flt(r, c) for r in pool if r["date"] == d])
            for d in dates
        ]
        print(f"  {c:13s}: " + "  ".join(f"{d}={v:.3f}" for d, v in zip(dates, vals)) + f"  mean={np.mean(vals):.3f}")

    # All-row models evaluated on unclipped codas (plan line 65)
    uncl = [r for r in pool if r["clipped_any"] == "0"]
    print(f"All-row models evaluated on unclipped codas (n={len(uncl)}):")
    for label in ("M1_rel", "M2_phys6", "M3_rel+phys6"):
        aucs = [_auc([int(r["is_wearer"]) for r in uncl if r["date"] == d], [oof[label][r["view_id"]] for r in uncl if r["date"] == d]) for d in dates]
        lls = [_ll_bits([int(r["is_wearer"]) for r in uncl if r["date"] == d], [oof[label][r["view_id"]] for r in uncl if r["date"] == d]) for d in dates]
        print(f"  ALL->UNCL {label:12s}: AUC={np.mean(aucs):.4f} ({[round(v, 3) for v in aucs]}) LL={np.mean(lls):.4f} ({[round(v, 3) for v in lls]})")

    # Unclipped-only LODO refit
    u_m1_ll, u_m3_ll, u_m1_auc, u_m2_auc, u_m3_auc = [], [], [], [], []
    p1u_arr = np.empty(len(uncl))
    p2u_arr = np.empty(len(uncl))
    p3u_arr = np.empty(len(uncl))
    idx_u = {r["view_id"]: i for i, r in enumerate(uncl)}
    for d in dates:
        tr = [r for r in uncl if r["date"] != d]
        te = [r for r in uncl if r["date"] == d]
        ytr = np.array([int(r["is_wearer"]) for r in tr], dtype=int)
        yte = np.array([int(r["is_wearer"]) for r in te], dtype=int)
        p1 = _pred(_fit_logreg(_mat(tr, BASE_REL_COLS), ytr), _mat(te, BASE_REL_COLS))
        p2 = _pred(_fit_logreg(_mat(tr, PHYS_COLS), ytr), _mat(te, PHYS_COLS))
        p3 = _pred(_fit_logreg(_mat(tr, BASE_REL_COLS + PHYS_COLS), ytr), _mat(te, BASE_REL_COLS + PHYS_COLS))
        for i, r in enumerate(te):
            k = idx_u[r["view_id"]]
            p1u_arr[k], p2u_arr[k], p3u_arr[k] = p1[i], p2[i], p3[i]
        u_m1_ll.append(_ll_bits(yte, p1))
        u_m3_ll.append(_ll_bits(yte, p3))
        u_m1_auc.append(_auc(yte, p1))
        u_m2_auc.append(_auc(yte, p2))
        u_m3_auc.append(_auc(yte, p3))
    obs_u_dll = float(np.mean(u_m1_ll) - np.mean(u_m3_ll))
    obs_u_m2 = float(np.mean(u_m2_auc))
    print(
        f"Unclipped LODO refit (n={len(uncl)}): "
        f"M1_rel AUC={np.mean(u_m1_auc):.4f} LL={np.mean(u_m1_ll):.4f} | "
        f"M2 AUC={obs_u_m2:.4f} ({[round(v, 3) for v in u_m2_auc]}) | "
        f"M3 AUC={np.mean(u_m3_auc):.4f} LL={np.mean(u_m3_ll):.4f} (dLL={obs_u_dll:+.4f})"
    )

    # Recording-grouped bootstrap 95% CIs (plan line 76)
    ya = np.array([int(r["is_wearer"]) for r in pool], dtype=int)
    p1a = np.array([oof["M1_rel"][r["view_id"]] for r in pool])
    p2a = np.array([oof["M2_phys6"][r["view_id"]] for r in pool])
    p3a = np.array([oof["M3_rel+phys6"][r["view_id"]] for r in pool])
    yu = np.array([int(r["is_wearer"]) for r in uncl], dtype=int)
    ci_uncl = _cluster_boot_oof(uncl, dates, yu, p1u_arr, p2u_arr, p3u_arr, n_boot=n_boot)
    ci_all = _cluster_boot_oof(pool, dates, ya, p1a, p2a, p3a, n_boot=n_boot)
    um = np.array([r["clipped_any"] == "0" for r in pool])
    ci_a2u = _cluster_boot_oof(uncl, dates, ya[um], p1a[um], p2a[um], p3a[um], n_boot=n_boot)
    print(
        f"Recording-grouped 95% CIs (B={n_boot}, clusters=file_stem):\n"
        f"  Uncl refit: M3-M1 dLL=[{ci_uncl['dLL'][0]:+.4f}, {ci_uncl['dLL'][1]:+.4f}], "
        f"dAUC=[{ci_uncl['dAUC'][0]:+.4f}, {ci_uncl['dAUC'][1]:+.4f}], M2 AUC=[{ci_uncl['M2_AUC'][0]:.4f}, {ci_uncl['M2_AUC'][1]:.4f}]\n"
        f"  All-row   : M3-M1 dLL=[{ci_all['dLL'][0]:+.4f}, {ci_all['dLL'][1]:+.4f}], "
        f"dAUC=[{ci_all['dAUC'][0]:+.4f}, {ci_all['dAUC'][1]:+.4f}], M2 AUC=[{ci_all['M2_AUC'][0]:.4f}, {ci_all['M2_AUC'][1]:.4f}]\n"
        f"  All->Uncl : M3-M1 dLL=[{ci_a2u['dLL'][0]:+.4f}, {ci_a2u['dLL'][1]:+.4f}], "
        f"dAUC=[{ci_a2u['dAUC'][0]:+.4f}, {ci_a2u['dAUC'][1]:+.4f}], M2 AUC=[{ci_a2u['M2_AUC'][0]:.4f}, {ci_a2u['M2_AUC'][1]:.4f}]"
    )

    # Permutation nulls: feature-shuffle AND label-shuffle, for M3 dLL AND M2 AUC
    obs_a_dll = float(np.mean(res["M1_rel"][2]) - np.mean(res["M3_rel+phys6"][2]))
    obs_a_m2 = float(np.mean(res["M2_phys6"][0]))
    pu = _perm_tests(uncl, dates, lvl_q_map, obs_u_dll, obs_u_m2, n_perm=n_perm)
    pa = _perm_tests(pool, dates, lvl_q_map, obs_a_dll, obs_a_m2, n_perm=n_perm)
    print(
        f"Stratified (tag, lvl_q) perm nulls (n={n_perm}):\n"
        f"  Uncl feature-shuffle: M3 dLL med={pu['feat_dLL'][0]:+.4f} p={pu['feat_dLL'][1]:.4f} | M2 AUC med={pu['feat_M2'][0]:.4f} p={pu['feat_M2'][1]:.4f}\n"
        f"  Uncl label-shuffle  : M3 dLL med={pu['label_dLL'][0]:+.4f} p={pu['label_dLL'][1]:.4f} | M2 AUC med={pu['label_M2'][0]:.4f} p={pu['label_M2'][1]:.4f}\n"
        f"  All  feature-shuffle: M3 dLL med={pa['feat_dLL'][0]:+.4f} p={pa['feat_dLL'][1]:.4f} | M2 AUC med={pa['feat_M2'][0]:.4f} p={pa['feat_M2'][1]:.4f}\n"
        f"  All  label-shuffle  : M3 dLL med={pa['label_dLL'][0]:+.4f} p={pa['label_dLL'][1]:.4f} | M2 AUC med={pa['label_M2'][0]:.4f} p={pa['label_M2'][1]:.4f}"
    )

    # Disjoint +-3.0 dB peak-level-matched pairs (note: rel_level_db = peak_dbfs - ref75, not RMS)
    def _lm(sub_pool: list[dict[str, str]]) -> tuple[int, int, int, int]:
        by_f: dict[str, list[dict[str, str]]] = defaultdict(list)
        for r in sub_pool:
            by_f[r["file_stem"]].append(r)
        w2 = w1 = tot = 0
        ds = set()
        for k in sorted(by_f):
            ws = [r for r in by_f[k] if r["is_wearer"] == "1"]
            ns = [r for r in by_f[k] if r["is_wearer"] == "0"]
            cands = sorted(
                (abs(_flt(a, "rel_level_db") - _flt(b, "rel_level_db")), i, j)
                for i, a in enumerate(ws)
                for j, b in enumerate(ns)
                if abs(_flt(a, "rel_level_db") - _flt(b, "rel_level_db")) <= 3.0
            )
            uw, un = set(), set()
            for _, i, j in cands:
                if i in uw or j in un:
                    continue
                uw.add(i)
                un.add(j)
                tot += 1
                ds.add(ws[i]["date"])
                w2 += int(oof["M2_phys6"][ws[i]["view_id"]] > oof["M2_phys6"][ns[j]["view_id"]])
                w1 += int(oof["M1_rel"][ws[i]["view_id"]] > oof["M1_rel"][ns[j]["view_id"]])
        return w2, w1, tot, len(ds)

    lm_a = _lm(pool)
    lm_u = _lm(uncl)
    print(
        f"Level-matched +-3 dB peak-level pairs: "
        f"all M2={lm_a[0]}/{lm_a[2]} ({lm_a[0]/lm_a[2]:.3f}) vs M1_rel={lm_a[1]}/{lm_a[2]} ({lm_a[1]/lm_a[2]:.3f}) ({lm_a[3]} dates) | "
        f"uncl M2={lm_u[0]}/{lm_u[2]} ({lm_u[0]/lm_u[2]:.3f}) vs M1_rel={lm_u[1]}/{lm_u[2]} ({lm_u[1]/lm_u[2]:.3f}) ({lm_u[3]} dates)"
    )

    # SNR-equalized M2 AUC (note: m2_eq_p in TSV was scored by the 710-coda LODO M2 weights)
    eq_aucs = []
    for d in dates:
        sw = [r for r in uncl if r["date"] == d and r["is_wearer"] == "1" and r["m2_eq_p"] != ""]
        sk = [r for r in uncl if r["date"] == d and r["is_wearer"] == "1" and r["m2_eq_p"] == ""]
        sn = [r for r in uncl if r["date"] == d and r["is_wearer"] == "0"]
        ys = np.array([1] * (len(sw) + len(sk)) + [0] * len(sn))
        ps = np.array([_flt(r, "m2_eq_p") for r in sw] + [_flt(r, "m2_oof_p") for r in sk] + [_flt(r, "m2_oof_p") for r in sn])
        eq_aucs.append(_auc(ys, ps))
    print(f"SNR-eq M2 AUC (stored 710-model m2_eq_p): " + "  ".join(f"{d}={v:.3f}" for d, v in zip(dates, eq_aucs)) + f"  mean={np.mean(eq_aucs):.4f}")

    # Placebos (stored 710-model m2_sh_p / m2_rv_p)
    for d in dates:
        ss = [r for r in pool if r["date"] == d and r["m2_sh_p"] != ""]
        rr = [r for r in pool if r["date"] == d and r["m2_rv_p"] != ""]
        sa = _auc([int(r["is_wearer"]) for r in ss], [_flt(r, "m2_sh_p") for r in ss]) if ss else float("nan")
        ra = _auc([int(r["is_wearer"]) for r in rr], [_flt(r, "m2_rv_p") for r in rr]) if rr else float("nan")
        print(f"Placebo {d}: -30ms shift AUC={sa:.3f} (n={len(ss)}) | reversed AUC={ra:.3f} (n={len(rr)})")

    # Same-tag stranger rejection
    far_s = [r for r in pool if r["stranger_far_ipi"] == "1"]
    hi_s = [r for r in pool if r["stranger_high_ipi"] == "1"]
    fp50 = sum(1 for r in far_s if oof["M2_phys6"][r["view_id"]] >= 0.5)
    fp80 = sum(1 for r in far_s if oof["M2_phys6"][r["view_id"]] >= 0.8)
    m1_fp50 = sum(1 for r in far_s if oof["M1_rel"][r["view_id"]] >= 0.5)
    hi_fp50 = sum(1 for r in hi_s if oof["M2_phys6"][r["view_id"]] >= 0.5)
    hi_fp80 = sum(1 for r in hi_s if oof["M2_phys6"][r["view_id"]] >= 0.8)
    print(
        f"Same-tag far-IPI (n={len(far_s)}): M2>=0.5 {fp50}/{len(far_s)} ({fp50/len(far_s):.3f}), "
        f">=0.8 {fp80}/{len(far_s)} ({fp80/len(far_s):.3f}), M1_rel>=0.5 {m1_fp50}/{len(far_s)} | "
        f"high-IPI (n={len(hi_s)}): M2>=0.5 {hi_fp50}/{len(hi_s)}, >=0.8 {hi_fp80}/{len(hi_s)}"
    )

    # Boat 2005 OOD stranger test: full 3-date model AND each 2-date LODO fold (plan line 71)
    Xb_p = _mat(boat, PHYS_COLS)
    Xb_r = _mat(boat, BASE_REL_COLS)
    m2_full = _fit_logreg(_mat(pool, PHYS_COLS), ya)
    m1_full = _fit_logreg(_mat(pool, BASE_REL_COLS), ya)
    p2_full = _pred(m2_full, Xb_p)
    p1_full = _pred(m1_full, Xb_r)
    bdates = sorted({r["date"] for r in boat})
    b_dr = [
        float(np.mean([p2_full[i] >= 0.5 for i, r in enumerate(boat) if r["date"] == bd]))
        for bd in bdates
    ]
    print(
        f"Boat 2005 OOD (n={len(boat)}, {len(bdates)} dates) full 3-date: "
        f"M2>=0.5 {int(np.sum(p2_full >= 0.5))}/{len(boat)} (eq-date={np.mean(b_dr):.3f}), "
        f">=0.8 {int(np.sum(p2_full >= 0.8))}/{len(boat)} | M1_rel>=0.5 {int(np.sum(p1_full >= 0.5))}/{len(boat)}"
    )
    for d in dates:
        p2d = _pred(fold_models[d]["M2_phys6"], Xb_p)
        p1d = _pred(fold_models[d]["M1_rel"], Xb_r)
        print(
            f"  Boat 2-date fold (excl {d}): M2>=0.5 {int(np.sum(p2d >= 0.5))}/{len(boat)}, "
            f">=0.8 {int(np.sum(p2d >= 0.8))}/{len(boat)} | M1_rel>=0.5 {int(np.sum(p1d >= 0.5))}/{len(boat)}"
        )

    # Frozen gates & verdict
    m1_l = res["M1_rel"]
    m2_l = res["M2_phys6"]
    m3_l = res["M3_rel+phys6"]
    ll_drops = [m1_l[2][i] - m3_l[2][i] for i in range(len(dates))]
    auc_rises = [m3_l[0][i] - m1_l[0][i] for i in range(len(dates))]
    g2_hits = sum(1 for i in range(len(dates)) if ll_drops[i] >= 0.05 or auc_rises[i] >= 0.02)
    perm_p = pu["feat_dLL"][1]
    g1 = float(np.mean(m2_l[0])) >= 0.75 and min(m2_l[0]) >= 0.65 and float(np.mean(m2_l[1])) >= 0.65
    g2 = (
        g2_hits >= 2
        and float(np.mean(ll_drops)) > 0.0
        and float(np.mean(u_m3_ll)) < float(np.mean(u_m1_ll))
        and float(np.mean(u_m3_auc)) > float(np.mean(u_m1_auc))
        and perm_p <= 0.05
    )
    g3 = lm_a[2] >= 20 and lm_a[3] >= 2 and (lm_a[0] / lm_a[2] > 0.60) and lm_a[0] > lm_a[1]
    g4 = float(np.mean(eq_aucs)) >= 0.65
    g5 = (float(np.mean(m2_l[4])) <= 0.12) or (float(np.nanmean(m2_l[5])) >= 0.85 and float(np.mean(m2_l[6])) <= 0.40)
    g6 = bool(far_s) and (fp50 / len(far_s) <= 0.25) and (fp80 / len(far_s) <= 0.10)
    fail_auc = float(np.mean(m2_l[0])) < 0.65
    fail_ul = (float(np.mean(u_m3_ll)) >= float(np.mean(u_m1_ll))) and (lm_a[2] > 0) and (
        lm_a[0] / lm_a[2] <= 0.55 or lm_a[0] <= lm_a[1]
    )
    fail_eq = float(np.mean(eq_aucs)) < 0.55
    verdict = "SUPPORTED" if all([g1, g2, g3, g4, g5, g6]) else ("FAILED" if (fail_auc or fail_ul or fail_eq) else "INCONCLUSIVE")
    print(
        f"GATES ({panel_name}): G1={g1} G2={g2} (dates={g2_hits}/3) G3={g3} G4={g4} G5={g5} G6={g6} | "
        f"fail_rule_line89={fail_ul} -> VERDICT={verdict}"
    )
    return {"verdict": verdict, "g2_hits": g2_hits, "ll_drops": ll_drops, "auc_rises": auc_rises}


def _check_dual_tag(rows: list[dict[str, str]]) -> None:
    ov_groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        if r["dual_group"] and r["eligible"] == "1" and not r["dual_group"].startswith("sw061b_ov:"):
            ov_groups[r["dual_group"]].append(r)
    sc_tot = sc_m2 = sc_pk = sc_rel = sc_snr = ne_fp = ne_tot = both_n = 0
    pk_diffs = []
    for gid, grp in sorted(ov_groups.items()):
        if len(grp) != 2:
            continue
        fvals = sorted(int(r["is_wearer"]) for r in grp)
        if fvals == [0, 0]:
            ne_tot += 2
            ne_fp += sum(1 for r in grp if _flt(r, "m2_oof_p") >= 0.5)
        elif fvals == [0, 1]:
            w = [r for r in grp if r["is_wearer"] == "1"][0]
            nw = [r for r in grp if r["is_wearer"] == "0"][0]
            sc_tot += 1
            sc_m2 += int(_flt(w, "m2_oof_p") > _flt(nw, "m2_oof_p"))
            sc_pk += int(_flt(w, "peak_dbfs") > _flt(nw, "peak_dbfs"))
            sc_rel += int(_flt(w, "rel_level_db") > _flt(nw, "rel_level_db"))
            sc_snr += int(_flt(w, "snr_db") > _flt(nw, "snr_db"))
            pk_diffs.append(_flt(w, "peak_dbfs") - _flt(nw, "peak_dbfs"))
        elif fvals == [1, 1]:
            both_n += 1
    print(
        f"\nS04 Dual-tag diagnostic (22 matched codas): single-credit (n={sc_tot}) "
        f"M2={sc_m2}/{sc_tot}, credited louder peak_dbfs={sc_pk}/{sc_tot} "
        f"(+{min(pk_diffs):.2f} to +{max(pk_diffs):.2f} dB), rel_level_db={sc_rel}/{sc_tot}, snr_db={sc_snr}/{sc_tot} | "
        f"neither-credit FP={ne_fp}/{ne_tot} | double-credit={both_n}"
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", type=Path, default=Path("experiments/wearer-physics-rows.tsv"))
    ap.add_argument("--sha", type=Path, default=Path("experiments/wearer-physics-archives.sha256"))
    ap.add_argument("--n-perm", type=int, default=1000)
    ap.add_argument("--n-boot", type=int, default=2000)
    args = ap.parse_args()

    sha_lines = [ln.strip() for ln in args.sha.read_text(encoding="utf-8").splitlines() if ln.strip()]
    bad = [ln for ln in sha_lines if not re.fullmatch(r"[0-9a-f]{64}  \S+", ln)]
    if bad:
        raise SystemExit(f"Malformed SHA-256 lines: {bad[:3]}")
    print(f"Manifest OK: {len(sha_lines)} SHA-256 entries")

    with open(args.tsv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    primary_all = [r for r in rows if r["panel"] == "tag_primary" and r["eligible"] == "1"]
    primary_clean = [r for r in primary_all if r["file_stem"] not in DISPUTED_SHEETS]
    boat = [r for r in rows if r["panel"] == "boat_stranger" and r["eligible"] == "1"]
    dates = sorted({r["date"] for r in primary_all})
    print(
        f"Rows total={len(rows)}, primary all={len(primary_all)}, "
        f"disputed={len(primary_all) - len(primary_clean)} (sw140b_Coda_27 + sw143a_Coda_8), "
        f"clean={len(primary_clean)}, boat={len(boat)}, dates={dates}"
    )

    _evaluate_panel(primary_all, boat, dates, "ALL 710 CODAS (frozen primary)", check_stored_oof=True, n_perm=args.n_perm, n_boot=args.n_boot)
    _evaluate_panel(primary_clean, boat, dates, "CLEAN 595 CODAS (excl sw140b_Coda_27 & sw143a_Coda_8)", check_stored_oof=False, n_perm=args.n_perm, n_boot=args.n_boot)
    _check_dual_tag(rows)


if __name__ == "__main__":
    main()
