#!/usr/bin/env python3
"""Dominica (S590Z) cross-ocean test of Norway S101B ramp->pause and term->search asymmetry.

Reads ONLY buzz_events.csv from S590Z (SHA-256 verified). Never deanonymizes
deployment IDs (uses individual_id and dive_id only). Implements plan.md verbatim.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import os
from typing import Any

import numpy as np

EXPECTED_SHA256 = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
NA_TOKENS = {"", "NA", "NaN", "nan", "None", "Inf", "-Inf", "inf", "-inf"}
BOOT_DRAWS = 2000
SEED = 20261227

P_COLS = ["log1p_ramp", "log1p_plat", "log1p_term", "depth_m", "log_mrate", "log_xrate"]
NO_RATE_COLS = ["log1p_ramp", "log1p_plat", "log1p_term", "depth_m"]
KIN_COLS = P_COLS + ["speed_3d", "log1p_roll", "abs_prev_vv"]
R4_DUR_COLS = ["z_log_dur_k", "depth_m", "log_mrate", "log_xrate"]
R4_SUB_COLS = ["z_log1p_ramp_k", "z_log1p_plat_k", "z_log1p_term_k", "depth_m", "log_mrate", "log_xrate"]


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


def build_pairs(rows: list[dict[str, str]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    by_dive: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for r in rows:
        by_dive[r["dive_id"]].append(r)

    counts = {
        "raw_rows": len(rows),
        "n_individuals_raw": len({r["individual_id"] for r in rows}),
        "n_dives_raw": len(by_dive),
        "last_in_dive": 0,
        "na_or_nonpos": 0,
        "nonpos_search": 0,
        "eligible_pairs": 0,
    }
    pairs: list[dict[str, Any]] = []
    for dive_id in sorted(by_dive):
        rs = sorted(by_dive[dive_id], key=lambda r: float(r["buzz_start_s"]))
        counts["last_in_dive"] += 1
        for k in range(len(rs) - 1):
            a, b = rs[k], rs[k + 1]
            ramp = _pf(a.get("ramp_up_duration_s"))
            plat = _pf(a.get("plateau_duration_s"))
            term = _pf(a.get("terminal_duration_s"))
            dur = _pf(a.get("buzz_duration_s"))
            pause = _pf(a.get("post_buzz_pause_s"))
            t_end = _pf(a.get("buzz_end_s"))
            t_next = _pf(b.get("buzz_start_s"))
            dep = _pf(a.get("avg_depth_m"))
            mrate = _pf(a.get("median_click_rate_hz"))
            xrate = _pf(a.get("max_click_rate_hz"))
            if any(v is None for v in (ramp, plat, term, dur, pause, t_end, t_next, dep, mrate, xrate)):
                counts["na_or_nonpos"] += 1
                continue
            if ramp <= 0 or plat <= 0 or term <= 0 or dur <= 0 or pause <= 0 or mrate <= 0 or xrate <= 0:
                counts["na_or_nonpos"] += 1
                continue
            ttnb = t_next - t_end
            next_search = ttnb - pause
            if ttnb <= 0 or next_search <= 0:
                counts["nonpos_search"] += 1
                continue

            rn = _pf(b.get("ramp_up_duration_s"))
            pn = _pf(b.get("plateau_duration_s"))
            tn = _pf(b.get("terminal_duration_s"))
            dn = _pf(b.get("buzz_duration_s"))
            has_next = all(v is not None and v > 0 for v in (rn, pn, tn, dn))
            spd = _pf(a.get("avg_speed_3d_m_s"))
            roll = _pf(a.get("avg_roll_speed_deg_s"))
            pvv = _pf(a.get("pre_buzz_vertical_velocity_m_s"))

            counts["eligible_pairs"] += 1
            pairs.append({
                "ind": a["individual_id"],
                "dive_id": dive_id,
                "comeback": a.get("comeback_buzz", "").strip().lower() == "true",
                "ttnb": ttnb,
                "pause": pause,
                "next_search": next_search,
                "log_ttnb": math.log(ttnb),
                "log_pause": math.log(pause),
                "log_next_search": math.log(next_search),
                "log1p_ramp": math.log1p(ramp),
                "log1p_plat": math.log1p(plat),
                "log1p_term": math.log1p(term),
                "log_dur": math.log1p(dur),
                "depth_m": dep,
                "log_mrate": math.log(mrate),
                "log_xrate": math.log(xrate),
                "has_kin": (spd is not None and roll is not None and roll >= 0 and pvv is not None),
                "speed_3d": spd,
                "log1p_roll": math.log1p(roll) if (roll is not None and roll >= 0) else None,
                "abs_prev_vv": abs(pvv) if pvv is not None else None,
                "has_next": has_next,
                "log_dur_n": math.log1p(dn) if has_next else None,
                "log1p_ramp_n": math.log1p(rn) if has_next else None,
                "log1p_plat_n": math.log1p(pn) if has_next else None,
                "log1p_term_n": math.log1p(tn) if has_next else None,
            })

    counts["n_individuals_elig"] = len({p["ind"] for p in pairs})
    counts["n_dives_elig"] = len({p["dive_id"] for p in pairs})
    return pairs, counts


def _weights(records: list[dict[str, Any]], mode: str) -> np.ndarray:
    if mode == "unweighted":
        return np.ones(len(records), dtype=np.float64)
    key = "ind" if mode == "ind_eq" else "dive_id"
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
    seed: int = SEED,
) -> dict[str, Any]:
    w_all = _weights(records, weight_mode)
    by_fe: dict[str, list[int]] = collections.defaultdict(list)
    for i, r in enumerate(records):
        by_fe[r[fe_key]].append(i)

    X_raw = np.array([[float(r[c]) for c in x_cols] for r in records], dtype=np.float64)
    y_raw = np.array([float(r[y_col]) for r in records], dtype=np.float64)
    p = len(x_cols)

    G_ind: dict[str, np.ndarray] = collections.defaultdict(lambda: np.zeros((p, p), dtype=np.float64))
    h_ind: dict[str, np.ndarray] = collections.defaultdict(lambda: np.zeros(p, dtype=np.float64))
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
        ind = records[idx[0]]["ind"]
        G_ind[ind] += Xw.T @ Xw
        h_ind[ind] += Xw.T @ yw
        n_rows += len(idx)
        n_fe += 1

    inds = sorted(G_ind)
    if not inds:
        raise ValueError(f"No {fe_key} group with >= 2 rows.")
    G_tot = sum(G_ind[g] for g in inds)
    h_tot = sum(h_ind[g] for g in inds)
    beta = np.linalg.solve(G_tot, h_tot)

    out: dict[str, Any] = {
        "n_rows": n_rows,
        "n_fe_groups": n_fe,
        "n_inds": len(inds),
        "fe_key": fe_key,
        "weight_mode": weight_mode,
        "y": y_col,
        "x_cols": list(x_cols),
        "beta": {c: float(beta[j]) for j, c in enumerate(x_cols)},
    }

    if do_loio and len(inds) > 2:
        mat = np.vstack([np.linalg.solve(G_tot - G_ind[g], h_tot - h_ind[g]) for g in inds])
        out["loio_min"] = {c: float(mat[:, j].min()) for j, c in enumerate(x_cols)}
        out["loio_max"] = {c: float(mat[:, j].max()) for j, c in enumerate(x_cols)}

    if do_bootstrap and len(inds) >= 2:
        Gs = np.stack([G_ind[g] for g in inds], axis=0)
        hs = np.stack([h_ind[g] for g in inds], axis=0)
        n_g = len(inds)
        rng = np.random.default_rng(seed)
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
        out["ind_ci95"] = {
            c: [float(np.percentile(mat[:, j], 2.5)), float(np.percentile(mat[:, j], 97.5))]
            for j, c in enumerate(x_cols)
        }
        out["boot_valid"] = valid

    return out


def prepare_r4_sample(pairs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cand = [p for p in pairs if p["has_next"]]
    dcnt = collections.Counter(p["dive_id"] for p in cand)
    sub = [dict(p) for p in cand if dcnt[p["dive_id"]] >= 2]
    for src, dst in (
        ("log_dur", "z_log_dur_k"), ("log_dur_n", "z_log_dur_n"),
        ("log1p_ramp", "z_log1p_ramp_k"), ("log1p_ramp_n", "z_log1p_ramp_n"),
        ("log1p_plat", "z_log1p_plat_k"), ("log1p_plat_n", "z_log1p_plat_n"),
        ("log1p_term", "z_log1p_term_k"), ("log1p_term_n", "z_log1p_term_n"),
    ):
        arr = np.array([r[src] for r in sub], dtype=np.float64)
        mu, sd = float(arr.mean()), float(arr.std(ddof=0))
        for r, v in zip(sub, arr):
            r[dst] = float((v - mu) / sd)
    return sub


def compute_verdicts(
    srch_ind: dict[str, Any],
    srch_dive: dict[str, Any],
    pause_ind: dict[str, Any],
    pause_dive: dict[str, Any],
    r4_ind: dict[str, Any],
    r4_dive: dict[str, Any],
) -> dict[str, str]:
    c1i = srch_ind["ind_ci95"]["log1p_term"]
    c1d = srch_dive["ind_ci95"]["log1p_term"]
    if c1i[1] < 0.0 and c1d[1] < 0.0 and srch_dive["loio_max"]["log1p_term"] < 0.0:
        v1 = "TERM_SHORTENS_SEARCH_REPLICATED"
    elif c1i[1] < 0.0:
        v1 = "TERM_SHORTENS_SEARCH_IND_ONLY"
    else:
        v1 = "TERM_SEARCH_NULL_OR_REVERSED"

    c2i = pause_ind["ind_ci95"]["log1p_ramp"]
    c2d = pause_dive["ind_ci95"]["log1p_ramp"]
    if c2i[0] > 0.0 and c2d[0] > 0.0 and pause_dive["loio_min"]["log1p_ramp"] > 0.0:
        v2 = "RAMP_EXTENDS_PAUSE_REPLICATED"
    elif c2i[0] > 0.0:
        v2 = "RAMP_EXTENDS_PAUSE_IND_ONLY"
    else:
        v2 = "RAMP_PAUSE_NULL_OR_REVERSED"

    cp = srch_dive["ind_ci95"]["log1p_plat"]
    ct = srch_dive["ind_ci95"]["log1p_term"]
    if cp[0] > 0.0 and ct[1] < 0.0:
        v3 = "PLAT_EXTENDS_TERM_SHORTENS"
    elif ct[1] < 0.0 and (cp[0] <= 0.0 <= cp[1]):
        v3 = "TERM_ONLY_SHORTENS_SEARCH"
    else:
        v3 = "SEARCH_PHASES_MIXED"

    b4i = r4_ind["beta"]["z_log_dur_k"]
    c4i = r4_ind["ind_ci95"]["z_log_dur_k"]
    c4d = r4_dive["ind_ci95"]["z_log_dur_k"]
    if b4i > 0.0 and c4d[1] < 0.0:
        v4 = "TRUE_DIVE_FE_REVERSAL"
    elif c4i[0] > 0.0 and (c4d[0] <= 0.0 <= c4d[1]):
        v4 = "TRUE_DIVE_FE_VANISHES"
    elif c4d[0] > 0.0 and r4_dive["loio_min"]["z_log_dur_k"] > 0.0:
        v4 = "TRUE_DIVE_FE_SURVIVES"
    else:
        v4 = "TRUE_DIVE_FE_NULL"

    return {"R1": v1, "R2": v2, "R3": v3, "R4": v4}


def run_analysis(csv_path: str, verify_hash: bool = True) -> dict[str, Any]:
    digest = sha256_file(csv_path)
    if verify_hash and digest != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}")
    with open(csv_path, encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    pairs, counts = build_pairs(rows)

    srch_ind = fit_fe_ols(pairs, P_COLS, "log_next_search", "ind", "ind_eq")
    srch_dive = fit_fe_ols(pairs, P_COLS, "log_next_search", "dive_id", "ind_eq")
    pause_ind = fit_fe_ols(pairs, P_COLS, "log_pause", "ind", "ind_eq")
    pause_dive = fit_fe_ols(pairs, P_COLS, "log_pause", "dive_id", "ind_eq")
    ttnb_ind = fit_fe_ols(pairs, P_COLS, "log_ttnb", "ind", "ind_eq")
    ttnb_dive = fit_fe_ols(pairs, P_COLS, "log_ttnb", "dive_id", "ind_eq")

    r4_recs = prepare_r4_sample(pairs)
    r4_dur_ind = fit_fe_ols(r4_recs, R4_DUR_COLS, "z_log_dur_n", "ind", "ind_eq")
    r4_dur_dive = fit_fe_ols(r4_recs, R4_DUR_COLS, "z_log_dur_n", "dive_id", "ind_eq")
    r4_sub_ind = {y: fit_fe_ols(r4_recs, R4_SUB_COLS, y, "ind", "ind_eq") for y in ("z_log1p_ramp_n", "z_log1p_plat_n", "z_log1p_term_n")}
    r4_sub_dive = {y: fit_fe_ols(r4_recs, R4_SUB_COLS, y, "dive_id", "ind_eq") for y in ("z_log1p_ramp_n", "z_log1p_plat_n", "z_log1p_term_n")}

    verdicts = compute_verdicts(srch_ind, srch_dive, pause_ind, pause_dive, r4_dur_ind, r4_dur_dive)

    no_comb = [p for p in pairs if not p["comeback"]]
    cap_600 = [p for p in pairs if p["ttnb"] <= 600.0]
    kin_recs = [p for p in pairs if p["has_kin"]]

    sensitivities = {
        "S_NO_COMB": {
            "srch_dive": fit_fe_ols(no_comb, P_COLS, "log_next_search", "dive_id", "ind_eq", do_loio=False),
            "pause_dive": fit_fe_ols(no_comb, P_COLS, "log_pause", "dive_id", "ind_eq", do_loio=False),
        },
        "S_CAP_600": {
            "srch_dive": fit_fe_ols(cap_600, P_COLS, "log_next_search", "dive_id", "ind_eq", do_loio=False),
            "pause_dive": fit_fe_ols(cap_600, P_COLS, "log_pause", "dive_id", "ind_eq", do_loio=False),
        },
        "S_KIN_FULL": {
            "srch_ind": fit_fe_ols(kin_recs, KIN_COLS, "log_next_search", "ind", "ind_eq", do_loio=False),
            "srch_dive": fit_fe_ols(kin_recs, KIN_COLS, "log_next_search", "dive_id", "ind_eq", do_loio=False),
            "pause_dive": fit_fe_ols(kin_recs, KIN_COLS, "log_pause", "dive_id", "ind_eq", do_loio=False),
        },
        "S_NO_RATES": {
            "srch_dive": fit_fe_ols(pairs, NO_RATE_COLS, "log_next_search", "dive_id", "ind_eq", do_loio=False),
            "pause_dive": fit_fe_ols(pairs, NO_RATE_COLS, "log_pause", "dive_id", "ind_eq", do_loio=False),
        },
        "S_UNWEIGHTED": {
            "srch_dive": fit_fe_ols(pairs, P_COLS, "log_next_search", "dive_id", "unweighted", do_loio=False),
            "pause_dive": fit_fe_ols(pairs, P_COLS, "log_pause", "dive_id", "unweighted", do_loio=False),
            "r4_dur_ind": fit_fe_ols(r4_recs, R4_DUR_COLS, "z_log_dur_n", "ind", "unweighted", do_loio=False),
            "r4_dur_dive": fit_fe_ols(r4_recs, R4_DUR_COLS, "z_log_dur_n", "dive_id", "unweighted", do_loio=False),
        },
        "S_DIVE_EQ": {
            "srch_dive": fit_fe_ols(pairs, P_COLS, "log_next_search", "dive_id", "dive_eq", do_loio=False),
            "pause_dive": fit_fe_ols(pairs, P_COLS, "log_pause", "dive_id", "dive_eq", do_loio=False),
            "r4_dur_ind": fit_fe_ols(r4_recs, R4_DUR_COLS, "z_log_dur_n", "ind", "dive_eq", do_loio=False),
            "r4_dur_dive": fit_fe_ols(r4_recs, R4_DUR_COLS, "z_log_dur_n", "dive_id", "dive_eq", do_loio=False),
        },
    }

    return {
        "source_sha256": digest,
        "counts": counts,
        "verdicts": verdicts,
        "primary": {
            "search_ind": srch_ind,
            "search_dive": srch_dive,
            "pause_ind": pause_ind,
            "pause_dive": pause_dive,
            "ttnb_ind": ttnb_ind,
            "ttnb_dive": ttnb_dive,
            "r4_dur_ind": r4_dur_ind,
            "r4_dur_dive": r4_dur_dive,
            "r4_sub_ind": r4_sub_ind,
            "r4_sub_dive": r4_sub_dive,
        },
        "sensitivities": sensitivities,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv-path", default=os.environ.get("S590Z_BUZZ_CSV", ""))
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()
    if not args.csv_path:
        raise SystemExit("Provide --csv-path or S590Z_BUZZ_CSV.")
    res = run_analysis(args.csv_path, verify_hash=True)
    text = json.dumps(res, indent=2)
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
