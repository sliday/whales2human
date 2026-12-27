#!/usr/bin/env python3
"""Project CETI 2024 out-of-decade carryover, ramp compartment, depth & path test (S590Z).

Reads ONLY ceti2024_buzz_features.csv (SHA-256 verified). Never loads .RData.
Implements plan.md verbatim.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from typing import Any

import numpy as np

SHA_CETI = "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"
NA_TOKENS = {"", "NA", "NaN", "nan", "Inf", "-Inf", "inf", "-inf"}
BOOT_DRAWS = 2000
UNIT_SEED = 20261227

X_KIN = ["log1p_ramp", "log1p_post_ramp", "depth_mean_m", "log_mrate", "log_xrate"]
X_NO_DEPTH = ["log1p_ramp", "log1p_post_ramp", "log_mrate", "log_xrate"]
CO_CTRL = ["z_log_dur_k", "log_mrate", "log_xrate"]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pf(val: str | None) -> float | None:
    if val is None or val in NA_TOKENS:
        return None
    try:
        x = float(val)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def build_rows(raw_rows: list[dict[str, str]], start_to_start: bool = False) -> tuple[list[dict[str, Any]], dict[str, int]]:
    idx_map = {(r["dive_id"], int(r["buzz_order_in_dive"])): r for r in raw_rows}
    rows: list[dict[str, Any]] = []
    skipped_missing = 0
    skipped_nonpos_search = 0
    skipped_no_next = 0

    for r in raw_rows:
        dur = pf(r["buzz_duration_s"])
        ramp = pf(r["ramp_up_duration_s"])
        pause = pf(r["post_buzz_pause_s"])
        ttnb = pf(r["time_to_next_buzz_s"])
        mr = pf(r["median_click_rate_hz"])
        xr = pf(r["max_click_rate_hz"])
        if None in (dur, ramp, pause, ttnb, mr, xr):
            skipped_missing += 1
            continue
        assert dur is not None and ramp is not None and pause is not None
        assert ttnb is not None and mr is not None and xr is not None
        if dur <= 0.0 or ramp < 0.0 or pause <= 0.0 or mr <= 0.0 or xr <= 0.0:
            skipped_missing += 1
            continue
        post_ramp = dur - ramp
        if post_ramp < 0.0:
            skipped_missing += 1
            continue
        next_search = (ttnb - dur - pause) if start_to_start else (ttnb - pause)
        if next_search <= 0.0:
            skipped_nonpos_search += 1
            continue

        nxt = idx_map.get((r["dive_id"], int(r["buzz_order_in_dive"]) + 1))
        dur_next = pf(nxt["buzz_duration_s"]) if nxt is not None else None
        if dur_next is None or dur_next <= 0.0:
            skipped_no_next += 1

        dep = pf(r["depth_mean_m"])
        has_kin = (r["has_kinematics"] == "True") and (dep is not None)
        path_m = pf(r["path_to_next_buzz_m"])
        spd = pf(r["speed_3d_mps"])
        vspd = pf(r["vertical_speed_mps"])
        rspd = pf(r["roll_speed_radps"])

        has_path = has_kin and (path_m is not None) and (path_m > 0.0)
        rows.append(
            {
                "unit_id": r["unit_id"],
                "dive_id": r["dive_id"],
                "order": int(r["buzz_order_in_dive"]),
                "has_kin": has_kin,
                "has_path": has_path,
                "ramp_s": ramp,
                "post_ramp_s": post_ramp,
                "dur_s": dur,
                "log1p_ramp": math.log1p(ramp),
                "log1p_post_ramp": math.log1p(post_ramp),
                "log_dur_k": math.log(dur),
                "log_dur_next": math.log(dur_next) if (dur_next is not None and dur_next > 0.0) else None,
                "log_mrate": math.log(mr),
                "log_xrate": math.log(xr),
                "depth_mean_m": dep,
                "speed_3d_mps": spd,
                "vertical_speed_mps": vspd,
                "roll_speed_radps": rspd,
                "pause_s": pause,
                "next_search_s": next_search,
                "ttnb_s": ttnb,
                "log_pause": math.log(pause),
                "log_next_search": math.log(next_search),
                "log_ttnb": math.log(ttnb),
                "path_m": path_m if has_path else None,
                "log_path": math.log(path_m) if has_path else None,
                "log_implied_speed": math.log(path_m / next_search) if has_path else None,
            }
        )

    co_rows = [x for x in rows if x["log_dur_next"] is not None]
    if co_rows:
        lk = np.array([x["log_dur_k"] for x in co_rows], dtype=np.float64)
        ln = np.array([x["log_dur_next"] for x in co_rows], dtype=np.float64)
        mk, sk = float(np.mean(lk)), float(np.std(lk))
        mn, sn = float(np.mean(ln)), float(np.std(ln))
        for x in co_rows:
            x["z_log_dur_k"] = (x["log_dur_k"] - mk) / sk if sk > 0.0 else 0.0
            x["z_log_dur_next"] = (x["log_dur_next"] - mn) / sn if sn > 0.0 else 0.0

    counts = {
        "raw_rows": len(raw_rows),
        "skipped_missing": skipped_missing,
        "skipped_nonpos_search": skipped_nonpos_search,
        "skipped_no_next": skipped_no_next,
        "ok_all": len(rows),
        "ok_all_units": len({x["unit_id"] for x in rows}),
        "ok_all_dives": len({x["dive_id"] for x in rows}),
        "ok_kin": sum(1 for x in rows if x["has_kin"]),
        "ok_kin_units": len({x["unit_id"] for x in rows if x["has_kin"]}),
        "ok_kin_dives": len({x["dive_id"] for x in rows if x["has_kin"]}),
        "ok_path": sum(1 for x in rows if x["has_path"]),
        "ok_path_units": len({x["unit_id"] for x in rows if x["has_path"]}),
        "ok_path_dives": len({x["dive_id"] for x in rows if x["has_path"]}),
        "ok_co": len(co_rows),
    }
    return rows, counts


def fit_wls(
    X: np.ndarray,
    y: np.ndarray,
    w: np.ndarray,
    groups: np.ndarray | None = None,
) -> np.ndarray | None:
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
    fe_mode: str = "dive",
    weight_mode: str = "unit_eq",
    boot_draws: int = BOOT_DRAWS,
    seed: int = UNIT_SEED,
) -> dict[str, Any]:
    """fe_mode in {'none', 'unit', 'dive'}; weight_mode in {'unit_eq', 'dive_eq', 'unweighted'}."""
    n = len(rows)
    unit_vals = sorted({r["unit_id"] for r in rows})
    dive_vals = sorted({r["dive_id"] for r in rows})
    unit_map = {u: i for i, u in enumerate(unit_vals)}
    dive_map = {d: i for i, d in enumerate(dive_vals)}
    u_arr = np.array([unit_map[r["unit_id"]] for r in rows], dtype=np.int64)
    d_arr = np.array([dive_map[r["dive_id"]] for r in rows], dtype=np.int64)
    n_units = len(unit_vals)
    n_dives = len(dive_vals)

    if weight_mode == "unit_eq":
        uc = {u: sum(1 for r in rows if r["unit_id"] == u) for u in unit_vals}
        w = np.array([1.0 / uc[r["unit_id"]] for r in rows], dtype=np.float64)
    elif weight_mode == "dive_eq":
        dc = {d: sum(1 for r in rows if r["dive_id"] == d) for d in dive_vals}
        w = np.array([1.0 / dc[r["dive_id"]] for r in rows], dtype=np.float64)
    else:
        w = np.ones(n, dtype=np.float64)

    X = np.array([[float(r[c]) for c in x_cols] for r in rows], dtype=np.float64)
    y = np.array([float(r[y_col]) for r in rows], dtype=np.float64)
    g_fit = None if fe_mode == "none" else (u_arr if fe_mode == "unit" else d_arr)

    point = fit_wls(X, y, w, groups=g_fit)
    if point is None:
        return {"n": n, "n_units": n_units, "n_dives": n_dives, "ok": False}

    if g_fit is None:
        wmean = float(np.sum(w * y) / np.sum(w))
        intercept = float(np.sum(w * (y - X @ point)) / np.sum(w))
        resid = y - (intercept + X @ point)
        sst = float(np.sum(w * (y - wmean) ** 2))
        sse = float(np.sum(w * resid ** 2))
        r2 = 1.0 - sse / sst if sst > 0.0 else float("nan")
    else:
        Xc = X.copy()
        yc = y.copy()
        for g in np.unique(g_fit):
            idx = g_fit == g
            wg = w[idx]
            ws = float(np.sum(wg))
            Xc[idx] -= np.sum(Xc[idx] * wg[:, None], axis=0) / ws
            yc[idx] -= float(np.sum(yc[idx] * wg)) / ws
        resid = yc - Xc @ point
        sst = float(np.sum(w * yc ** 2))
        sse = float(np.sum(w * resid ** 2))
        r2 = 1.0 - sse / sst if sst > 0.0 else float("nan")

    unit_idx = {ui: np.flatnonzero(u_arr == ui) for ui in range(n_units)}
    rng = np.random.default_rng(seed)
    draws: list[np.ndarray] = []
    if boot_draws > 0 and n_units >= 2:
        for _ in range(boot_draws):
            sampled = rng.choice(n_units, size=n_units, replace=True)
            idx_list = [unit_idx[int(u)] for u in sampled]
            sel = np.concatenate(idx_list)
            g_syn = None
            if fe_mode == "unit":
                g_syn = np.concatenate([np.full(ix.size, k, dtype=np.int64) for k, ix in enumerate(idx_list)])
            elif fe_mode == "dive":
                # Distinct FE group per (draw_copy, dive_id)
                g_syn = np.concatenate([k * n_dives + d_arr[ix] for k, ix in enumerate(idx_list)])
            b = fit_wls(X[sel], y[sel], w[sel], groups=g_syn)
            if b is not None and np.all(np.isfinite(b)):
                draws.append(b)

    louo_list: list[np.ndarray] = []
    if n_units >= 2:
        for u_drop in range(n_units):
            keep = u_arr != u_drop
            if int(np.sum(keep)) <= len(x_cols) + 1:
                continue
            gk = None if g_fit is None else g_fit[keep]
            b = fit_wls(X[keep], y[keep], w[keep], groups=gk)
            if b is not None and np.all(np.isfinite(b)):
                louo_list.append(b)

    arr_b = np.vstack(draws) if draws else None
    arr_l = np.vstack(louo_list) if louo_list else None

    coefs: dict[str, Any] = {}
    for j, c in enumerate(x_cols):
        entry: dict[str, Any] = {"beta": float(point[j])}
        if arr_b is not None:
            entry["ci_lo"] = float(np.percentile(arr_b[:, j], 2.5))
            entry["ci_hi"] = float(np.percentile(arr_b[:, j], 97.5))
            entry["n_boot"] = int(arr_b.shape[0])
        if arr_l is not None:
            entry["louo_min"] = float(np.min(arr_l[:, j]))
            entry["louo_max"] = float(np.max(arr_l[:, j]))
            entry["n_louo"] = int(arr_l.shape[0])
        coefs[c] = entry

    return {
        "n": n,
        "n_units": n_units,
        "n_dives": n_dives,
        "fe_mode": fe_mode,
        "weight_mode": weight_mode,
        "r2": r2,
        "ok": True,
        "coefs": coefs,
    }


def compute_verdicts(
    co_pooled: dict[str, Any],
    co_dive_fe: dict[str, Any],
    kin_search_dive: dict[str, Any],
    kin_pause_dive: dict[str, Any],
) -> dict[str, str]:
    cp = co_pooled["coefs"]["z_log_dur_k"]
    cd = co_dive_fe["coefs"]["z_log_dur_k"]
    if cd["beta"] < cp["beta"] and cd["ci_hi"] < 0.0:
        c1 = "CARRYOVER_COLLAPSES_4FOR4"
    elif cd["beta"] < cp["beta"] and cd["beta"] < 0.0:
        c1 = "CARRYOVER_SHIFTS_NEG_CI_SPANS0"
    else:
        c1 = "CARRYOVER_PERSISTS_OR_MIXED"

    rs = kin_search_dive["coefs"]["log1p_ramp"]
    rp = kin_pause_dive["coefs"]["log1p_ramp"]
    rs_neg = rs["ci_hi"] < 0.0
    rp_pos = rp["ci_lo"] > 0.0
    if rs_neg and rp_pos:
        c2 = "RAMP_BOTH_MIXED"
    elif rs_neg and abs(rs["beta"]) > abs(rp["beta"]):
        c2 = "RAMP_DOMINICA_REPLICATED"
    elif rp_pos:
        c2 = "RAMP_NORWAY_LIKE"
    else:
        c2 = "RAMP_NULL"

    ds = kin_search_dive["coefs"]["depth_mean_m"]
    if ds["ci_hi"] < 0.0:
        c3 = "DEPTH_SHORTENS_4FOR4"
    elif ds["ci_lo"] > 0.0:
        c3 = "DEPTH_LENGTHENS"
    else:
        c3 = "DEPTH_NULL"

    return {
        "C1_carryover_collapse": c1,
        "C2_ramp_compartment": c2,
        "C3_depth_gradient": c3,
    }


def descriptives(rows: list[dict[str, Any]], keys: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k in keys:
        vals = np.array([float(r[k]) for r in rows if r.get(k) is not None], dtype=np.float64)
        out[k] = {
            "n": int(vals.size),
            "min": float(np.min(vals)),
            "p10": float(np.percentile(vals, 10)),
            "med": float(np.median(vals)),
            "p90": float(np.percentile(vals, 90)),
            "max": float(np.max(vals)),
        }
    return out


def run_analysis(csv_path: str, verify_hash: bool = True, boot_draws: int = BOOT_DRAWS) -> dict[str, Any]:
    digest = sha256_file(csv_path)
    if verify_hash:
        assert digest == SHA_CETI, f"ceti2024 sha mismatch: {digest}"

    with open(csv_path, encoding="utf-8") as fh:
        raw_rows = list(csv.DictReader(fh))

    rows_all, counts = build_rows(raw_rows, start_to_start=False)
    rows_co = [r for r in rows_all if r["log_dur_next"] is not None]
    rows_kin = [r for r in rows_all if r["has_kin"]]
    rows_kin_co = [r for r in rows_kin if r["log_dur_next"] is not None]
    rows_path = [r for r in rows_all if r["has_path"]]

    co_pooled = summarize_model(rows_co, CO_CTRL, "z_log_dur_next", fe_mode="none", boot_draws=boot_draws)
    co_unit = summarize_model(rows_co, CO_CTRL, "z_log_dur_next", fe_mode="unit", boot_draws=boot_draws)
    co_dive = summarize_model(rows_co, CO_CTRL, "z_log_dur_next", fe_mode="dive", boot_draws=boot_draws)

    kin_search_dive = summarize_model(rows_kin, X_KIN, "log_next_search", fe_mode="dive", boot_draws=boot_draws)
    kin_pause_dive = summarize_model(rows_kin, X_KIN, "log_pause", fe_mode="dive", boot_draws=boot_draws)
    kin_ttnb_dive = summarize_model(rows_kin, X_KIN, "log_ttnb", fe_mode="dive", boot_draws=boot_draws)

    verdicts = compute_verdicts(co_pooled, co_dive, kin_search_dive, kin_pause_dive)

    sens: dict[str, Any] = {
        "CARRYOVER_BIV_POOLED": summarize_model(rows_co, ["z_log_dur_k"], "z_log_dur_next", fe_mode="none", boot_draws=boot_draws),
        "CARRYOVER_BIV_UNIT_FE": summarize_model(rows_co, ["z_log_dur_k"], "z_log_dur_next", fe_mode="unit", boot_draws=boot_draws),
        "CARRYOVER_BIV_DIVE_FE": summarize_model(rows_co, ["z_log_dur_k"], "z_log_dur_next", fe_mode="dive", boot_draws=boot_draws),
        "CARRYOVER_KIN_POOLED": summarize_model(rows_kin_co, CO_CTRL + ["depth_mean_m"], "z_log_dur_next", fe_mode="none", boot_draws=boot_draws),
        "CARRYOVER_KIN_DIVE_FE": summarize_model(rows_kin_co, CO_CTRL + ["depth_mean_m"], "z_log_dur_next", fe_mode="dive", boot_draws=boot_draws),
        "UNIT_FE_search": summarize_model(rows_kin, X_KIN, "log_next_search", fe_mode="unit", boot_draws=boot_draws),
        "UNIT_FE_pause": summarize_model(rows_kin, X_KIN, "log_pause", fe_mode="unit", boot_draws=boot_draws),
        "S_UNWEIGHTED_search": summarize_model(rows_kin, X_KIN, "log_next_search", fe_mode="dive", weight_mode="unweighted", boot_draws=boot_draws),
        "S_UNWEIGHTED_pause": summarize_model(rows_kin, X_KIN, "log_pause", fe_mode="dive", weight_mode="unweighted", boot_draws=boot_draws),
        "S_DIVE_EQ_search": summarize_model(rows_kin, X_KIN, "log_next_search", fe_mode="dive", weight_mode="dive_eq", boot_draws=boot_draws),
        "S_DIVE_EQ_pause": summarize_model(rows_kin, X_KIN, "log_pause", fe_mode="dive", weight_mode="dive_eq", boot_draws=boot_draws),
        "S_MOVE_CTRL_search": summarize_model(rows_kin, X_KIN + ["speed_3d_mps", "vertical_speed_mps", "roll_speed_radps"], "log_next_search", fe_mode="dive", boot_draws=boot_draws),
        "S_MOVE_CTRL_pause": summarize_model(rows_kin, X_KIN + ["speed_3d_mps", "vertical_speed_mps", "roll_speed_radps"], "log_pause", fe_mode="dive", boot_draws=boot_draws),
        "S_ALL_NO_DEPTH_search": summarize_model(rows_all, X_NO_DEPTH, "log_next_search", fe_mode="dive", boot_draws=boot_draws),
        "S_ALL_NO_DEPTH_pause": summarize_model(rows_all, X_NO_DEPTH, "log_pause", fe_mode="dive", boot_draws=boot_draws),
    }

    rows_s2s, counts_s2s = build_rows(raw_rows, start_to_start=True)
    rows_s2s_kin = [r for r in rows_s2s if r["has_kin"]]
    sens["S_START_TO_START_search"] = summarize_model(rows_s2s_kin, X_KIN, "log_next_search", fe_mode="dive", boot_draws=boot_draws)
    sens["S_START_TO_START_pause"] = summarize_model(rows_s2s_kin, X_KIN, "log_pause", fe_mode="dive", boot_draws=boot_draws)

    path_decomp: dict[str, Any] = {
        "PATH_UNIT_FE_log_path": summarize_model(rows_path, X_KIN, "log_path", fe_mode="unit", boot_draws=boot_draws),
        "PATH_UNIT_FE_log_search": summarize_model(rows_path, X_KIN, "log_next_search", fe_mode="unit", boot_draws=boot_draws),
        "PATH_UNIT_FE_log_speed": summarize_model(rows_path, X_KIN, "log_implied_speed", fe_mode="unit", boot_draws=boot_draws),
        "PATH_DIVE_FE_log_path": summarize_model(rows_path, X_KIN, "log_path", fe_mode="dive", boot_draws=boot_draws),
        "PATH_DIVE_FE_log_search": summarize_model(rows_path, X_KIN, "log_next_search", fe_mode="dive", boot_draws=boot_draws),
        "PATH_DIVE_FE_log_speed": summarize_model(rows_path, X_KIN, "log_implied_speed", fe_mode="dive", boot_draws=boot_draws),
    }

    return {
        "meta": {
            "source_id": "S590Z",
            "cohort": "ceti2024_buzz_features.csv",
            "sha256": digest,
            "boot_draws": boot_draws,
            "unit_seed": UNIT_SEED,
        },
        "counts": counts,
        "counts_start_to_start": counts_s2s,
        "descriptives": descriptives(rows_all, ["ramp_s", "post_ramp_s", "dur_s", "pause_s", "next_search_s", "ttnb_s", "depth_mean_m", "path_m"]),
        "verdicts": verdicts,
        "primary": {
            "carryover_pooled": co_pooled,
            "carryover_unit_fe": co_unit,
            "carryover_dive_fe": co_dive,
            "kin_search_dive_fe": kin_search_dive,
            "kin_pause_dive_fe": kin_pause_dive,
            "kin_ttnb_dive_fe": kin_ttnb_dive,
        },
        "sensitivities": sens,
        "path_decomposition": path_decomp,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ceti-csv", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    res = run_analysis(args.ceti_csv, verify_hash=True, boot_draws=BOOT_DRAWS)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2)
        fh.write("\n")

    c = res["counts"]
    print(f"OK_ALL={c['ok_all']} ({c['ok_all_units']}u/{c['ok_all_dives']}d) OK_KIN={c['ok_kin']} ({c['ok_kin_units']}u/{c['ok_kin_dives']}d) OK_PATH={c['ok_path']} ({c['ok_path_units']}u/{c['ok_path_dives']}d)")
    print(f"VERDICTS: {res['verdicts']}")
    for k in ["carryover_pooled", "carryover_unit_fe", "carryover_dive_fe"]:
        b = res["primary"][k]["coefs"]["z_log_dur_k"]
        print(f"  {k:20s}: {b['beta']:+.4f} [{b['ci_lo']:+.4f}, {b['ci_hi']:+.4f}] LOUO [{b['louo_min']:+.4f}, {b['louo_max']:+.4f}]")
    for tgt in ["kin_search_dive_fe", "kin_pause_dive_fe"]:
        cs = res["primary"][tgt]["coefs"]
        for col in ["log1p_ramp", "log1p_post_ramp", "depth_mean_m"]:
            b = cs[col]
            print(f"  {tgt:18s} {col:16s}: {b['beta']:+.4f} [{b['ci_lo']:+.4f}, {b['ci_hi']:+.4f}] LOUO [{b['louo_min']:+.4f}, {b['louo_max']:+.4f}]")


if __name__ == "__main__":
    main()
