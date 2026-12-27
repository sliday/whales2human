#!/usr/bin/env python3
"""Click-by-click ICI sub-phase re-segmentation of Norway S243C vs S101B btab.csv.

Reads ONLY IsojunnoMiller_2018_btab.csv (Data_Sheet_1.ZIP) and C_table_*.mat
(data_sheet_2.zip, data_sheet_3.zip), all SHA-256 verified. Never loads .Rd.
Implements plan.md verbatim.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import os
import zipfile
from typing import Any

import numpy as np
import scipy.io

SHA_DS1 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
SHA_DS2 = "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476"
SHA_DS3 = "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4"
BTAB_MEMBER = "IsojunnoMiller_2018_btab.csv"
NA_TOKENS = {"", "NA", "NaN", "nan", "Inf", "-Inf", "inf", "-inf"}
BOOT_DRAWS = 2000
DEP_SEED = 20261227
DAY_SEED = 20261228

CTRL_COLS = ["depth_m", "log_mrate", "log_xrate", "log_odba", "abs_vs", "log_pv", "log_hv"]
X_COLS = ["log1p_ramp", "log1p_plat", "log1p_term"] + CTRL_COLS
C3_COLS = ["ramp_s", "plat_s", "term_s"] + CTRL_COLS
C4_DUR_COLS = ["z_log_dur_k"] + CTRL_COLS


def _pf(val: str | None) -> float | None:
    if val is None or val in NA_TOKENS:
        return None
    try:
        out = float(val)
    except ValueError:
        return None
    return out if math.isfinite(out) else None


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
    clipped: np.ndarray,
    frac: float = 0.70,
    smooth: bool = True,
    fixed_hz: float | None = None,
) -> dict[str, float] | None:
    """Segment sorted buzz click timestamps into ramp, plateau, and terminal durations."""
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

    theta = fixed_hz if fixed_hz is not None else frac * p90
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
        "clipped_frac": float(np.mean(clipped > 0)) if clipped.size else 0.0,
    }


def load_inputs(ds1_path: str, ds2_path: str, ds3_path: str, verify_hash: bool = True) -> tuple[list[dict[str, str]], dict[str, tuple[np.ndarray, np.ndarray]], dict[str, str]]:
    digests = {
        "ds1": sha256_file(ds1_path),
        "ds2": sha256_file(ds2_path),
        "ds3": sha256_file(ds3_path),
    }
    if verify_hash:
        assert digests["ds1"] == SHA_DS1, f"DS1 mismatch: {digests['ds1']}"
        assert digests["ds2"] == SHA_DS2, f"DS2 mismatch: {digests['ds2']}"
        assert digests["ds3"] == SHA_DS3, f"DS3 mismatch: {digests['ds3']}"

    with zipfile.ZipFile(ds1_path, "r") as zf:
        braw = zf.read(BTAB_MEMBER).decode("utf-8-sig")
    brows = [r for r in csv.DictReader(io.StringIO(braw)) if _pf(r.get("sfromtot")) is not None]

    clicks: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for zp in (ds2_path, ds3_path):
        with zipfile.ZipFile(zp, "r") as zf:
            for fn in sorted(zf.namelist()):
                if not fn.endswith(".mat"):
                    continue
                ind = fn.replace("C_table_", "").replace(".mat", "")
                m = scipy.io.loadmat(io.BytesIO(zf.read(fn)), struct_as_record=False, squeeze_me=True)
                t = np.asarray(m["sfromtot"], dtype=np.float64).ravel()
                cl = np.asarray(m["clipped"], dtype=np.float64).ravel()
                ok = np.isfinite(t)
                t, cl = t[ok], cl[ok]
                order = np.argsort(t, kind="mergesort")
                clicks[ind] = (t[order], cl[order])

    return brows, clicks, digests


def build_pairs(
    brows: list[dict[str, str]],
    clicks: dict[str, tuple[np.ndarray, np.ndarray]],
    frac: float = 0.70,
    smooth: bool = True,
    fixed_hz: float | None = None,
    dive_gap_s: float = 600.0,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    b_by_ind: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for r in brows:
        b_by_ind[r["ind"]].append(r)

    counts = {
        "valid_buzz_rows": len(brows),
        "n_deployments_raw": len(b_by_ind),
        "n_days_raw": len({k[:8] for k in b_by_ind}),
        "n_pseudo_dives_raw": 0,
        "last_buzz": 0,
        "no_click_split_k": 0,
        "na_or_nonfin": 0,
        "nonpos_domain": 0,
        "nonpos_ibi": 0,
        "gt_600s": 0,
        "eligible_pairs": 0,
    }
    pairs: list[dict[str, Any]] = []

    for ind in sorted(b_by_ind):
        rs = sorted(b_by_ind[ind], key=lambda r: float(r["sfromtot"]))
        t_all, cl_all = clicks.get(ind, (np.empty(0), np.empty(0)))

        dive_ids: list[str] = []
        d_idx = 0
        prev_end: float | None = None
        for r in rs:
            s = float(r["sfromtot"])
            d = float(r["duration"])
            if prev_end is None or (s - prev_end) > dive_gap_s:
                d_idx += 1
                counts["n_pseudo_dives_raw"] += 1
            dive_ids.append(f"{ind}_d{d_idx}")
            prev_end = s + d

        counts["last_buzz"] += 1
        for k in range(len(rs) - 1):
            cur, nxt = rs[k], rs[k + 1]
            s_k = float(cur["sfromtot"])
            dur_k = _pf(cur.get("duration"))
            pause_k = _pf(cur.get("pausedurl"))
            ibi_n = _pf(nxt.get("IBI"))
            dep_k = _pf(cur.get("depth_mean"))
            odba_k = _pf(cur.get("odba_rms"))
            vs_k = _pf(cur.get("vspeed_mean"))
            pv_k = _pf(cur.get("pitch_var"))
            hv_k = _pf(cur.get("head_var"))

            if any(v is None for v in (dur_k, pause_k, ibi_n, dep_k, odba_k, vs_k, pv_k, hv_k)):
                counts["na_or_nonfin"] += 1
                continue
            if dur_k <= 0.0 or pause_k < 0.0 or odba_k <= 0.0 or pv_k < 0.0 or hv_k < 0.0:
                counts["nonpos_domain"] += 1
                continue
            if ibi_n <= 0.0:
                counts["nonpos_ibi"] += 1
                continue
            ttnb = pause_k + ibi_n
            if ttnb <= 0.0:
                counts["nonpos_ibi"] += 1
                continue
            if ttnb > 600.0:
                counts["gt_600s"] += 1
                continue

            i0 = int(np.searchsorted(t_all, s_k - 1e-3, side="left"))
            i1 = int(np.searchsorted(t_all, s_k + dur_k + 1e-3, side="right"))
            seg = segment_buzz_clicks(t_all[i0:i1], cl_all[i0:i1], frac=frac, smooth=smooth, fixed_hz=fixed_hz)
            if seg is None:
                counts["no_click_split_k"] += 1
                continue

            dur_n = _pf(nxt.get("duration"))
            bt = (cur.get("buzztype") or "NA").strip() or "NA"
            counts["eligible_pairs"] += 1
            pairs.append({
                "ind": ind,
                "day": ind[:8],
                "dive_id": dive_ids[k],
                "same_dive": dive_ids[k] == dive_ids[k + 1],
                "filt": cur.get("filtBool1", "").strip().upper() == "TRUE",
                "buzztype": bt,
                "clipped_frac": seg["clipped_frac"],
                "duration": dur_k,
                "pausedurl": pause_k,
                "has_pause": 1.0 if pause_k > 0.0 else 0.0,
                "from_plat_end": seg["term_s"] + pause_k,
                "next_ibi": ibi_n,
                "ttnb": ttnb,
                "ramp_s": seg["ramp_s"],
                "plat_s": seg["plat_s"],
                "term_s": seg["term_s"],
                "click_span_s": seg["click_span_s"],
                "log1p_ramp": math.log1p(seg["ramp_s"]),
                "log1p_plat": math.log1p(seg["plat_s"]),
                "log1p_term": math.log1p(seg["term_s"]),
                "log_dur": math.log1p(dur_k),
                "log_ttnb": math.log(ttnb),
                "log_next_ibi": math.log(ibi_n),
                "log_pause01": math.log(pause_k + 0.1),
                "log_pause_pos": math.log(pause_k) if pause_k > 0.0 else None,
                "depth_m": dep_k,
                "log_mrate": math.log(seg["med_rate"]),
                "log_xrate": math.log(seg["p90_rate"]),
                "log_odba": math.log(odba_k),
                "abs_vs": abs(vs_k),
                "log_pv": math.log(pv_k + 1e-4),
                "log_hv": math.log(hv_k + 1e-4),
                "log_dur_n": math.log1p(dur_n) if (dur_n is not None and dur_n > 0.0) else None,
            })

    counts["n_deployments_elig"] = len({p["ind"] for p in pairs})
    counts["n_days_elig"] = len({p["day"] for p in pairs})
    return pairs, counts


def _weights(records: list[dict[str, Any]], mode: str) -> np.ndarray:
    if mode == "unweighted":
        return np.ones(len(records), dtype=np.float64)
    key = "ind" if mode == "ind_eq" else "day"
    cnt = collections.Counter(r[key] for r in records)
    return np.array([1.0 / cnt[r[key]] for r in records], dtype=np.float64)


def fit_fe_ols(
    records: list[dict[str, Any]],
    x_cols: list[str],
    y_col: str,
    fe_key: str = "ind",
    weight_mode: str = "ind_eq",
    do_bootstrap: bool = True,
    do_loio: bool = True,
    dep_seed: int = DEP_SEED,
    day_seed: int = DAY_SEED,
) -> dict[str, Any]:
    w_all = _weights(records, weight_mode)
    by_fe: dict[str, list[int]] = collections.defaultdict(list)
    for i, r in enumerate(records):
        by_fe[r[fe_key]].append(i)

    X_raw = np.array([[float(r[c]) for c in x_cols] for r in records], dtype=np.float64)
    y_raw = np.array([float(r[y_col]) for r in records], dtype=np.float64)
    p = len(x_cols)

    G_dep: dict[str, np.ndarray] = collections.defaultdict(lambda: np.zeros((p, p), dtype=np.float64))
    h_dep: dict[str, np.ndarray] = collections.defaultdict(lambda: np.zeros(p, dtype=np.float64))
    n_rows = 0
    n_fe = 0

    for grp in sorted(by_fe):
        idx = by_fe[grp]
        if len(idx) < 2:
            continue
        w = w_all[idx]
        ws = float(w.sum())
        Xi, yi = X_raw[idx], y_raw[idx]
        X_dm = Xi - (w @ Xi) / ws
        y_dm = yi - float(w @ yi) / ws
        Xw = X_dm * np.sqrt(w)[:, None]
        yw = y_dm * np.sqrt(w)
        dep = records[idx[0]]["ind"]
        G_dep[dep] += Xw.T @ Xw
        h_dep[dep] += Xw.T @ yw
        n_rows += len(idx)
        n_fe += 1

    deps = sorted(G_dep)
    G_tot = sum(G_dep[g] for g in deps)
    h_tot = sum(h_dep[g] for g in deps)
    beta = np.linalg.solve(G_tot, h_tot)

    out: dict[str, Any] = {
        "n_rows": n_rows,
        "n_fe_groups": n_fe,
        "n_deps": len(deps),
        "n_days": len({g[:8] for g in deps}),
        "fe_key": fe_key,
        "weight_mode": weight_mode,
        "y": y_col,
        "x_cols": list(x_cols),
        "beta": {c: float(beta[j]) for j, c in enumerate(x_cols)},
    }

    if do_loio and len(deps) > 2:
        arr = []
        for g in deps:
            try:
                arr.append(np.linalg.solve(G_tot - G_dep[g], h_tot - h_dep[g]))
            except np.linalg.LinAlgError:
                continue
        mat = np.vstack(arr)
        out["loio_min"] = {c: float(mat[:, j].min()) for j, c in enumerate(x_cols)}
        out["loio_max"] = {c: float(mat[:, j].max()) for j, c in enumerate(x_cols)}

    if do_bootstrap and len(deps) >= 2:
        Gs = np.stack([G_dep[g] for g in deps], axis=0)
        hs = np.stack([h_dep[g] for g in deps], axis=0)
        n_g = len(deps)
        rng = np.random.default_rng(dep_seed)
        draws = np.empty((BOOT_DRAWS, p), dtype=np.float64)
        valid = 0
        for _ in range(BOOT_DRAWS):
            mult = np.bincount(rng.integers(0, n_g, size=n_g), minlength=n_g).astype(np.float64)
            try:
                draws[valid] = np.linalg.solve(
                    np.tensordot(mult, Gs, axes=(0, 0)),
                    np.tensordot(mult, hs, axes=(0, 0)),
                )
                valid += 1
            except np.linalg.LinAlgError:
                continue
        mat = draws[:valid]
        out["dep_ci95"] = {
            c: [float(np.percentile(mat[:, j], 2.5)), float(np.percentile(mat[:, j], 97.5))]
            for j, c in enumerate(x_cols)
        }
        out["dep_boot_valid"] = valid

        days = sorted({g[:8] for g in deps})
        Gd = np.stack([sum(G_dep[g] for g in deps if g[:8] == d) for d in days], axis=0)
        hd = np.stack([sum(h_dep[g] for g in deps if g[:8] == d) for d in days], axis=0)
        n_d = len(days)
        rng_d = np.random.default_rng(day_seed)
        ddraws = np.empty((BOOT_DRAWS, p), dtype=np.float64)
        dvalid = 0
        for _ in range(BOOT_DRAWS):
            mult = np.bincount(rng_d.integers(0, n_d, size=n_d), minlength=n_d).astype(np.float64)
            try:
                ddraws[dvalid] = np.linalg.solve(
                    np.tensordot(mult, Gd, axes=(0, 0)),
                    np.tensordot(mult, hd, axes=(0, 0)),
                )
                dvalid += 1
            except np.linalg.LinAlgError:
                continue
        dmat = ddraws[:dvalid]
        out["day_ci95"] = {
            c: [float(np.percentile(dmat[:, j], 2.5)), float(np.percentile(dmat[:, j], 97.5))]
            for j, c in enumerate(x_cols)
        }
        out["day_boot_valid"] = dvalid

    return out


def prepare_c4_dur(pairs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cand = [p for p in pairs if p["same_dive"] and p["log_dur_n"] is not None]
    dc = collections.Counter(p["dive_id"] for p in cand)
    sub = [dict(p) for p in cand if dc[p["dive_id"]] >= 2]
    for src, dst in (("log_dur", "z_log_dur_k"), ("log_dur_n", "z_log_dur_n")):
        arr = np.array([r[src] for r in sub], dtype=np.float64)
        mu, sd = float(arr.mean()), float(arr.std(ddof=0))
        for r, v in zip(sub, arr):
            r[dst] = float((v - mu) / sd)
    return sub


def compute_verdicts(
    ibi_ind: dict[str, Any],
    ppos_ind: dict[str, Any],
    c3_pause: dict[str, Any],
    ibi_dive: dict[str, Any],
    ppos_dive: dict[str, Any],
) -> dict[str, str]:
    bi = ibi_ind["beta"]["log1p_term"]
    ci = ibi_ind["dep_ci95"]["log1p_term"]
    bp = ppos_ind["beta"]["log1p_term"]
    cp = ppos_ind["dep_ci95"]["log1p_term"]

    if ci[1] < 0.0 and ibi_ind["loio_max"]["log1p_term"] < 0.0 and abs(bi) > abs(bp):
        v1 = "BIOLOGY_SEARCH_CONFIRMED"
    elif cp[1] < 0.0 and ppos_ind["loio_max"]["log1p_term"] < 0.0 and ((ci[0] <= 0.0 <= ci[1]) or abs(bp) > abs(bi)):
        v1 = "BIN_ARTIFACT_PAUSE_SHIFT"
    elif ci[1] < 0.0 and cp[1] < 0.0:
        v1 = "COMPARTMENT_BOTH_NEGATIVE"
    else:
        v1 = "COMPARTMENT_NULL_OR_MIXED"

    cr = ppos_ind["dep_ci95"]["log1p_ramp"]
    v2 = "RAMP_PAUSE_SURVIVES_CLICKS" if (cr[0] > 0.0 and ppos_ind["loio_min"]["log1p_ramp"] > 0.0) else "RAMP_PAUSE_BIN_ARTIFACT"

    c3 = c3_pause["dep_ci95"]["term_s"]
    if c3[0] > -1.0 and c3[1] < 0.0:
        v3 = "PARTIAL_COMPENSATION"
    elif c3[0] <= -1.0 <= c3[1] and c3[1] < 0.0:
        v3 = "EXACT_COMPENSATION"
    elif c3[0] > 0.0:
        v3 = "TERM_EXTENDS_PAUSE"
    else:
        v3 = "NO_TERM_COMPENSATION"

    if v1 == "BIN_ARTIFACT_PAUSE_SHIFT":
        cd = ppos_dive["dep_ci95"]["log1p_term"]
        v4 = "DIVE_FE_CONFIRMS_C1" if cd[1] < 0.0 else "DIVE_FE_ATTENUATES_C1"
    else:
        cd = ibi_dive["dep_ci95"]["log1p_term"]
        v4 = "DIVE_FE_CONFIRMS_C1" if cd[1] < 0.0 else "DIVE_FE_ATTENUATES_C1"

    return {"C1": v1, "C2": v2, "C3": v3, "C4": v4}


def run_analysis(ds1: str, ds2: str, ds3: str, verify_hash: bool = True) -> dict[str, Any]:
    brows, clicks, digests = load_inputs(ds1, ds2, ds3, verify_hash=verify_hash)
    pairs, counts = build_pairs(brows, clicks, frac=0.70, smooth=True, fixed_hz=None)

    sub_stats = {}
    for col in ("ramp_s", "plat_s", "term_s", "click_span_s", "duration"):
        arr = np.array([p[col] for p in pairs], dtype=np.float64)
        sub_stats[col] = {
            "med": float(np.median(arr)),
            "p90": float(np.percentile(arr, 90.0)),
            "mean": float(np.mean(arr)),
            "zero_share": float(np.mean(arr == 0.0)),
        }

    ppos = [p for p in pairs if p["log_pause_pos"] is not None]
    c3_recs = [p for p in pairs if p["pausedurl"] <= 60.0]

    ibi_ind = fit_fe_ols(pairs, X_COLS, "log_next_ibi", "ind", "ind_eq")
    ibi_dive = fit_fe_ols(pairs, X_COLS, "log_next_ibi", "dive_id", "ind_eq")
    ttnb_ind = fit_fe_ols(pairs, X_COLS, "log_ttnb", "ind", "ind_eq")
    ttnb_dive = fit_fe_ols(pairs, X_COLS, "log_ttnb", "dive_id", "ind_eq")
    ppos_ind = fit_fe_ols(ppos, X_COLS, "log_pause_pos", "ind", "ind_eq")
    ppos_dive = fit_fe_ols(ppos, X_COLS, "log_pause_pos", "dive_id", "ind_eq")
    p01_ind = fit_fe_ols(pairs, X_COLS, "log_pause01", "ind", "ind_eq")
    has_ind = fit_fe_ols(pairs, X_COLS, "has_pause", "ind", "ind_eq")
    c3_pause = fit_fe_ols(c3_recs, C3_COLS, "pausedurl", "ind", "ind_eq")
    c3_fpe = fit_fe_ols(c3_recs, C3_COLS, "from_plat_end", "ind", "ind_eq")

    c4_recs = prepare_c4_dur(pairs)
    c4_dur_ind = fit_fe_ols(c4_recs, C4_DUR_COLS, "z_log_dur_n", "ind", "ind_eq")
    c4_dur_dive = fit_fe_ols(c4_recs, C4_DUR_COLS, "z_log_dur_n", "dive_id", "ind_eq")

    verdicts = compute_verdicts(ibi_ind, ppos_ind, c3_pause, ibi_dive, ppos_dive)

    sensitivities: dict[str, Any] = {}
    for label, frac, smooth, fix in (
        ("T60", 0.60, True, None),
        ("T80", 0.80, True, None),
        ("T_RAW", 0.70, False, None),
        ("T_FIX25", 0.70, True, 25.0),
    ):
        sp, sc = build_pairs(brows, clicks, frac=frac, smooth=smooth, fixed_hz=fix)
        sppos = [p for p in sp if p["log_pause_pos"] is not None]
        sensitivities[label] = {
            "n_pairs": sc["eligible_pairs"],
            "ibi_ind": fit_fe_ols(sp, X_COLS, "log_next_ibi", "ind", "ind_eq", do_loio=False),
            "ppos_ind": fit_fe_ols(sppos, X_COLS, "log_pause_pos", "ind", "ind_eq", do_loio=False),
            "c3_pause": fit_fe_ols([p for p in sp if p["pausedurl"] <= 60.0], C3_COLS, "pausedurl", "ind", "ind_eq", do_loio=False),
        }

    for slabel, pred in (
        ("S_FILT_TRUE", lambda p: p["filt"]),
        ("S_NO_CLIP", lambda p: p["clipped_frac"] == 0.0),
        ("S_LTAB_MATCHED", lambda p: p["buzztype"] != "NA"),
        ("S_NA_ONLY", lambda p: p["buzztype"] == "NA"),
    ):
        sp = [p for p in pairs if pred(p)]
        sppos = [p for p in sp if p["log_pause_pos"] is not None]
        sensitivities[slabel] = {
            "n_pairs": len(sp),
            "ibi_ind": fit_fe_ols(sp, X_COLS, "log_next_ibi", "ind", "ind_eq", do_loio=False),
            "ppos_ind": fit_fe_ols(sppos, X_COLS, "log_pause_pos", "ind", "ind_eq", do_loio=False),
            "c3_pause": fit_fe_ols([p for p in sp if p["pausedurl"] <= 60.0], C3_COLS, "pausedurl", "ind", "ind_eq", do_loio=False),
        }

    for wlabel, wmode in (("S_DAY_EQ", "day_eq"), ("S_UNWEIGHTED", "unweighted")):
        sensitivities[wlabel] = {
            "ibi_ind": fit_fe_ols(pairs, X_COLS, "log_next_ibi", "ind", wmode, do_loio=False),
            "ppos_ind": fit_fe_ols(ppos, X_COLS, "log_pause_pos", "ind", wmode, do_loio=False),
            "c4_dur_ind": fit_fe_ols(c4_recs, C4_DUR_COLS, "z_log_dur_n", "ind", wmode, do_loio=False),
            "c4_dur_dive": fit_fe_ols(c4_recs, C4_DUR_COLS, "z_log_dur_n", "dive_id", wmode, do_loio=False),
        }

    return {
        "digests": digests,
        "counts": counts,
        "subphase_stats": sub_stats,
        "verdicts": verdicts,
        "c3_fpe_identity_diff": abs((c3_fpe["beta"]["term_s"] - c3_pause["beta"]["term_s"]) - 1.0),
        "primary": {
            "ibi_ind": ibi_ind,
            "ibi_dive": ibi_dive,
            "ttnb_ind": ttnb_ind,
            "ttnb_dive": ttnb_dive,
            "ppos_ind": ppos_ind,
            "ppos_dive": ppos_dive,
            "p01_ind": p01_ind,
            "has_ind": has_ind,
            "c3_pause": c3_pause,
            "c3_fpe": c3_fpe,
            "c4_dur_ind": c4_dur_ind,
            "c4_dur_dive": c4_dur_dive,
        },
        "sensitivities": sensitivities,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ds1", default=os.environ.get("S101B_ZIP", ""))
    ap.add_argument("--ds2", default=os.environ.get("S243C_DS2", ""))
    ap.add_argument("--ds3", default=os.environ.get("S243C_DS3", ""))
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()
    if not (args.ds1 and args.ds2 and args.ds3):
        raise SystemExit("Provide --ds1, --ds2, --ds3 (or env S101B_ZIP, S243C_DS2, S243C_DS3).")
    res = run_analysis(args.ds1, args.ds2, args.ds3, verify_hash=True)
    text = json.dumps(res, indent=2)
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
