#!/usr/bin/env python3
"""Acoustic-energy & foraging-mode mechanism test for Norway S243C terminal->next_ibi.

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

BASE_COLS = [
    "log1p_ramp", "log1p_plat", "log1p_term",
    "depth_m", "log_mrate", "log_xrate",
    "log_odba", "abs_vs", "log_pv", "log_hv",
]
M1_PP_COLS = BASE_COLS + ["plat_pp", "last5_dpp"]
M1_S90_COLS = BASE_COLS + ["plat_s90", "last5_ds90"]
M1_TERM_PP_COLS = BASE_COLS + ["plat_pp", "dpp_term"]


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
    m = x.size
    if m == 0:
        return x.copy()
    padded = np.full(m + 4, np.nan, dtype=np.float64)
    padded[2 : m + 2] = x
    win = np.column_stack([padded[j : j + m] for j in range(5)])
    return np.nanmedian(win, axis=1)


def segment_with_levels(
    t: np.ndarray,
    pp: np.ndarray,
    s90: np.ndarray,
    cl: np.ndarray,
    frac: float = 0.70,
) -> dict[str, Any] | None:
    if t.size < 11:
        return None
    dt = np.diff(t)
    mask = dt > 1e-6
    valid_idx = np.flatnonzero(mask)
    if valid_idx.size < 10:
        return None
    t_left = t[valid_idx]
    t_right = t[valid_idx + 1]
    inst_rate = 1.0 / dt[valid_idx]
    sig = rolling_median_5(inst_rate)

    p90 = float(np.percentile(sig, 90.0))
    med_rate = float(np.median(inst_rate))
    if p90 <= 0.0 or med_rate <= 0.0 or not (math.isfinite(p90) and math.isfinite(med_rate)):
        return None
    hi = np.flatnonzero(sig >= frac * p90)
    if hi.size == 0:
        return None
    i_start, i_end = int(hi[0]), int(hi[-1])
    p_start = int(valid_idx[i_start])
    p_end = int(valid_idx[i_end]) + 1

    plat_pp = float(np.median(pp[p_start : p_end + 1]))
    plat_s90 = float(np.median(s90[p_start : p_end + 1]))
    last5_dpp = float(np.median(pp[-5:])) - plat_pp
    last5_ds90 = float(np.median(s90[-5:])) - plat_s90

    n_term = int(pp.size - (p_end + 1))
    dpp_term: float | None = None
    ds90_term: float | None = None
    if n_term >= 2:
        dpp_term = float(np.median(pp[p_end + 1 :])) - plat_pp
        ds90_term = float(np.median(s90[p_end + 1 :])) - plat_s90

    return {
        "ramp_s": float(t_left[i_start] - t_left[0]),
        "plat_s": float(t_right[i_end] - t_left[i_start]),
        "term_s": float(t_right[-1] - t_right[i_end]),
        "med_rate": med_rate,
        "p90_rate": p90,
        "clipped_frac": float(np.mean(cl > 0)),
        "plat_pp": plat_pp,
        "plat_s90": plat_s90,
        "last5_dpp": last5_dpp,
        "last5_ds90": last5_ds90,
        "n_term_clicks": n_term,
        "dpp_term": dpp_term,
        "ds90_term": ds90_term,
    }


def load_inputs(ds1: str, ds2: str, ds3: str, verify_hash: bool = True) -> tuple[list[dict[str, str]], dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]], dict[str, str]]:
    digests = {"ds1": sha256_file(ds1), "ds2": sha256_file(ds2), "ds3": sha256_file(ds3)}
    if verify_hash:
        assert digests["ds1"] == SHA_DS1
        assert digests["ds2"] == SHA_DS2
        assert digests["ds3"] == SHA_DS3
    with zipfile.ZipFile(ds1, "r") as zf:
        braw = zf.read(BTAB_MEMBER).decode("utf-8-sig")
    brows = [r for r in csv.DictReader(io.StringIO(braw)) if _pf(r.get("sfromtot")) is not None]

    clicks = {}
    for zp in (ds2, ds3):
        with zipfile.ZipFile(zp, "r") as zf:
            for fn in sorted(zf.namelist()):
                if not fn.endswith(".mat"):
                    continue
                ind = fn.replace("C_table_", "").replace(".mat", "")
                m = scipy.io.loadmat(io.BytesIO(zf.read(fn)), struct_as_record=False, squeeze_me=True)
                t = np.asarray(m["sfromtot"], dtype=np.float64).ravel()
                pp = np.asarray(m["ppeak"], dtype=np.float64).ravel()
                s9 = np.asarray(m["sel90"], dtype=np.float64).ravel()
                cl = np.asarray(m["clipped"], dtype=np.float64).ravel()
                ok = np.isfinite(t) & np.isfinite(pp) & np.isfinite(s9)
                t, pp, s9, cl = t[ok], pp[ok], s9[ok], cl[ok]
                order = np.argsort(t, kind="mergesort")
                clicks[ind] = (t[order], pp[order], s9[order], cl[order])
    return brows, clicks, digests


def build_pairs(
    brows: list[dict[str, str]],
    clicks: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
    frac: float = 0.70,
    dive_gap_s: float = 600.0,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    b_by_ind: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for r in brows:
        b_by_ind[r["ind"]].append(r)

    counts = {
        "valid_buzz_rows": len(brows),
        "n_deployments_raw": len(b_by_ind),
        "n_days_raw": len({k[:8] for k in b_by_ind}),
        "last_buzz": 0,
        "na_or_nonfin": 0,
        "nonpos_ibi": 0,
        "gt_600s": 0,
        "no_click_split": 0,
        "eligible_pairs": 0,
        "n_term_ge2": 0,
    }
    pairs: list[dict[str, Any]] = []

    for ind in sorted(b_by_ind):
        rs = sorted(b_by_ind[ind], key=lambda r: float(r["sfromtot"]))
        t_all, pp_all, s9_all, cl_all = clicks[ind]

        dids: list[str] = []
        di = 0
        pe: float | None = None
        for r in rs:
            s, d = float(r["sfromtot"]), float(r["duration"])
            if pe is None or s - pe > dive_gap_s:
                di += 1
            dids.append(f"{ind}_d{di}")
            pe = s + d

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
            if dur_k <= 0 or pause_k < 0 or odba_k <= 0 or pv_k < 0 or hv_k < 0:
                counts["na_or_nonfin"] += 1
                continue
            if ibi_n <= 0:
                counts["nonpos_ibi"] += 1
                continue
            ttnb = pause_k + ibi_n
            if ttnb <= 0:
                counts["nonpos_ibi"] += 1
                continue
            if ttnb > 600.0:
                counts["gt_600s"] += 1
                continue

            i0 = int(np.searchsorted(t_all, s_k - 1e-3, side="left"))
            i1 = int(np.searchsorted(t_all, s_k + dur_k + 1e-3, side="right"))
            seg = segment_with_levels(t_all[i0:i1], pp_all[i0:i1], s9_all[i0:i1], cl_all[i0:i1], frac=frac)
            if seg is None:
                counts["no_click_split"] += 1
                continue

            counts["eligible_pairs"] += 1
            if seg["dpp_term"] is not None:
                counts["n_term_ge2"] += 1
            pairs.append({
                "ind": ind,
                "day": ind[:8],
                "dive_id": dids[k],
                "filt": cur.get("filtBool1", "").strip().upper() == "TRUE",
                "buzztype": (cur.get("buzztype") or "NA").strip() or "NA",
                "clipped_frac": seg["clipped_frac"],
                "log_next_ibi": math.log(ibi_n),
                "log_pause_pos": math.log(pause_k) if pause_k > 0.0 else None,
                "log1p_ramp": math.log1p(seg["ramp_s"]),
                "log1p_plat": math.log1p(seg["plat_s"]),
                "log1p_term": math.log1p(seg["term_s"]),
                "depth_m": dep_k,
                "log_mrate": math.log(seg["med_rate"]),
                "log_xrate": math.log(seg["p90_rate"]),
                "log_odba": math.log(odba_k),
                "abs_vs": abs(vs_k),
                "log_pv": math.log(pv_k + 1e-4),
                "log_hv": math.log(hv_k + 1e-4),
                "plat_pp": seg["plat_pp"],
                "plat_s90": seg["plat_s90"],
                "last5_dpp": seg["last5_dpp"],
                "last5_ds90": seg["last5_ds90"],
                "dpp_term": seg["dpp_term"],
                "ds90_term": seg["ds90_term"],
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


def compute_verdicts(
    m1_base: dict[str, Any],
    m1_pp: dict[str, Any],
    m2_dpp: dict[str, Any],
    m3_strata: dict[str, Any],
    m1_pp_dive: dict[str, Any],
    ppos_pp_ind: dict[str, Any],
    ppos_pp_dive: dict[str, Any],
) -> tuple[dict[str, str], float]:
    bb = m1_base["beta"]["log1p_term"]
    bp = m1_pp["beta"]["log1p_term"]
    att = abs(bb - bp) / abs(bb) if bb != 0.0 else 0.0
    cp = m1_pp["dep_ci95"]["log1p_term"]
    cpp = m1_pp["dep_ci95"]["plat_pp"]
    cl5 = m1_pp["dep_ci95"]["last5_dpp"]
    e_sig = (cpp[0] > 0 or cpp[1] < 0) or (cl5[0] > 0 or cl5[1] < 0)
    if cp[1] < 0.0 and m1_pp["loio_max"]["log1p_term"] < 0.0 and att < 0.25:
        v1 = "TIMING_INDEPENDENT_OF_ENERGY"
    elif (att >= 0.25 or (cp[0] <= 0.0 <= cp[1])) and e_sig:
        v1 = "ENERGY_MEDIATES_TERM"
    else:
        v1 = "MECHANISM_MIXED"

    cm2 = m2_dpp["dep_ci95"]["log1p_term"]
    if cm2[0] > 0.0 and m2_dpp["loio_min"]["log1p_term"] > 0.0:
        v2 = "TAIL_POWERS_UP"
    elif cm2[1] < 0.0 and m2_dpp["loio_max"]["log1p_term"] < 0.0:
        v2 = "TAIL_FADES_DOWN"
    else:
        v2 = "TAIL_LEVEL_NEUTRAL"

    cls4 = ("shallow-sparse", "mid-active", "deep", "deep-descent")
    neg_pts = sum(1 for k in cls4 if m3_strata[k]["ibi_pp"]["beta"]["log1p_term"] < 0.0)
    neg_cis = [k for k in cls4 if m3_strata[k]["ibi_pp"]["dep_ci95"]["log1p_term"][1] < 0.0]
    if neg_pts == 4 and len(neg_cis) >= 3:
        v3 = "UNIFORM_ACROSS_MODES"
    elif neg_cis and set(neg_cis).issubset({"deep", "deep-descent"}):
        v3 = "MODE_SPECIFIC_DEEP"
    else:
        v3 = "STRATA_MIXED"

    def _same_sig(a: dict[str, Any], b: dict[str, Any], col: str) -> bool:
        ca, cb = a["dep_ci95"][col], b["dep_ci95"][col]
        sa = ca[0] > 0 or ca[1] < 0
        sb = cb[0] > 0 or cb[1] < 0
        return bool(sa and sb and a["beta"][col] * b["beta"][col] > 0)

    if _same_sig(m1_pp, m1_pp_dive, "last5_dpp"):
        v4 = "ENDING_LEVEL_PREDICTS_SEARCH"
    elif _same_sig(ppos_pp_ind, ppos_pp_dive, "last5_dpp"):
        v4 = "ENDING_LEVEL_PREDICTS_PAUSE"
    else:
        v4 = "ENDING_LEVEL_NULL"

    return {"M1": v1, "M2": v2, "M3": v3, "M4": v4}, float(att)


def run_analysis(ds1: str, ds2: str, ds3: str, verify_hash: bool = True) -> dict[str, Any]:
    brows, clicks, digests = load_inputs(ds1, ds2, ds3, verify_hash=verify_hash)
    pairs, counts = build_pairs(brows, clicks, frac=0.70)

    amp_stats = {}
    for col in ("plat_pp", "last5_dpp", "dpp_term", "plat_s90", "last5_ds90", "ds90_term"):
        vals = np.array([p[col] for p in pairs if p[col] is not None], dtype=np.float64)
        amp_stats[col] = {
            "n": int(vals.size),
            "med": float(np.median(vals)),
            "p10": float(np.percentile(vals, 10.0)),
            "p90": float(np.percentile(vals, 90.0)),
            "mean": float(np.mean(vals)),
        }

    ppos = [p for p in pairs if p["log_pause_pos"] is not None]
    term_ge2 = [p for p in pairs if p["dpp_term"] is not None]

    m1_base = fit_fe_ols(pairs, BASE_COLS, "log_next_ibi", "ind", "ind_eq")
    m1_pp = fit_fe_ols(pairs, M1_PP_COLS, "log_next_ibi", "ind", "ind_eq")
    m1_pp_dive = fit_fe_ols(pairs, M1_PP_COLS, "log_next_ibi", "dive_id", "ind_eq")
    m1_s90 = fit_fe_ols(pairs, M1_S90_COLS, "log_next_ibi", "ind", "ind_eq")
    m1_term_pp = fit_fe_ols(term_ge2, M1_TERM_PP_COLS, "log_next_ibi", "ind", "ind_eq")
    ppos_pp_ind = fit_fe_ols(ppos, M1_PP_COLS, "log_pause_pos", "ind", "ind_eq")
    ppos_pp_dive = fit_fe_ols(ppos, M1_PP_COLS, "log_pause_pos", "dive_id", "ind_eq")

    m2_dpp_ind = fit_fe_ols(term_ge2, BASE_COLS, "dpp_term", "ind", "ind_eq")
    m2_dpp_dive = fit_fe_ols(term_ge2, BASE_COLS, "dpp_term", "dive_id", "ind_eq")
    m2_last5_ind = fit_fe_ols(pairs, BASE_COLS, "last5_dpp", "ind", "ind_eq")
    m2_ds90_ind = fit_fe_ols(term_ge2, BASE_COLS, "ds90_term", "ind", "ind_eq")

    m3_strata: dict[str, Any] = {}
    for bt in ("shallow-sparse", "mid-active", "deep", "deep-descent", "NA"):
        sub = [p for p in pairs if p["buzztype"] == bt]
        sub_ppos = [p for p in sub if p["log_pause_pos"] is not None]
        m3_strata[bt] = {
            "n_raw": len(sub),
            "ibi_pp": fit_fe_ols(sub, M1_PP_COLS, "log_next_ibi", "ind", "ind_eq", do_loio=False),
            "ppos_pp": fit_fe_ols(sub_ppos, M1_PP_COLS, "log_pause_pos", "ind", "ind_eq", do_loio=False),
        }

    verdicts, attenuation = compute_verdicts(m1_base, m1_pp, m2_dpp_ind, m3_strata, m1_pp_dive, ppos_pp_ind, ppos_pp_dive)

    sensitivities: dict[str, Any] = {}
    for label, frac in (("T60", 0.60), ("T80", 0.80)):
        sp, sc = build_pairs(brows, clicks, frac=frac)
        st = [p for p in sp if p["dpp_term"] is not None]
        sensitivities[label] = {
            "n_pairs": sc["eligible_pairs"],
            "m1_pp": fit_fe_ols(sp, M1_PP_COLS, "log_next_ibi", "ind", "ind_eq", do_loio=False),
            "m2_dpp": fit_fe_ols(st, BASE_COLS, "dpp_term", "ind", "ind_eq", do_loio=False),
        }
    for slabel, pred in (("S_NO_CLIP", lambda p: p["clipped_frac"] == 0.0), ("S_FILT_TRUE", lambda p: p["filt"])):
        sp = [p for p in pairs if pred(p)]
        st = [p for p in sp if p["dpp_term"] is not None]
        sensitivities[slabel] = {
            "n_pairs": len(sp),
            "m1_pp": fit_fe_ols(sp, M1_PP_COLS, "log_next_ibi", "ind", "ind_eq", do_loio=False),
            "m2_dpp": fit_fe_ols(st, BASE_COLS, "dpp_term", "ind", "ind_eq", do_loio=False),
        }
    for wlabel, wmode in (("S_DAY_EQ", "day_eq"), ("S_UNWEIGHTED", "unweighted")):
        sensitivities[wlabel] = {
            "m1_pp": fit_fe_ols(pairs, M1_PP_COLS, "log_next_ibi", "ind", wmode, do_loio=False),
            "m2_dpp": fit_fe_ols(term_ge2, BASE_COLS, "dpp_term", "ind", wmode, do_loio=False),
        }

    return {
        "digests": digests,
        "counts": counts,
        "amp_stats": amp_stats,
        "m1_term_attenuation": attenuation,
        "verdicts": verdicts,
        "primary": {
            "m1_base": m1_base,
            "m1_pp": m1_pp,
            "m1_pp_dive": m1_pp_dive,
            "m1_s90": m1_s90,
            "m1_term_pp": m1_term_pp,
            "ppos_pp_ind": ppos_pp_ind,
            "ppos_pp_dive": ppos_pp_dive,
            "m2_dpp_ind": m2_dpp_ind,
            "m2_dpp_dive": m2_dpp_dive,
            "m2_last5_ind": m2_last5_ind,
            "m2_ds90_ind": m2_ds90_ind,
        },
        "m3_strata": m3_strata,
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
        raise SystemExit("Provide --ds1, --ds2, --ds3.")
    res = run_analysis(args.ds1, args.ds2, args.ds3, verify_hash=True)
    text = json.dumps(res, indent=2)
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
