#!/usr/bin/env python3
"""Intra-buzz ltab.csv sub-phase decomposition and pseudo-dive FE audit (S101B).

Reads ONLY IsojunnoMiller_2018_btab.csv and IsojunnoMiller_2018_ltab.csv from
S101B Data_Sheet_1.ZIP (SHA-256 verified). Never loads .Rd.
Implements the pre-registered plan.md verbatim.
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

EXPECTED_SHA256 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
BTAB_MEMBER = "IsojunnoMiller_2018_btab.csv"
LTAB_MEMBER = "IsojunnoMiller_2018_ltab.csv"
NA_TOKENS = {"", "NA", "NaN", "nan", "Inf", "-Inf", "inf", "-inf"}
BOOT_DRAWS = 2000
DEP_SEED = 20261227
DAY_SEED = 20261228

CTRL_COLS = ["depth_m", "log_rmax", "log_repc", "log_odba", "abs_vs", "log_pv", "log_hv"]
Q1_COLS = ["ramp_s", "plat_s", "term_s"] + CTRL_COLS
Q2_COLS = ["log1p_ramp", "log1p_plat", "log1p_term"] + CTRL_COLS
Q3_DUR_COLS = ["z_log_dur_k"] + CTRL_COLS
Q3_SUB_COLS = ["z_log1p_ramp_k", "z_log1p_plat_k", "z_log1p_term_k"] + CTRL_COLS
Q4_COLS = ["log_ttnb", "log1p_ramp", "log1p_plat", "log1p_term"] + CTRL_COLS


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


def load_tables(zip_path: str, verify_hash: bool = True) -> tuple[list[dict[str, str]], list[dict[str, str]], str]:
    digest = sha256_file(zip_path)
    if verify_hash and digest != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}")
    with zipfile.ZipFile(zip_path, "r") as zf:
        braw = zf.read(BTAB_MEMBER).decode("utf-8-sig")
        lraw = zf.read(LTAB_MEMBER).decode("utf-8-sig")
    brows = [r for r in csv.DictReader(io.StringIO(braw)) if _pf(r.get("sfromtot")) is not None]
    lrows = list(csv.DictReader(io.StringIO(lraw)))
    return brows, lrows, digest


def split_subphases(
    segs: list[tuple[float, float, float]],
    frac: float = 0.70,
    anchor: str = "p90",
    only_half_s: bool = False,
) -> dict[str, float] | None:
    """Split a buzz's sorted (start, dur, clickrate) bins into ramp, plat, term."""
    use = [s for s in segs if (not only_half_s or abs(s[1] - 0.5) < 1e-6)]
    if len(use) < 4:
        return None
    rates = np.array([s[2] for s in use], dtype=np.float64)
    r_ref = float(np.percentile(rates, 90.0)) if anchor == "p90" else float(np.max(rates))
    if r_ref <= 0.0:
        return None
    theta = frac * r_ref
    hi = [i for i, r in enumerate(rates) if r >= theta]
    if not hi:
        return None
    i_start, i_end = hi[0], hi[-1]
    ramp_s = sum(use[i][1] for i in range(0, i_start))
    plat_s = sum(use[i][1] for i in range(i_start, i_end + 1))
    term_s = sum(use[i][1] for i in range(i_end + 1, len(use)))
    return {
        "n_bins": len(use),
        "r_ref": r_ref,
        "ramp_s": float(ramp_s),
        "plat_s": float(plat_s),
        "term_s": float(term_s),
        "seg_dur_sum": float(ramp_s + plat_s + term_s),
    }


def build_dataset(
    brows: list[dict[str, str]],
    lrows: list[dict[str, str]],
    frac: float = 0.70,
    anchor: str = "p90",
    only_half_s: bool = False,
    dive_gap_s: float = 600.0,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    l_by_ind: dict[str, list[tuple[float, float, float]]] = collections.defaultdict(list)
    n_ltab_bad = 0
    for r in lrows:
        st = _pf(r.get("sfromtot"))
        du = _pf(r.get("duration"))
        cr = _pf(r.get("clickrate"))
        if st is None or du is None or cr is None or du <= 0.0 or cr < 0.0:
            n_ltab_bad += 1
            continue
        l_by_ind[r["ind"]].append((st, du, cr))
    for ind in l_by_ind:
        l_by_ind[ind].sort(key=lambda x: x[0])

    b_by_ind: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for r in brows:
        b_by_ind[r["ind"]].append(r)

    counts = {
        "valid_buzz_rows": len(brows),
        "ltab_rows_raw": len(lrows),
        "ltab_rows_skipped": n_ltab_bad,
        "n_deployments_raw": len(b_by_ind),
        "n_days_raw": len({k[:8] for k in b_by_ind}),
        "n_pseudo_dives_raw": 0,
        "last_buzz": 0,
        "no_subphase_k": 0,
        "na_or_nonfin": 0,
        "nonpos_domain": 0,
        "nonpos_ibi": 0,
        "gt_600s": 0,
        "eligible_pairs": 0,
    }
    pairs: list[dict[str, Any]] = []

    for ind in sorted(b_by_ind):
        rs = sorted(b_by_ind[ind], key=lambda r: float(r["sfromtot"]))
        ls = l_by_ind.get(ind, [])

        # Pseudo-dive IDs assigned over ALL valid buzzes before filtering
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

        # Match ltab bins to each buzz in chronological order
        subs: list[dict[str, float] | None] = []
        j = 0
        for r in rs:
            s = float(r["sfromtot"])
            e = s + float(r["duration"])
            while j < len(ls) and ls[j][0] < s - 1e-3:
                j += 1
            k = j
            while k < len(ls) and ls[k][0] < e + 1e-3:
                k += 1
            subs.append(split_subphases(ls[j:k], frac=frac, anchor=anchor, only_half_s=only_half_s))
            j = k

        counts["last_buzz"] += 1
        for k in range(len(rs) - 1):
            cur, nxt = rs[k], rs[k + 1]
            sk = subs[k]
            if sk is None:
                counts["no_subphase_k"] += 1
                continue

            dur_k = _pf(cur.get("duration"))
            pause_k = _pf(cur.get("pausedurl"))
            ibi_n = _pf(nxt.get("IBI"))
            dep_k = _pf(cur.get("depth_mean"))
            dep_n = _pf(nxt.get("depth_mean"))
            odba_k = _pf(cur.get("odba_rms"))
            vs_k = _pf(cur.get("vspeed_mean"))
            pv_k = _pf(cur.get("pitch_var"))
            hv_k = _pf(cur.get("head_var"))
            rmax_k = _pf(cur.get("rMax"))
            repc_k = _pf(cur.get("repChange"))

            if any(v is None for v in (dur_k, pause_k, ibi_n, dep_k, dep_n, odba_k, vs_k, pv_k, hv_k, rmax_k, repc_k)):
                counts["na_or_nonfin"] += 1
                continue
            if dur_k <= 0.0 or pause_k < 0.0 or odba_k <= 0.0 or pv_k < 0.0 or hv_k < 0.0 or rmax_k < 0.0 or repc_k < 0.0:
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

            sn = subs[k + 1]
            dur_n = _pf(nxt.get("duration"))
            counts["eligible_pairs"] += 1
            pairs.append({
                "ind": ind,
                "day": ind[:8],
                "dive_id": dive_ids[k],
                "same_dive": dive_ids[k] == dive_ids[k + 1],
                "filt": cur.get("filtBool1", "").strip().upper() == "TRUE",
                "buzztype": (cur.get("buzztype") or "NA").strip() or "NA",
                "duration": dur_k,
                "pausedurl": pause_k,
                "has_pause": 1.0 if pause_k > 0.0 else 0.0,
                "from_plat_end": sk["term_s"] + pause_k,
                "next_ibi": ibi_n,
                "ttnb": ttnb,
                "ramp_s": sk["ramp_s"],
                "plat_s": sk["plat_s"],
                "term_s": sk["term_s"],
                "log1p_ramp": math.log1p(sk["ramp_s"]),
                "log1p_plat": math.log1p(sk["plat_s"]),
                "log1p_term": math.log1p(sk["term_s"]),
                "log_dur": math.log1p(dur_k),
                "log_ttnb": math.log(ttnb),
                "log_next_ibi": math.log(ibi_n),
                "log_pause01": math.log(pause_k + 0.1),
                "log_pause_pos": math.log(pause_k) if pause_k > 0.0 else None,
                "depth_m": dep_k,
                "log_rmax": math.log1p(rmax_k),
                "log_repc": math.log1p(repc_k),
                "log_odba": math.log(odba_k),
                "abs_vs": abs(vs_k),
                "log_pv": math.log(pv_k + 1e-4),
                "log_hv": math.log(hv_k + 1e-4),
                "log_djump": math.log1p(abs(dep_n - dep_k)),
                "has_next_sub": (sn is not None and dur_n is not None and dur_n > 0.0),
                "log_dur_n": math.log1p(dur_n) if (dur_n is not None and dur_n > 0.0) else None,
                "log1p_ramp_n": math.log1p(sn["ramp_s"]) if sn is not None else None,
                "log1p_plat_n": math.log1p(sn["plat_s"]) if sn is not None else None,
                "log1p_term_n": math.log1p(sn["term_s"]) if sn is not None else None,
            })

    counts["n_deployments_elig"] = len({p["ind"] for p in pairs})
    counts["n_days_elig"] = len({p["day"] for p in pairs})
    return pairs, counts


def _cluster_weights(records: list[dict[str, Any]], mode: str) -> np.ndarray:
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
    w_all = _cluster_weights(records, weight_mode)
    by_fe: dict[str, list[int]] = collections.defaultdict(list)
    for i, r in enumerate(records):
        by_fe[r[fe_key]].append(i)

    X_raw = np.array([[float(r[c]) for c in x_cols] for r in records], dtype=np.float64)
    y_raw = np.array([float(r[y_col]) for r in records], dtype=np.float64)

    p = len(x_cols)
    G_by_dep: dict[str, np.ndarray] = collections.defaultdict(lambda: np.zeros((p, p), dtype=np.float64))
    h_by_dep: dict[str, np.ndarray] = collections.defaultdict(lambda: np.zeros(p, dtype=np.float64))
    n_rows = 0
    n_fe = 0

    for grp in sorted(by_fe):
        idx = by_fe[grp]
        if len(idx) < 2:
            continue
        w = w_all[idx]
        w_sum = float(np.sum(w))
        Xi = X_raw[idx]
        yi = y_raw[idx]
        X_dm = Xi - (w @ Xi) / w_sum
        y_dm = yi - float(w @ yi) / w_sum
        Xw = X_dm * np.sqrt(w)[:, None]
        yw = y_dm * np.sqrt(w)
        dep = records[idx[0]]["ind"]
        G_by_dep[dep] += Xw.T @ Xw
        h_by_dep[dep] += Xw.T @ yw
        n_rows += len(idx)
        n_fe += 1

    deps = sorted(G_by_dep)
    if not deps:
        raise ValueError(f"No {fe_key} group with >= 2 rows.")
    G_tot = sum(G_by_dep[g] for g in deps)
    h_tot = sum(h_by_dep[g] for g in deps)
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
                arr.append(np.linalg.solve(G_tot - G_by_dep[g], h_tot - h_by_dep[g]))
            except np.linalg.LinAlgError:
                continue
        if arr:
            mat = np.vstack(arr)
            out["loio_min"] = {c: float(mat[:, j].min()) for j, c in enumerate(x_cols)}
            out["loio_max"] = {c: float(mat[:, j].max()) for j, c in enumerate(x_cols)}

    if do_bootstrap and len(deps) >= 2:
        G_stack = np.stack([G_by_dep[g] for g in deps], axis=0)
        h_stack = np.stack([h_by_dep[g] for g in deps], axis=0)
        n_g = len(deps)
        rng_dep = np.random.default_rng(dep_seed)
        draws = np.empty((BOOT_DRAWS, p), dtype=np.float64)
        valid = 0
        for _ in range(BOOT_DRAWS):
            mult = np.bincount(rng_dep.integers(0, n_g, size=n_g), minlength=n_g).astype(np.float64)
            try:
                draws[valid] = np.linalg.solve(
                    np.tensordot(mult, G_stack, axes=(0, 0)),
                    np.tensordot(mult, h_stack, axes=(0, 0)),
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
        Gd_stack = np.stack([sum(G_by_dep[g] for g in deps if g[:8] == d) for d in days], axis=0)
        hd_stack = np.stack([sum(h_by_dep[g] for g in deps if g[:8] == d) for d in days], axis=0)
        n_d = len(days)
        rng_day = np.random.default_rng(day_seed)
        ddraws = np.empty((BOOT_DRAWS, p), dtype=np.float64)
        dvalid = 0
        for _ in range(BOOT_DRAWS):
            mult = np.bincount(rng_day.integers(0, n_d, size=n_d), minlength=n_d).astype(np.float64)
            try:
                ddraws[dvalid] = np.linalg.solve(
                    np.tensordot(mult, Gd_stack, axes=(0, 0)),
                    np.tensordot(mult, hd_stack, axes=(0, 0)),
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


def prepare_q3_sample(pairs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cand = [p for p in pairs if p["same_dive"] and p["has_next_sub"]]
    dive_cnt = collections.Counter(p["dive_id"] for p in cand)
    sub = [dict(p) for p in cand if dive_cnt[p["dive_id"]] >= 2]
    for src, dst in (
        ("log_dur", "z_log_dur_k"),
        ("log_dur_n", "z_log_dur_n"),
        ("log1p_ramp", "z_log1p_ramp_k"),
        ("log1p_plat", "z_log1p_plat_k"),
        ("log1p_term", "z_log1p_term_k"),
        ("log1p_ramp_n", "z_log1p_ramp_n"),
        ("log1p_plat_n", "z_log1p_plat_n"),
        ("log1p_term_n", "z_log1p_term_n"),
    ):
        arr = np.array([r[src] for r in sub], dtype=np.float64)
        mu, sd = float(arr.mean()), float(arr.std(ddof=0))
        if sd == 0.0:
            raise ValueError(f"Zero variance for {src} in Q3 sample.")
        for r, v in zip(sub, arr):
            r[dst] = float((v - mu) / sd)
    return sub


def compute_verdicts(
    q1_pause: dict[str, Any],
    q2_has: dict[str, Any],
    q2_pos: dict[str, Any],
    q2_p01: dict[str, Any],
    q3_ind: dict[str, Any],
    q3_dive: dict[str, Any],
    q4_filt: dict[str, Any],
) -> dict[str, str]:
    c1 = q1_pause["dep_ci95"]["term_s"]
    if c1[0] > -1.0 and c1[1] < 0.0:
        v1 = "PARTIAL_COMPENSATION"
    elif c1[0] <= -1.0 <= c1[1] and c1[1] < 0.0:
        v1 = "EXACT_COMPENSATION"
    elif c1[0] > 0.0:
        v1 = "TERM_EXTENDS_PAUSE"
    else:
        v1 = "NO_TERM_COMPENSATION"

    def _opp_sig(res: dict[str, Any]) -> bool:
        bp, bt = res["beta"]["log1p_plat"], res["beta"]["log1p_term"]
        cp, ct = res["dep_ci95"]["log1p_plat"], res["dep_ci95"]["log1p_term"]
        p_sig = cp[0] > 0.0 or cp[1] < 0.0
        t_sig = ct[0] > 0.0 or ct[1] < 0.0
        return bool(p_sig and t_sig and (bp * bt < 0.0))

    cp_has, cp_pos = q2_has["dep_ci95"]["log1p_plat"], q2_pos["dep_ci95"]["log1p_plat"]
    ct_has, ct_pos = q2_has["dep_ci95"]["log1p_term"], q2_pos["dep_ci95"]["log1p_term"]
    if _opp_sig(q2_p01) or _opp_sig(q2_pos):
        v2 = "SUBPHASES_SPLIT_PAUSE"
    elif cp_has[0] > 0.0 and (cp_pos[0] <= 0.0 <= cp_pos[1]):
        v2 = "PLAT_DRIVES_EXTENSIVE_MARGIN"
    elif (ct_has[0] > 0.0 or ct_has[1] < 0.0) and (ct_pos[0] <= 0.0 <= ct_pos[1]):
        v2 = "TERM_DRIVES_EXTENSIVE_MARGIN"
    else:
        v2 = "SUBPHASE_PAUSE_MIXED"

    ci_ind = q3_ind["dep_ci95"]["z_log_dur_k"]
    ci_dive = q3_dive["dep_ci95"]["z_log_dur_k"]
    if ci_dive[0] > 0.0 and q3_dive["loio_min"]["z_log_dur_k"] > 0.0:
        v3 = "CARRYOVER_SURVIVES_DIVE_FE"
    elif ci_ind[0] > 0.0 and (ci_dive[1] <= 0.0 or (ci_dive[0] <= 0.0 <= ci_dive[1])):
        v3 = "CARRYOVER_DIVE_STATE_ARTIFACT"
    else:
        v3 = "CARRYOVER_NULL_BOTH"

    sigs = [
        k for k in ("log1p_ramp", "log1p_plat", "log1p_term")
        if q4_filt["dep_ci95"][k][0] > 0.0 or q4_filt["dep_ci95"][k][1] < 0.0
    ]
    if sigs == ["log1p_plat"]:
        v4 = "PLAT_CARRIES_FILT_DJUMP"
    elif sigs == ["log1p_term"]:
        v4 = "TERM_CARRIES_FILT_DJUMP"
    elif sigs == ["log1p_ramp"]:
        v4 = "RAMP_CARRIES_FILT_DJUMP"
    else:
        v4 = "SUBPHASE_DJUMP_NULL_OR_SHARED"

    return {"Q1": v1, "Q2": v2, "Q3": v3, "Q4": v4}


def run_analysis(zip_path: str, verify_hash: bool = True) -> dict[str, Any]:
    brows, lrows, digest = load_tables(zip_path, verify_hash=verify_hash)
    pairs, counts = build_dataset(brows, lrows, frac=0.70, anchor="p90", only_half_s=False, dive_gap_s=600.0)

    # Summary stats of sub-phase durations
    sub_stats = {}
    for col in ("ramp_s", "plat_s", "term_s", "duration"):
        arr = np.array([p[col] for p in pairs], dtype=np.float64)
        sub_stats[col] = {
            "med": float(np.median(arr)),
            "p90": float(np.percentile(arr, 90.0)),
            "mean": float(np.mean(arr)),
            "zero_share": float(np.mean(arr == 0.0)),
        }

    q1_recs = [p for p in pairs if p["pausedurl"] <= 60.0]
    q1_pause = fit_fe_ols(q1_recs, Q1_COLS, "pausedurl", "ind", "ind_eq")
    q1_fpe = fit_fe_ols(q1_recs, Q1_COLS, "from_plat_end", "ind", "ind_eq")

    q2_has = fit_fe_ols(pairs, Q2_COLS, "has_pause", "ind", "ind_eq")
    q2_pos_recs = [p for p in pairs if p["log_pause_pos"] is not None]
    q2_pos = fit_fe_ols(q2_pos_recs, Q2_COLS, "log_pause_pos", "ind", "ind_eq")
    q2_p01 = fit_fe_ols(pairs, Q2_COLS, "log_pause01", "ind", "ind_eq")
    q2_ttnb = fit_fe_ols(pairs, Q2_COLS, "log_ttnb", "ind", "ind_eq")
    q2_ibi = fit_fe_ols(pairs, Q2_COLS, "log_next_ibi", "ind", "ind_eq")

    q3_recs = prepare_q3_sample(pairs)
    q3_dur_ind = fit_fe_ols(q3_recs, Q3_DUR_COLS, "z_log_dur_n", "ind", "ind_eq")
    q3_dur_dive = fit_fe_ols(q3_recs, Q3_DUR_COLS, "z_log_dur_n", "dive_id", "ind_eq")
    q3_sub_ind = {
        y: fit_fe_ols(q3_recs, Q3_SUB_COLS, y, "ind", "ind_eq")
        for y in ("z_log1p_ramp_n", "z_log1p_plat_n", "z_log1p_term_n")
    }
    q3_sub_dive = {
        y: fit_fe_ols(q3_recs, Q3_SUB_COLS, y, "dive_id", "ind_eq")
        for y in ("z_log1p_ramp_n", "z_log1p_plat_n", "z_log1p_term_n")
    }

    q4_main = fit_fe_ols(pairs, Q4_COLS, "log_djump", "ind", "ind_eq")
    filt_recs = [p for p in pairs if p["filt"]]
    q4_filt = fit_fe_ols(filt_recs, Q4_COLS, "log_djump", "ind", "ind_eq")
    q4_filt_dive = fit_fe_ols(filt_recs, Q4_COLS, "log_djump", "dive_id", "ind_eq")

    verdicts = compute_verdicts(q1_pause, q2_has, q2_pos, q2_p01, q3_dur_ind, q3_dur_dive, q4_filt)

    # Pre-registered sensitivities
    sensitivities: dict[str, Any] = {}
    for label, frac, anchor, half_only in (
        ("T60", 0.60, "p90", False),
        ("T80", 0.80, "p90", False),
        ("T_MAX", 0.70, "max", False),
        ("ONLY_HALF_S", 0.70, "p90", True),
    ):
        sp, sc = build_dataset(brows, lrows, frac=frac, anchor=anchor, only_half_s=half_only, dive_gap_s=600.0)
        sq1 = fit_fe_ols([p for p in sp if p["pausedurl"] <= 60.0], Q1_COLS, "pausedurl", "ind", "ind_eq", do_loio=False)
        sq2h = fit_fe_ols(sp, Q2_COLS, "has_pause", "ind", "ind_eq", do_loio=False)
        sq2p = fit_fe_ols([p for p in sp if p["log_pause_pos"] is not None], Q2_COLS, "log_pause_pos", "ind", "ind_eq", do_loio=False)
        sq2p01 = fit_fe_ols(sp, Q2_COLS, "log_pause01", "ind", "ind_eq", do_loio=False)
        sq3r = prepare_q3_sample(sp)
        sq3d = fit_fe_ols(sq3r, Q3_DUR_COLS, "z_log_dur_n", "dive_id", "ind_eq", do_loio=False)
        sensitivities[label] = {
            "n_pairs": sc["eligible_pairs"],
            "q1_pause": sq1,
            "q2_has_pause": sq2h,
            "q2_log_pause_pos": sq2p,
            "q2_log_pause01": sq2p01,
            "q3_dur_dive": sq3d,
        }

    sensitivities["S_FILT_TRUE"] = {
        "q1_pause": fit_fe_ols([p for p in filt_recs if p["pausedurl"] <= 60.0], Q1_COLS, "pausedurl", "ind", "ind_eq", do_loio=False),
        "q2_has_pause": fit_fe_ols(filt_recs, Q2_COLS, "has_pause", "ind", "ind_eq", do_loio=False),
        "q2_log_pause_pos": fit_fe_ols([p for p in filt_recs if p["log_pause_pos"] is not None], Q2_COLS, "log_pause_pos", "ind", "ind_eq", do_loio=False),
        "q2_log_pause01": fit_fe_ols(filt_recs, Q2_COLS, "log_pause01", "ind", "ind_eq", do_loio=False),
    }
    sensitivities["S_DAY_EQ"] = {
        "q1_pause": fit_fe_ols(q1_recs, Q1_COLS, "pausedurl", "ind", "day_eq", do_loio=False),
        "q2_has_pause": fit_fe_ols(pairs, Q2_COLS, "has_pause", "ind", "day_eq", do_loio=False),
        "q2_log_pause_pos": fit_fe_ols(q2_pos_recs, Q2_COLS, "log_pause_pos", "ind", "day_eq", do_loio=False),
        "q3_dur_ind": fit_fe_ols(q3_recs, Q3_DUR_COLS, "z_log_dur_n", "ind", "day_eq", do_loio=False),
        "q3_dur_dive": fit_fe_ols(q3_recs, Q3_DUR_COLS, "z_log_dur_n", "dive_id", "day_eq", do_loio=False),
    }
    sensitivities["S_UNWEIGHTED"] = {
        "q1_pause": fit_fe_ols(q1_recs, Q1_COLS, "pausedurl", "ind", "unweighted", do_loio=False),
        "q2_has_pause": fit_fe_ols(pairs, Q2_COLS, "has_pause", "ind", "unweighted", do_loio=False),
        "q2_log_pause_pos": fit_fe_ols(q2_pos_recs, Q2_COLS, "log_pause_pos", "ind", "unweighted", do_loio=False),
        "q3_dur_ind": fit_fe_ols(q3_recs, Q3_DUR_COLS, "z_log_dur_n", "ind", "unweighted", do_loio=False),
        "q3_dur_dive": fit_fe_ols(q3_recs, Q3_DUR_COLS, "z_log_dur_n", "dive_id", "unweighted", do_loio=False),
    }
    for glabel, gval in (("S_GAP_300", 300.0), ("S_GAP_1200", 1200.0)):
        gp, _ = build_dataset(brows, lrows, frac=0.70, anchor="p90", only_half_s=False, dive_gap_s=gval)
        gq3 = prepare_q3_sample(gp)
        sensitivities[glabel] = {
            "q3_dur_ind": fit_fe_ols(gq3, Q3_DUR_COLS, "z_log_dur_n", "ind", "ind_eq", do_loio=False),
            "q3_dur_dive": fit_fe_ols(gq3, Q3_DUR_COLS, "z_log_dur_n", "dive_id", "ind_eq", do_loio=False),
        }

    return {
        "source_sha256": digest,
        "members": [BTAB_MEMBER, LTAB_MEMBER],
        "counts": counts,
        "subphase_stats": sub_stats,
        "verdicts": verdicts,
        "q1_fpe_identity_diff": abs((q1_fpe["beta"]["term_s"] - q1_pause["beta"]["term_s"]) - 1.0),
        "primary": {
            "Q1_pause": q1_pause,
            "Q1_from_plat_end": q1_fpe,
            "Q2_has_pause": q2_has,
            "Q2_log_pause_pos": q2_pos,
            "Q2_log_pause01": q2_p01,
            "Q2_log_ttnb": q2_ttnb,
            "Q2_log_next_ibi": q2_ibi,
            "Q3_dur_ind": q3_dur_ind,
            "Q3_dur_dive": q3_dur_dive,
            "Q3_sub_ind": q3_sub_ind,
            "Q3_sub_dive": q3_sub_dive,
            "Q4_djump_main": q4_main,
            "Q4_djump_filt": q4_filt,
            "Q4_djump_filt_dive": q4_filt_dive,
        },
        "sensitivities": sensitivities,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zip-path", default=os.environ.get("S101B_ZIP", ""))
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()
    if not args.zip_path:
        raise SystemExit("Provide --zip-path or S101B_ZIP.")
    res = run_analysis(args.zip_path, verify_hash=True)
    text = json.dumps(res, indent=2)
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
