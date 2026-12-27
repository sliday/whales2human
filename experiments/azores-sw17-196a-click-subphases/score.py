#!/usr/bin/env python3
"""Azores sw17_196a third-ocean click-level buzz sub-phase test (S-AZORES-ECHO).

Reads ONLY sw17_196a_buzz.mat, sw17_196a_data.mat, and sw17_196a_echo.mat
(all SHA-256 verified). Never runs downloaded MATLAB scripts.
Implements plan.md verbatim.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from typing import Any

import numpy as np
import scipy.io

SHA_BUZZ = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"
SHA_DATA = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
SHA_ECHO = "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"

BOOT_DRAWS = 2000
DIVE_SEED = 20261227
BENTHIC_CUT_S = 0.133

X_COLS = ["log1p_ramp", "log1p_plat", "log1p_term", "depth_m", "log_mrate", "log_xrate"]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rolling_median_5(x: np.ndarray) -> np.ndarray:
    """Exact rolling median over window [max(0, i-2) : min(m, i+3)]."""
    m = x.size
    if m == 0:
        return x.copy()
    padded = np.full(m + 4, np.nan, dtype=np.float64)
    padded[2 : m + 2] = x
    win = np.column_stack([padded[j : j + m] for j in range(5)])
    return np.nanmedian(win, axis=1)


def segment_buzz_clicks(
    t_clicks: np.ndarray,
    frac: float = 0.70,
    smooth: bool = True,
) -> dict[str, float] | None:
    """Segment sorted buzz click timestamps into ramp, plateau, and terminal durations."""
    t_clicks = np.sort(t_clicks[np.isfinite(t_clicks)])
    if t_clicks.size < 11:
        return None
    dt = np.diff(t_clicks)
    mask = dt > 1e-6
    if int(mask.sum()) < 10:
        return None
    t_left = t_clicks[:-1][mask]
    t_right = t_clicks[1:][mask]
    dt_v = dt[mask]
    inst_rate = 1.0 / dt_v
    sig = rolling_median_5(inst_rate) if smooth else inst_rate

    p90 = float(np.percentile(sig, 90.0))
    if p90 <= 0.0 or not math.isfinite(p90):
        return None
    med_rate = float(np.median(inst_rate))
    if med_rate <= 0.0 or not math.isfinite(med_rate):
        return None

    theta = frac * p90
    hi = np.flatnonzero(sig >= theta)
    if hi.size == 0:
        return None
    i_start, i_end = int(hi[0]), int(hi[-1])
    ramp_s = float(t_left[i_start] - t_left[0])
    plat_s = float(t_right[i_end] - t_left[i_start])
    term_s = float(t_right[-1] - t_right[i_end])
    return {
        "n_intervals": float(dt_v.size),
        "ramp_s": ramp_s,
        "plat_s": plat_s,
        "term_s": term_s,
        "click_span_s": float(t_right[-1] - t_left[0]),
        "med_rate": med_rate,
        "p90_rate": p90,
    }


def extract_prey_times(raw_prey: Any) -> np.ndarray:
    arr = np.asarray(raw_prey)
    if arr.size == 0:
        return np.array([], dtype=np.float64)
    if arr.dtype != object:
        out = np.atleast_1d(arr).astype(np.float64, copy=False).ravel()
        return out[np.isfinite(out)]
    parts: list[np.ndarray] = []
    for item in np.atleast_1d(arr):
        sub = np.asarray(item, dtype=np.float64)
        if sub.size == 0:
            continue
        if sub.ndim == 2:
            parts.append(sub[:, 0])
        else:
            parts.append(sub.ravel())
    if not parts:
        return np.array([], dtype=np.float64)
    out = np.concatenate(parts)
    return out[np.isfinite(out)]


def to_1d_float(arr: Any) -> np.ndarray:
    a = np.asarray(arr)
    if a.size == 0:
        return np.array([], dtype=np.float64)
    out = np.atleast_1d(a).astype(np.float64, copy=False).ravel()
    return out[np.isfinite(out)]


def build_pairs(
    buzz_arr: Any,
    whale_arr: Any,
    echo_arr: Any,
    frac: float = 0.70,
    smooth: bool = True,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    w_map = {int(w.dive_no): w for w in whale_arr}
    e_map = {int(e.dive_no): e for e in echo_arr}

    by_dive: dict[int, list[Any]] = {}
    for b in buzz_arr:
        by_dive.setdefault(int(b.dive_no), []).append(b)

    rows: list[dict[str, Any]] = []
    total_buzzes = len(buzz_arr)
    seg_ok = 0
    raw_pairs = 0
    skipped_no_clreg = 0
    skipped_nonpos = 0
    skipped_seg = 0

    for dn, blist in sorted(by_dive.items()):
        blist_sorted = sorted(blist, key=lambda x: float(x.start))
        clreg = np.sort(to_1d_float(w_map[dn].CLreg))
        prey_times = extract_prey_times(e_map[dn].prey)
        segs = []
        for b in blist_sorted:
            sg = segment_buzz_clicks(to_1d_float(b.CLbz), frac=frac, smooth=smooth)
            if sg is not None:
                seg_ok += 1
            segs.append(sg)

        for i in range(len(blist_sorted) - 1):
            raw_pairs += 1
            b0 = blist_sorted[i]
            b1 = blist_sorted[i + 1]
            s0 = segs[i]
            if s0 is None:
                skipped_seg += 1
                continue
            st0 = float(b0.start)
            en0 = float(b0.end)
            st1 = float(b1.start)
            dur0 = float(b0.duration)
            dur1 = float(b1.duration)
            after = clreg[clreg > en0]
            if after.size == 0:
                skipped_no_clreg += 1
                continue
            t_reg = float(after[0])
            pause_s = t_reg - en0
            next_search_s = st1 - t_reg
            ttnb_s = st1 - en0
            if pause_s <= 0.0 or next_search_s <= 0.0 or ttnb_s <= 0.0:
                skipped_nonpos += 1
                continue
            bd = float(b0.bottom_dist)
            n_prey_10s = int(np.sum((prey_times >= st0 - 10.0) & (prey_times < st0)))
            diurnal = str(b0.diurnal)
            rows.append(
                {
                    "dive_no": dn,
                    "bz_no": int(b0.bz_no),
                    "next_bz_no": int(b1.bz_no),
                    "diurnal": diurnal,
                    "is_night": 1.0 if diurnal == "night" else 0.0,
                    "depth_m": float(b0.depth),
                    "bottom_dist": bd if math.isfinite(bd) else None,
                    "log1p_bottom_dist": math.log1p(bd) if math.isfinite(bd) and bd >= 0.0 else None,
                    "n_prey_10s": n_prey_10s,
                    "log1p_prey10": math.log1p(float(n_prey_10s)),
                    "ramp_s": s0["ramp_s"],
                    "plat_s": s0["plat_s"],
                    "term_s": s0["term_s"],
                    "log1p_ramp": math.log1p(s0["ramp_s"]),
                    "log1p_plat": math.log1p(s0["plat_s"]),
                    "log1p_term": math.log1p(s0["term_s"]),
                    "log_mrate": math.log(s0["med_rate"]),
                    "log_xrate": math.log(s0["p90_rate"]),
                    "log_dur_k": math.log(dur0),
                    "log_dur_next": math.log(dur1),
                    "pause_s": pause_s,
                    "next_search_s": next_search_s,
                    "ttnb_s": ttnb_s,
                    "log_pause": math.log(pause_s),
                    "log_next_search": math.log(next_search_s),
                    "log_ttnb": math.log(ttnb_s),
                    "n_intervals": int(s0["n_intervals"]),
                }
            )

    if rows:
        ldk = np.array([r["log_dur_k"] for r in rows], dtype=np.float64)
        ldn = np.array([r["log_dur_next"] for r in rows], dtype=np.float64)
        mk, sk = float(np.mean(ldk)), float(np.std(ldk))
        mn, sn = float(np.mean(ldn)), float(np.std(ldn))
        for r in rows:
            r["z_log_dur_k"] = (r["log_dur_k"] - mk) / sk if sk > 0 else 0.0
            r["z_log_dur_next"] = (r["log_dur_next"] - mn) / sn if sn > 0 else 0.0

    counts = {
        "total_buzzes": total_buzzes,
        "seg_ok_buzzes": seg_ok,
        "dives_with_buzzes": len(by_dive),
        "raw_pairs": raw_pairs,
        "skipped_seg": skipped_seg,
        "skipped_no_clreg": skipped_no_clreg,
        "skipped_nonpos": skipped_nonpos,
        "n_pairs": len(rows),
        "n_dives_with_pairs": len({r["dive_no"] for r in rows}),
        "n_gt_600": sum(1 for r in rows if r["ttnb_s"] > 600.0),
        "n_le_600": sum(1 for r in rows if r["ttnb_s"] <= 600.0),
        "n_day": sum(1 for r in rows if r["diurnal"] == "day"),
        "n_night": sum(1 for r in rows if r["diurnal"] == "night"),
        "n_bottom_fin": sum(1 for r in rows if r["bottom_dist"] is not None),
        "n_benthic": sum(1 for r in rows if r["bottom_dist"] is not None and r["bottom_dist"] < BENTHIC_CUT_S),
        "n_offbottom": sum(1 for r in rows if r["bottom_dist"] is not None and r["bottom_dist"] >= BENTHIC_CUT_S),
    }
    return rows, counts


def fit_wls(
    X: np.ndarray,
    y: np.ndarray,
    w: np.ndarray,
    groups: np.ndarray | None = None,
) -> np.ndarray | None:
    """Weighted OLS with intercept (groups=None) or weighted within-group FE."""
    p = X.shape[1]
    if groups is None:
        Xd = np.column_stack([np.ones(X.shape[0], dtype=np.float64), X])
        sw = np.sqrt(w)
        Xw = Xd * sw[:, None]
        yw = y * sw
        if np.linalg.matrix_rank(Xw) < p + 1:
            return None
        beta, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
        return beta[1:]

    Xc = X.copy()
    yc = y.copy()
    for g in np.unique(groups):
        idx = groups == g
        wg = w[idx]
        wsum = float(np.sum(wg))
        if wsum <= 0.0:
            continue
        Xc[idx] -= np.sum(Xc[idx] * wg[:, None], axis=0) / wsum
        yc[idx] -= float(np.sum(yc[idx] * wg)) / wsum
    sw = np.sqrt(w)
    Xw = Xc * sw[:, None]
    yw = yc * sw
    if np.linalg.matrix_rank(Xw) < p:
        return None
    beta, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
    return beta


def summarize_model(
    rows: list[dict[str, Any]],
    x_cols: list[str],
    y_col: str,
    use_fe: bool = False,
    dive_eq: bool = False,
    boot_draws: int = BOOT_DRAWS,
    seed: int = DIVE_SEED,
) -> dict[str, Any]:
    n = len(rows)
    groups_raw = np.array([r["dive_no"] for r in rows], dtype=np.int64)
    uniq_dives = np.unique(groups_raw)
    g_count = int(uniq_dives.size)

    if dive_eq:
        counts_by_d = {int(d): int(np.sum(groups_raw == d)) for d in uniq_dives}
        w = np.array([1.0 / counts_by_d[r["dive_no"]] for r in rows], dtype=np.float64)
    else:
        w = np.ones(n, dtype=np.float64)

    X = np.array([[float(r[c]) for c in x_cols] for r in rows], dtype=np.float64)
    y = np.array([float(r[y_col]) for r in rows], dtype=np.float64)

    point = fit_wls(X, y, w, groups=groups_raw if use_fe else None)
    if point is None:
        return {"n": n, "n_dives": g_count, "ok": False}

    # R^2 on fitted basis
    if not use_fe:
        yhat = np.column_stack([np.ones(n), X]) @ np.concatenate([[0.0], point])
        wmean = float(np.sum(w * y) / np.sum(w))
        intercept = float(np.sum(w * (y - X @ point)) / np.sum(w))
        resid = y - (intercept + X @ point)
        sst = float(np.sum(w * (y - wmean) ** 2))
        sse = float(np.sum(w * resid ** 2))
        r2 = 1.0 - sse / sst if sst > 0 else float("nan")
    else:
        Xc = X.copy()
        yc = y.copy()
        for d in uniq_dives:
            idx = groups_raw == d
            wg = w[idx]
            ws = float(np.sum(wg))
            Xc[idx] -= np.sum(Xc[idx] * wg[:, None], axis=0) / ws
            yc[idx] -= float(np.sum(yc[idx] * wg)) / ws
        resid = yc - Xc @ point
        sst = float(np.sum(w * yc ** 2))
        sse = float(np.sum(w * resid ** 2))
        r2 = 1.0 - sse / sst if sst > 0 else float("nan")

    dive_idx = {int(d): np.flatnonzero(groups_raw == d) for d in uniq_dives}
    rng = np.random.default_rng(seed)
    draws: list[np.ndarray] = []
    if boot_draws > 0 and g_count >= 2:
        for _ in range(boot_draws):
            sampled = rng.choice(uniq_dives, size=g_count, replace=True)
            idx_list = [dive_idx[int(d)] for d in sampled]
            sel = np.concatenate(idx_list)
            g_syn = None
            if use_fe:
                g_syn = np.concatenate([np.full(ix.size, k, dtype=np.int64) for k, ix in enumerate(idx_list)])
            b = fit_wls(X[sel], y[sel], w[sel], groups=g_syn)
            if b is not None and np.all(np.isfinite(b)):
                draws.append(b)

    loio_list: list[np.ndarray] = []
    if g_count >= 2:
        for d_drop in uniq_dives:
            keep = groups_raw != d_drop
            if int(np.sum(keep)) <= len(x_cols) + 1:
                continue
            b = fit_wls(X[keep], y[keep], w[keep], groups=groups_raw[keep] if use_fe else None)
            if b is not None and np.all(np.isfinite(b)):
                loio_list.append(b)

    arr_b = np.vstack(draws) if draws else None
    arr_l = np.vstack(loio_list) if loio_list else None

    coefs: dict[str, Any] = {}
    for j, c in enumerate(x_cols):
        entry: dict[str, Any] = {"beta": float(point[j])}
        if arr_b is not None:
            entry["ci_lo"] = float(np.percentile(arr_b[:, j], 2.5))
            entry["ci_hi"] = float(np.percentile(arr_b[:, j], 97.5))
            entry["n_boot"] = int(arr_b.shape[0])
        if arr_l is not None:
            entry["loio_min"] = float(np.min(arr_l[:, j]))
            entry["loio_max"] = float(np.max(arr_l[:, j]))
            entry["n_loio"] = int(arr_l.shape[0])
        coefs[c] = entry

    return {
        "n": n,
        "n_dives": g_count,
        "use_fe": use_fe,
        "dive_eq": dive_eq,
        "r2": r2,
        "ok": True,
        "coefs": coefs,
    }


def compute_verdicts(main_search: dict[str, Any], main_pause: dict[str, Any]) -> dict[str, str]:
    ts = main_search["coefs"]["log1p_term"]
    tp = main_pause["coefs"]["log1p_term"]
    rs = main_search["coefs"]["log1p_ramp"]
    rp = main_pause["coefs"]["log1p_ramp"]
    ds = main_search["coefs"]["depth_m"]

    ts_neg = ts["ci_hi"] < 0.0
    tp_neg = tp["ci_hi"] < 0.0
    ts_zero = ts["ci_lo"] <= 0.0 <= ts["ci_hi"]
    tp_zero = tp["ci_lo"] <= 0.0 <= tp["ci_hi"]

    if ts_neg and tp_neg:
        a1 = "AZORES_BOTH_NEGATIVE"
    elif ts_neg and tp_zero and abs(ts["beta"]) > abs(tp["beta"]):
        a1 = "AZORES_NORWAY_LIKE"
    elif tp_neg and ts_zero and abs(tp["beta"]) > abs(ts["beta"]):
        a1 = "AZORES_DOMINICA_LIKE"
    else:
        a1 = "AZORES_UNDERPOWERED_OR_NULL"

    rp_pos = rp["ci_lo"] > 0.0
    rp_neg = rp["ci_hi"] < 0.0
    rs_neg = rs["ci_hi"] < 0.0
    rs_pos = rs["ci_lo"] > 0.0
    rp_zero = rp["ci_lo"] <= 0.0 <= rp["ci_hi"]
    rs_zero = rs["ci_lo"] <= 0.0 <= rs["ci_hi"]

    if rp_pos and (rs_zero or rs_pos):
        a2 = "RAMP_NORWAY_LIKE"
    elif rs_neg and (rp_zero or rp_neg):
        a2 = "RAMP_DOMINICA_LIKE"
    elif (not rp_zero) and (not rs_zero):
        a2 = "RAMP_BOTH_MIXED"
    else:
        a2 = "RAMP_NULL"

    if ds["ci_hi"] < 0.0:
        a4 = "DEPTH_SHORTENS_SEARCH"
    elif ds["ci_lo"] > 0.0:
        a4 = "DEPTH_LENGTHENS_SEARCH"
    else:
        a4 = "DEPTH_NULL"

    return {
        "A1_term_compartment": a1,
        "A2_ramp_sign": a2,
        "A4_depth_gradient": a4,
    }


def descriptives(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ["ramp_s", "plat_s", "term_s", "pause_s", "next_search_s", "ttnb_s", "depth_m", "n_intervals", "n_prey_10s"]:
        vals = np.array([float(r[key]) for r in rows], dtype=np.float64)
        out[key] = {
            "min": float(np.min(vals)),
            "p10": float(np.percentile(vals, 10)),
            "med": float(np.median(vals)),
            "p90": float(np.percentile(vals, 90)),
            "max": float(np.max(vals)),
        }
    return out


def run_analysis(
    buzz_path: str,
    data_path: str,
    echo_path: str,
    verify_hash: bool = True,
    boot_draws: int = BOOT_DRAWS,
) -> dict[str, Any]:
    digests = {
        "buzz": sha256_file(buzz_path),
        "data": sha256_file(data_path),
        "echo": sha256_file(echo_path),
    }
    if verify_hash:
        assert digests["buzz"] == SHA_BUZZ, f"buzz sha mismatch: {digests['buzz']}"
        assert digests["data"] == SHA_DATA, f"data sha mismatch: {digests['data']}"
        assert digests["echo"] == SHA_ECHO, f"echo sha mismatch: {digests['echo']}"

    buzz_arr = scipy.io.loadmat(buzz_path, squeeze_me=True, struct_as_record=False)["buzz"]
    whale_arr = scipy.io.loadmat(data_path, squeeze_me=True, struct_as_record=False)["whale"]
    echo_arr = scipy.io.loadmat(echo_path, squeeze_me=True, struct_as_record=False)["echo"]

    rows, counts = build_pairs(buzz_arr, whale_arr, echo_arr, frac=0.70, smooth=True)
    rows_600 = [r for r in rows if r["ttnb_s"] <= 600.0]
    rows_bd = [r for r in rows if r["log1p_bottom_dist"] is not None]
    rows_benthic = [r for r in rows if r["bottom_dist"] is not None and r["bottom_dist"] < BENTHIC_CUT_S]
    rows_offbottom = [r for r in rows if r["bottom_dist"] is not None and r["bottom_dist"] >= BENTHIC_CUT_S]
    rows_day = [r for r in rows if r["diurnal"] == "day"]
    rows_night = [r for r in rows if r["diurnal"] == "night"]

    main_search = summarize_model(rows, X_COLS, "log_next_search", use_fe=False, dive_eq=False, boot_draws=boot_draws)
    main_pause = summarize_model(rows, X_COLS, "log_pause", use_fe=False, dive_eq=False, boot_draws=boot_draws)
    main_ttnb = summarize_model(rows, X_COLS, "log_ttnb", use_fe=False, dive_eq=False, boot_draws=boot_draws)

    verdicts = compute_verdicts(main_search, main_pause)

    sens: dict[str, Any] = {
        "S_CAP_600_search": summarize_model(rows_600, X_COLS, "log_next_search", boot_draws=boot_draws),
        "S_CAP_600_pause": summarize_model(rows_600, X_COLS, "log_pause", boot_draws=boot_draws),
        "S_DIVE_FE_search": summarize_model(rows, X_COLS, "log_next_search", use_fe=True, boot_draws=boot_draws),
        "S_DIVE_FE_pause": summarize_model(rows, X_COLS, "log_pause", use_fe=True, boot_draws=boot_draws),
        "S_DIVE_EQ_search": summarize_model(rows, X_COLS, "log_next_search", dive_eq=True, boot_draws=boot_draws),
        "S_DIVE_EQ_pause": summarize_model(rows, X_COLS, "log_pause", dive_eq=True, boot_draws=boot_draws),
        "S_DIURNAL_CTRL_search": summarize_model(rows, X_COLS + ["is_night"], "log_next_search", boot_draws=boot_draws),
        "S_DIURNAL_CTRL_pause": summarize_model(rows, X_COLS + ["is_night"], "log_pause", boot_draws=boot_draws),
        "S_PREY_CTRL_search": summarize_model(rows, X_COLS + ["log1p_prey10"], "log_next_search", boot_draws=boot_draws),
        "S_PREY_CTRL_pause": summarize_model(rows, X_COLS + ["log1p_prey10"], "log_pause", boot_draws=boot_draws),
        "S_BOTTOM_CTRL_search": summarize_model(rows_bd, X_COLS + ["log1p_bottom_dist"], "log_next_search", boot_draws=boot_draws),
        "S_BOTTOM_CTRL_pause": summarize_model(rows_bd, X_COLS + ["log1p_bottom_dist"], "log_pause", boot_draws=boot_draws),
        "CARRYOVER_POOLED": summarize_model(rows, ["z_log_dur_k", "depth_m", "log_mrate", "log_xrate"], "z_log_dur_next", use_fe=False, boot_draws=boot_draws),
        "CARRYOVER_DIVE_FE": summarize_model(rows, ["z_log_dur_k", "depth_m", "log_mrate", "log_xrate"], "z_log_dur_next", use_fe=True, boot_draws=boot_draws),
    }

    for tag, frac, smooth in [("T60", 0.60, True), ("T80", 0.80, True), ("S_UNSMOOTH", 0.70, False)]:
        rr, _ = build_pairs(buzz_arr, whale_arr, echo_arr, frac=frac, smooth=smooth)
        sens[f"{tag}_search"] = summarize_model(rr, X_COLS, "log_next_search", boot_draws=boot_draws)
        sens[f"{tag}_pause"] = summarize_model(rr, X_COLS, "log_pause", boot_draws=boot_draws)

    strata: dict[str, Any] = {
        "STRATA_BENTHIC_search": summarize_model(rows_benthic, X_COLS, "log_next_search", boot_draws=boot_draws),
        "STRATA_BENTHIC_pause": summarize_model(rows_benthic, X_COLS, "log_pause", boot_draws=boot_draws),
        "STRATA_OFFBOTTOM_search": summarize_model(rows_offbottom, X_COLS, "log_next_search", boot_draws=boot_draws),
        "STRATA_OFFBOTTOM_pause": summarize_model(rows_offbottom, X_COLS, "log_pause", boot_draws=boot_draws),
        "STRATA_DAY_search": summarize_model(rows_day, X_COLS, "log_next_search", boot_draws=boot_draws),
        "STRATA_DAY_pause": summarize_model(rows_day, X_COLS, "log_pause", boot_draws=boot_draws),
        "STRATA_NIGHT_search": summarize_model(rows_night, X_COLS, "log_next_search", boot_draws=boot_draws),
        "STRATA_NIGHT_pause": summarize_model(rows_night, X_COLS, "log_pause", boot_draws=boot_draws),
    }

    return {
        "meta": {
            "source_id": "S-AZORES-ECHO",
            "deployment": "sw17_196a",
            "n_whales": 1,
            "boot_draws": boot_draws,
            "dive_seed": DIVE_SEED,
            "sha256": digests,
        },
        "counts": counts,
        "descriptives": descriptives(rows),
        "verdicts": verdicts,
        "main": {
            "log_next_search": main_search,
            "log_pause": main_pause,
            "log_ttnb": main_ttnb,
        },
        "sensitivities": sens,
        "strata": strata,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    res = run_analysis(
        os.path.join(args.data_dir, "sw17_196a_buzz.mat"),
        os.path.join(args.data_dir, "sw17_196a_data.mat"),
        os.path.join(args.data_dir, "sw17_196a_echo.mat"),
        verify_hash=True,
        boot_draws=BOOT_DRAWS,
    )
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2)
        fh.write("\n")

    v = res["verdicts"]
    c = res["counts"]
    ms = res["main"]["log_next_search"]["coefs"]
    mp = res["main"]["log_pause"]["coefs"]
    print(f"PAIRS={c['n_pairs']} DIVES={c['n_dives_with_pairs']} LE600={c['n_le_600']}")
    print(f"VERDICTS: {v}")
    for k in ["log1p_ramp", "log1p_plat", "log1p_term", "depth_m"]:
        print(f"  MAIN search {k:10s}: {ms[k]['beta']:+.4f} [{ms[k]['ci_lo']:+.4f}, {ms[k]['ci_hi']:+.4f}] LOIO [{ms[k]['loio_min']:+.4f}, {ms[k]['loio_max']:+.4f}]")
        print(f"  MAIN pause  {k:10s}: {mp[k]['beta']:+.4f} [{mp[k]['ci_lo']:+.4f}, {mp[k]['ci_hi']:+.4f}] LOIO [{mp[k]['loio_min']:+.4f}, {mp[k]['loio_max']:+.4f}]")


if __name__ == "__main__":
    main()
