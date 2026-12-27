#!/usr/bin/env python3
"""Out-of-run nonlinear & nonparametric amplitude control audit of T-2513 (S243C).

Implements experiments/norway-t2513-nonlinear-amp-control/plan.md verbatim.
5-fold run-level cross-validation per tag prevents run-phase leakage and overfitting.
Derived summaries only; zero raw rows or source locators printed.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
import re
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
import scipy.io

SHA_ZIP2 = "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476"
SHA_ZIP3 = "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4"
ECHO_4 = ("sw09_153a", "sw16_136a", "sw09_142a", "sw09_160a")
ECHO_4_SET = set(ECHO_4)

SEED = 20261226
N_BOOT = 2000
N_FLIPS = 999
N_FOLDS = 5
RIDGE = 1.0
T2513_FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")

DESIGN_16 = np.column_stack((np.ones(16), np.arange(16, dtype=float)))
DESIGN_17 = np.column_stack((np.ones(17), np.arange(17, dtype=float)))
Q16 = np.eye(16) - DESIGN_16 @ np.linalg.pinv(DESIGN_16)
Q17 = np.eye(17) - DESIGN_17 @ np.linalg.pinv(DESIGN_17)
PARITY_16 = np.tile([1.0, -1.0], 8) / 8.0
_E17 = np.array([1.0 if i % 2 == 0 else 0.0 for i in range(17)])
_O17 = 1.0 - _E17
MARK_PARITY_H1 = _E17 / _E17.sum() - _O17 / _O17.sum()
MARK_PARITY_H2 = _O17 / _O17.sum() - _E17 / _E17.sum()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def half_gap_score(r1: np.ndarray, r2: np.ndarray) -> np.ndarray:
    dg1 = r1 @ PARITY_16
    dg2 = -(r2 @ PARITY_16)
    s1 = np.where(np.abs(dg1) <= 0.005, 0, np.sign(dg1)).astype(np.int8)
    s2 = np.where(np.abs(dg2) <= 0.005, 0, np.sign(dg2)).astype(np.int8)
    return (s1 * s2).astype(float)


def cubic_basis(Z: np.ndarray) -> np.ndarray:
    Zc = np.clip(Z, -4.0, 4.0)
    z0, z1, z2, z3 = Zc[:, 0], Zc[:, 1], Zc[:, 2], Zc[:, 3]
    return np.column_stack([
        z0, z0 * z0, z0 * z0 * z0,
        z1, z1 * z1, z1 * z1 * z1,
        z2, z2 * z2, z2 * z2 * z2,
        z3, z3 * z3, z3 * z3 * z3,
        z0 * z2, z1 * z3, z0 * z1, z2 * z3,
    ])


def ridge_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = RIDGE) -> np.ndarray:
    mu = X_tr.mean(axis=0)
    Xtc = X_tr - mu
    Xec = X_te - mu
    y_mu = float(y_tr.mean())
    yc = y_tr - y_mu
    k = Xtc.shape[1]
    A = Xtc.T @ Xtc + lam * np.eye(k)
    w = np.linalg.solve(A, Xtc.T @ yc)
    return Xec @ w + y_mu


def bin_ridge_predict(F_tr: np.ndarray, y_tr: np.ndarray, F_te: np.ndarray, lam: float = RIDGE) -> np.ndarray:
    """Nonparametric 6x6 even quantile-bin ridge on (dp_k, dp_{k+1}) and (ds_k, ds_{k+1})."""
    edges = [np.quantile(F_tr[:, j], [1/6, 2/6, 3/6, 4/6, 5/6]) for j in range(4)]

    def to_bins(F: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        b0 = np.searchsorted(edges[0], F[:, 0], side="right")
        b1 = np.searchsorted(edges[1], F[:, 1], side="right")
        b2 = np.searchsorted(edges[2], F[:, 2], side="right")
        b3 = np.searchsorted(edges[3], F[:, 3], side="right")
        return 6 * b0 + b1, 36 + 6 * b2 + b3

    bp_tr, bs_tr = to_bins(F_tr)
    bp_te, bs_te = to_bins(F_te)
    y_mu = float(y_tr.mean())
    yc = y_tr - y_mu

    XtX = np.eye(72, dtype=float) * lam
    Xty = np.zeros(72, dtype=float)
    np.add.at(XtX, (bp_tr, bp_tr), 1.0)
    np.add.at(XtX, (bs_tr, bs_tr), 1.0)
    np.add.at(XtX, (bp_tr, bs_tr), 1.0)
    np.add.at(XtX, (bs_tr, bp_tr), 1.0)
    np.add.at(Xty, bp_tr, yc)
    np.add.at(Xty, bs_tr, yc)
    w = np.linalg.solve(XtX, Xty)
    return w[bp_te] + w[bs_te] + y_mu


def cv_score_tag(
    gaps: np.ndarray, ppeak: np.ndarray, sel90: np.ndarray, run_ids: np.ndarray
) -> dict[str, np.ndarray]:
    """Run 5-fold run-level CV amplitude/energy residualization for one tag."""
    n = len(gaps)
    logs = np.log(gaps)
    y1 = logs[:, :16] @ Q16
    y2 = logs[:, 17:33] @ Q16

    p1, p2 = ppeak[:, :17], ppeak[:, 17:34]
    s1, s2 = sel90[:, :17], sel90[:, 17:34]

    # Half-centered levels for local step modeling
    dp1_c = p1 - p1.mean(axis=1, keepdims=True)
    dp2_c = p2 - p2.mean(axis=1, keepdims=True)
    ds1_c = s1 - s1.mean(axis=1, keepdims=True)
    ds2_c = s2 - s2.mean(axis=1, keepdims=True)

    # Mark-level parity for zero-model flat-amp subsets
    d_p1 = (p1 @ Q17) @ MARK_PARITY_H1
    d_p2 = (p2 @ Q17) @ MARK_PARITY_H2
    d_s1 = (s1 @ Q17) @ MARK_PARITY_H1
    d_s2 = (s2 @ Q17) @ MARK_PARITY_H2

    # Fit additive trigger shift in MILLISECONDS (1000 * g @ Q16) so physical
    # time-walk t_k = t_k* - f(p_k, s_k) has zero 1/trend_k distortion across
    # sloping halves, and ridge=1.0 is properly scaled against ms residuals.
    g1_raw, g2_raw = gaps[:, :16], gaps[:, 17:33]
    g_all_raw = np.concatenate([g1_raw, g2_raw], axis=1)
    y_all = 1000.0 * np.concatenate([g1_raw @ Q16, g2_raw @ Q16], axis=1)  # (n, 32) in ms
    f_hc = np.stack([
        np.concatenate([dp1_c[:, :16], dp2_c[:, :16]], axis=1),
        np.concatenate([dp1_c[:, 1:17], dp2_c[:, 1:17]], axis=1),
        np.concatenate([ds1_c[:, :16], ds2_c[:, :16]], axis=1),
        np.concatenate([ds1_c[:, 1:17], ds2_c[:, 1:17]], axis=1),
    ], axis=2)  # (n, 32, 4)
    f_abs = np.stack([
        np.concatenate([p1[:, :16], p2[:, :16]], axis=1),
        np.concatenate([p1[:, 1:17], p2[:, 1:17]], axis=1),
        np.concatenate([s1[:, :16], s2[:, :16]], axis=1),
        np.concatenate([s1[:, 1:17], s2[:, 1:17]], axis=1),
    ], axis=2)  # (n, 32, 4)

    uniq_runs = np.unique(run_ids)
    n_folds = min(N_FOLDS, len(uniq_runs))
    sc_raw = half_gap_score(y1, y2)
    if n_folds < 2:
        nan_a = np.full(n, np.nan)
        return {
            "sc_raw": sc_raw,
            "sc_cv_linear": nan_a,
            "sc_cv_cubic": nan_a,
            "sc_cv_bin": nan_a,
            "sc_cv_abs_cubic": nan_a,
            "d_p1": d_p1, "d_p2": d_p2, "d_s1": d_s1, "d_s2": d_s2,
        }

    run_to_fold = {int(r): i % n_folds for i, r in enumerate(uniq_runs)}
    win_fold = np.array([run_to_fold[int(r)] for r in run_ids], dtype=np.int32)

    pred_lin = np.empty_like(y_all)
    pred_cub = np.empty_like(y_all)
    pred_bin = np.empty_like(y_all)
    pred_acub = np.empty_like(y_all)

    for f in range(n_folds):
        te_w = win_fold == f
        tr_w = ~te_w
        y_tr = y_all[tr_w].reshape(-1)
        Fhc_tr = f_hc[tr_w].reshape(-1, 4)
        Fhc_te = f_hc[te_w].reshape(-1, 4)
        Fabs_tr = f_abs[tr_w].reshape(-1, 4)
        Fabs_te = f_abs[te_w].reshape(-1, 4)

        # Standardize using training folds only
        mu_hc = Fhc_tr.mean(axis=0)
        sd_hc = np.maximum(Fhc_tr.std(axis=0), 1e-9)
        Zhc_tr = (Fhc_tr - mu_hc) / sd_hc
        Zhc_te = (Fhc_te - mu_hc) / sd_hc

        mu_ab = Fabs_tr.mean(axis=0)
        sd_ab = np.maximum(Fabs_tr.std(axis=0), 1e-9)
        Zab_tr = (Fabs_tr - mu_ab) / sd_ab
        Zab_te = (Fabs_te - mu_ab) / sd_ab

        nt = int(te_w.sum())
        pred_lin[te_w] = ridge_predict(Zhc_tr, y_tr, Zhc_te).reshape(nt, 32)
        pred_cub[te_w] = ridge_predict(cubic_basis(Zhc_tr), y_tr, cubic_basis(Zhc_te)).reshape(nt, 32)
        pred_bin[te_w] = bin_ridge_predict(Fhc_tr, y_tr, Fhc_te).reshape(nt, 32)
        pred_acub[te_w] = ridge_predict(cubic_basis(Zab_tr), y_tr, cubic_basis(Zab_te)).reshape(nt, 32)

    def score_resid(pred_ms: np.ndarray) -> np.ndarray:
        gc = np.maximum(g_all_raw - 0.001 * pred_ms, 1e-4)
        lg = np.log(gc)
        return half_gap_score(lg[:, :16] @ Q16, lg[:, 16:] @ Q16)

    return {
        "sc_raw": sc_raw,
        "sc_cv_linear": score_resid(pred_lin),
        "sc_cv_cubic": score_resid(pred_cub),
        "sc_cv_bin": score_resid(pred_bin),
        "sc_cv_abs_cubic": score_resid(pred_acub),
        "d_p1": d_p1, "d_p2": d_p2, "d_s1": d_s1, "d_s2": d_s2,
    }


def aggregate_t2513(
    win_vals: np.ndarray, tags: np.ndarray, run_ids: np.ndarray,
    mask: np.ndarray | None = None, rng_seed: int = SEED,
) -> dict:
    if mask is not None:
        win_vals, tags, run_ids = win_vals[mask], tags[mask], run_ids[mask]
    ok = np.isfinite(win_vals)
    win_vals, tags, run_ids = win_vals[ok], tags[ok], run_ids[ok]
    if len(win_vals) == 0:
        return {"floor_met": False, "n_windows": 0, "n_runs": 0, "n_days": 0}
    run_vals: dict[tuple[str, int], list[float]] = defaultdict(list)
    for v, tg, rid in zip(win_vals, tags, run_ids):
        run_vals[(str(tg), int(rid))].append(float(v))
    by_day: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for k in sorted(run_vals):
        by_day[k[0][:8]].append(k)
    days_strict = [d for d, ks in sorted(by_day.items()) if len(ks) >= 10 and sum(len(run_vals[k]) for k in ks) >= 20]
    if days_strict:
        days = days_strict
        floor_met = True
    else:
        days = sorted(by_day.keys())
        floor_met = False

    daily, weighted_runs = [], []
    for d in days:
        ks = by_day[d]
        d_tags = {k[0] for k in ks}
        pt = {tg: sum(1 for k in ks if k[0] == tg) for tg in d_tags}
        agg = 0.0
        for k in ks:
            arr = np.asarray(run_vals[k], float)
            w = 1.0 / (len(d_tags) * pt[k[0]])
            c = float(arr.mean()) * w
            weighted_runs.append(c / len(days))
            agg += c
        daily.append(agg)
    daily_arr = np.asarray(daily, float)
    w_arr = np.asarray(weighted_runs, float)
    obs = float(daily_arr.mean())
    rng = np.random.default_rng(rng_seed)
    boot = rng.choice(daily_arr, size=(N_BOOT, len(daily_arr)), replace=True).mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    rng_f = np.random.default_rng(rng_seed)
    flips = rng_f.choice((-1.0, 1.0), size=(N_FLIPS, len(w_arr))) @ w_arr
    p_up = float((1 + np.count_nonzero(flips >= obs - 1e-12)) / (N_FLIPS + 1))
    p_2s = float((1 + np.count_nonzero(np.abs(flips) >= abs(obs) - 1e-12)) / (N_FLIPS + 1))
    lodo = [float(np.delete(daily_arr, i).mean()) for i in range(len(daily_arr))] if len(daily_arr) > 1 else [obs]
    years = sorted({d[:4] for d in days})
    loyo = [float(daily_arr[[not d.startswith(y) for d in days]].mean()) for y in years] if len(years) > 1 else [obs]
    return {
        "floor_met": floor_met,
        "n_windows": int(sum(len(run_vals[k]) for d in days for k in by_day[d])),
        "n_runs": int(sum(len(by_day[d]) for d in days)),
        "n_days": len(days),
        "n_years": len(years),
        "mean": obs,
        "ci95": [float(lo), float(hi)],
        "p_flip_upper": p_up,
        "p_flip_2s": p_2s,
        "days_pos": int(np.sum(daily_arr > 0.0)),
        "days_neg": int(np.sum(daily_arr < 0.0)),
        "lodo_range": [min(lodo), max(lodo)],
        "loyo_range": [min(loyo), max(loyo)],
    }


def run_g4_calibration() -> tuple[dict, bool]:
    rng = np.random.default_rng(SEED)
    x = np.linspace(-1.0, 1.0, 40)
    trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
    out = {}
    for plant in ("true_alt_indep_amp", "nonlinear_step_timewalk", "saturating_sigmoid_timewalk"):
        gs, ps, ss, rids = [], [], [], []
        for r_i in range(20):
            for _ in range(100):
                ph = int(rng.integers(2))
                if plant == "true_alt_indep_amp":
                    g = trend * np.exp(0.12 * (-1.0) ** (np.arange(40) + ph))
                    p = rng.normal(180.0, 3.0, size=41)
                    s = p + 6.0 + rng.normal(0.0, 1.0, size=41)
                    t = np.r_[0.0, np.cumsum(g)] + rng.uniform(-0.001, 0.001, 41)
                elif plant == "nonlinear_step_timewalk":
                    p = 180.0 + 5.0 * (-1.0) ** (np.arange(41) + ph) + rng.normal(0.0, 1.0, size=41)
                    s = p + 6.0 + rng.normal(0.0, 0.5, size=41)
                    jit = rng.uniform(-0.001, 0.001, 41)
                    t = np.r_[0.0, np.cumsum(trend)] - 0.003 * (p > 180.0).astype(float) + jit
                else:
                    p = 180.0 + 5.0 * (-1.0) ** (np.arange(41) + ph) + rng.normal(0.0, 1.0, size=41)
                    s = p + 6.0 + rng.normal(0.0, 0.5, size=41)
                    jit = rng.uniform(-0.001, 0.001, 41)
                    t = np.r_[0.0, np.cumsum(trend)] - 0.0025 * np.tanh((p - 180.0) / 2.5) + jit
                og = np.diff(t[:34])
                if np.all((og >= 0.012) & (og <= 0.100)):
                    gs.append(og)
                    ps.append(p[:34])
                    ss.append(s[:34])
                    rids.append(r_i)
        cv = cv_score_tag(np.asarray(gs), np.asarray(ps), np.asarray(ss), np.asarray(rids, np.int64))
        out[plant] = {
            "n_valid": int(len(gs)),
            "score_raw": float(cv["sc_raw"].mean()),
            "score_cv_linear": float(cv["sc_cv_linear"].mean()),
            "score_cv_cubic": float(cv["sc_cv_cubic"].mean()),
            "score_cv_bin": float(cv["sc_cv_bin"].mean()),
            "score_cv_abs_cubic": float(cv["sc_cv_abs_cubic"].mean()),
        }
    t_ok = (
        out["true_alt_indep_amp"]["score_cv_linear"] >= 0.90
        and out["true_alt_indep_amp"]["score_cv_cubic"] >= 0.90
        and out["true_alt_indep_amp"]["score_cv_bin"] >= 0.90
        and out["true_alt_indep_amp"]["score_cv_abs_cubic"] >= 0.90
    )
    st_ok = (
        out["nonlinear_step_timewalk"]["score_raw"] >= 0.70
        and abs(out["nonlinear_step_timewalk"]["score_cv_bin"]) <= 0.10
    )
    sg_ok = (
        out["saturating_sigmoid_timewalk"]["score_raw"] >= 0.70
        and abs(out["saturating_sigmoid_timewalk"]["score_cv_cubic"]) <= 0.10
        and abs(out["saturating_sigmoid_timewalk"]["score_cv_bin"]) <= 0.10
    )
    return out, bool(t_ok and st_ok and sg_ok)


def run_all(zips_dir: Path) -> dict:
    assert sha256_file(zips_dir / "data_sheet_2.zip") == SHA_ZIP2
    assert sha256_file(zips_dir / "data_sheet_3.zip") == SHA_ZIP3

    all_res: dict[str, list[np.ndarray]] = defaultdict(list)
    all_tags: list[str] = []
    all_rids: list[np.ndarray] = []

    for fn in ("data_sheet_2.zip", "data_sheet_3.zip"):
        with ZipFile(zips_dir / fn) as zf:
            for name in sorted(zf.namelist()):
                m = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)
                if not m:
                    continue
                tg = m[1]
                mat = scipy.io.loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=T2513_FIELDS)
                ts, pp, s9, ck = (np.asarray(mat[f], float if f != "clipped" else np.int64) for f in T2513_FIELDS)
                gaps = np.diff(ts)
                cuts = np.r_[0, np.flatnonzero((gaps <= 0.0) | (gaps > 0.200)) + 1, len(ts)]
                good = (ck == 0) & np.isfinite(pp) & np.isfinite(s9)
                gs, ps, ss, rids = [], [], [], []
                for a, b in zip(cuts[:-1], cuts[1:]):
                    if b - a < 73 or ts[b - 1] - ts[a] < 3.0:
                        continue
                    fi, ei = np.searchsorted(ts[a:b], [ts[a] + 0.500, ts[b - 1] - 0.500]) + a
                    for w0 in range(fi, ei - 33, 34):
                        if not good[w0 : w0 + 34].all():
                            continue
                        lg = gaps[w0 : w0 + 33]
                        if not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        gs.append(lg)
                        ps.append(pp[w0 : w0 + 34])
                        ss.append(s9[w0 : w0 + 34])
                        rids.append(int(a))
                if not gs:
                    continue
                rid_arr = np.asarray(rids, np.int64)
                cv = cv_score_tag(np.asarray(gs, float), np.asarray(ps, float), np.asarray(ss, float), rid_arr)
                for k, v in cv.items():
                    all_res[k].append(v)
                all_tags.extend([tg] * len(gs))
                all_rids.append(rid_arr)

    arr = {k: np.concatenate(v) for k, v in all_res.items()}
    tags_a = np.asarray(all_tags)
    rids_a = np.concatenate(all_rids)
    is_e4 = np.isin(tags_a, sorted(ECHO_4_SET))
    flat015 = (
        (np.abs(arr["d_p1"]) <= 0.15) & (np.abs(arr["d_p2"]) <= 0.15)
        & (np.abs(arr["d_s1"]) <= 0.15) & (np.abs(arr["d_s2"]) <= 0.15)
    )
    flat025 = (
        (np.abs(arr["d_p1"]) <= 0.25) & (np.abs(arr["d_p2"]) <= 0.25)
        & (np.abs(arr["d_s1"]) <= 0.25) & (np.abs(arr["d_s2"]) <= 0.25)
    )

    metrics = ("sc_raw", "sc_cv_linear", "sc_cv_cubic", "sc_cv_bin", "sc_cv_abs_cubic")
    groups_out = {}
    for gname, gmask in (("ALL_28", np.ones(len(tags_a), bool)), ("OTHER_24", ~is_e4), ("ECHO_4", is_e4)):
        g_dict = {}
        for mk in metrics:
            g_dict[mk] = aggregate_t2513(arr[mk], tags_a, rids_a, gmask)
            if mk != "sc_raw":
                g_dict[f"delta_{mk[3:]}"] = aggregate_t2513(arr[mk] - arr["sc_raw"], tags_a, rids_a, gmask)
        g_dict["flat_amp_015"] = aggregate_t2513(arr["sc_raw"], tags_a, rids_a, gmask & flat015)
        g_dict["flat_amp_025"] = aggregate_t2513(arr["sc_raw"], tags_a, rids_a, gmask & flat025)
        groups_out[gname] = g_dict

    g4, g4_pass = run_g4_calibration()
    g4_true_pass = (
        g4["true_alt_indep_amp"]["score_cv_linear"] >= 0.90
        and g4["true_alt_indep_amp"]["score_cv_cubic"] >= 0.90
        and g4["true_alt_indep_amp"]["score_cv_bin"] >= 0.90
        and g4["true_alt_indep_amp"]["score_cv_abs_cubic"] >= 0.90
    )

    o24 = groups_out["OTHER_24"]
    nl_keys = ("sc_cv_cubic", "sc_cv_bin", "sc_cv_abs_cubic")
    survives_all = g4_pass and all(
        o24[k]["mean"] >= 0.020
        and o24[k]["ci95"][0] > 0.0
        and o24[k]["p_flip_upper"] <= 0.01
        and min(o24[k]["loyo_range"]) > 0.0
        for k in nl_keys
    )
    collapses_any = g4_true_pass and any(
        (o24[k]["mean"] <= 0.010 or o24[k]["ci95"][0] <= 0.0 or o24[k]["p_flip_upper"] > 0.05)
        and o24[f"delta_{k[3:]}"]["mean"] < 0.0
        and o24[f"delta_{k[3:]}"]["p_flip_2s"] <= 0.05
        for k in nl_keys
    )
    if survives_all:
        v_nl = "SURVIVES_NONLINEAR_CONTROL"
    elif collapses_any:
        v_nl = "COLLAPSES_UNDER_NONLINEAR_CONTROL"
    else:
        v_nl = "PARTIAL_NONLINEAR_ATTENUATION"

    fa = o24["flat_amp_015"]
    if fa["n_days"] >= 10 and fa["mean"] >= 0.020 and fa["ci95"][0] > 0.0 and fa["p_flip_upper"] <= 0.01:
        v_fa = "FLAT_AMP_SUPPORTS_TIMING"
    elif fa["n_days"] >= 10 and (fa["mean"] <= 0.010 or fa["ci95"][0] <= 0.0 or fa["p_flip_upper"] > 0.05):
        v_fa = "FLAT_AMP_NULL"
    else:
        v_fa = "FLAT_AMP_UNDERPOWERED_OR_MIXED"

    return {
        "verdict_nonlinear_control": v_nl,
        "verdict_flat_amp_subset": v_fa,
        "checksums": {"data_sheet_2.zip": SHA_ZIP2, "data_sheet_3.zip": SHA_ZIP3},
        "n_windows_total": int(len(tags_a)),
        "groups": groups_out,
        "g4_calibration": g4,
        "g4_pass": g4_pass,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s243c-dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = run_all(args.s243c_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_NONLINEAR_CONTROL: {res['verdict_nonlinear_control']} (g4_pass={res['g4_pass']})")
    print(f"VERDICT_FLAT_AMP_SUBSET: {res['verdict_flat_amp_subset']}")
    for gn in ("OTHER_24", "ALL_28", "ECHO_4"):
        g = res["groups"][gn]
        print(f"--- {gn} ({g['sc_raw']['n_windows']}w, {g['sc_raw']['n_days']}d) ---")
        for mk in ("sc_raw", "sc_cv_linear", "sc_cv_cubic", "sc_cv_bin", "sc_cv_abs_cubic", "flat_amp_015", "flat_amp_025"):
            v = g[mk]
            print(f"  {mk:16s}: {v['mean']:+.5f} [{v['ci95'][0]:+.5f}, {v['ci95'][1]:+.5f}] p_up={v['p_flip_upper']:.3f} n={v['n_windows']} d={v['n_days']} floor={v['floor_met']}")


if __name__ == "__main__":
    main()
