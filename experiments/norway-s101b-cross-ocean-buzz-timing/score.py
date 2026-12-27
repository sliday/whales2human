#!/usr/bin/env python3
"""Cross-ocean test of Dominica (S590Z) buzz-timing laws in Norway (S101B).

Reads ONLY IsojunnoMiller_2018_btab.csv from S101B Data_Sheet_1.ZIP
(SHA-256 verified). Never loads IsojunnoMiller_2018_data.Rd.
Implements the pre-registered analysis in plan.md verbatim.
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
NA_TOKENS = {"", "NA", "NaN", "nan", "Inf", "-Inf", "inf", "-inf"}
MAX_TTNB_S = 600.0
BOOT_DRAWS = 2000
DEP_SEED = 20261227
DAY_SEED = 20261228

P1_COLS = [
    "depth_m",
    "log_dur",
    "log_rmax",
    "log_repc",
    "log_odba",
    "abs_vs",
    "log_pv",
    "log_hv",
]
P3_COLS = [
    "log_ttnb",
    "log_dur",
    "log_rmax",
    "log_repc",
    "depth_m",
    "log_odba",
    "abs_vs",
    "log_pv",
    "log_hv",
]
P4_X_COLS = [
    "z_log_dur_k",
    "z_log_rmax_k",
    "z_log_repc_k",
    "depth_m",
    "log_odba",
    "abs_vs",
    "log_pv",
    "log_hv",
]
S9_COLS = [
    "duration",
    "depth_m",
    "log_rmax",
    "log_repc",
    "log_odba",
    "abs_vs",
    "log_pv",
    "log_hv",
]


def _parse_float(value: str | None) -> float | None:
    if value is None or value in NA_TOKENS:
        return None
    try:
        out = float(value)
    except ValueError:
        return None
    if not math.isfinite(out):
        return None
    return out


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_btab_rows(zip_path: str, verify_hash: bool = True) -> tuple[list[dict[str, str]], str]:
    digest = sha256_file(zip_path)
    if verify_hash and digest != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}")
    with zipfile.ZipFile(zip_path, "r") as zf:
        raw = zf.read(BTAB_MEMBER).decode("utf-8-sig")
    rows = [
        r for r in csv.DictReader(io.StringIO(raw))
        if _parse_float(r.get("sfromtot")) is not None
    ]
    return rows, digest


def build_pairs(rows: list[dict[str, str]], max_ttnb: float | None = MAX_TTNB_S) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    by_ind: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for r in rows:
        by_ind[r["ind"]].append(r)

    counts = {
        "valid_buzz_rows": len(rows),
        "n_deployments_raw": len(by_ind),
        "n_days_raw": len({k[:8] for k in by_ind}),
        "unsorted_deployments": 0,
        "last_buzz": 0,
        "na_or_nonfin": 0,
        "nonpos_domain": 0,
        "nonpos_ibi": 0,
        "gt_cap": 0,
        "eligible_pairs": 0,
    }
    identity_diffs: list[float] = []
    pairs: list[dict[str, Any]] = []

    for ind in sorted(by_ind):
        rs = by_ind[ind]
        sfts = [float(r["sfromtot"]) for r in rs]
        if sfts != sorted(sfts):
            counts["unsorted_deployments"] += 1
            rs = sorted(rs, key=lambda r: float(r["sfromtot"]))

        counts["last_buzz"] += 1
        for k in range(len(rs) - 1):
            cur = rs[k]
            nxt = rs[k + 1]

            s_k = _parse_float(cur.get("sfromtot"))
            s_n = _parse_float(nxt.get("sfromtot"))
            dur_k = _parse_float(cur.get("duration"))
            pause_k = _parse_float(cur.get("pausedurl"))
            ibi_n = _parse_float(nxt.get("IBI"))
            dep_k = _parse_float(cur.get("depth_mean"))
            dep_n = _parse_float(nxt.get("depth_mean"))
            odba_k = _parse_float(cur.get("odba_rms"))
            vs_k = _parse_float(cur.get("vspeed_mean"))
            pv_k = _parse_float(cur.get("pitch_var"))
            hv_k = _parse_float(cur.get("head_var"))
            rmax_k = _parse_float(cur.get("rMax"))
            repc_k = _parse_float(cur.get("repChange"))

            if (
                ibi_n is not None
                and pause_k is not None
                and s_k is not None
                and s_n is not None
                and dur_k is not None
            ):
                expected_ibi = s_n - (s_k + dur_k + pause_k)
                identity_diffs.append(abs(ibi_n - expected_ibi))

            required = (
                s_k, s_n, dur_k, pause_k, ibi_n, dep_k, dep_n,
                odba_k, vs_k, pv_k, hv_k, rmax_k, repc_k,
            )
            if any(v is None for v in required):
                counts["na_or_nonfin"] += 1
                continue

            if (
                dur_k <= 0.0
                or pause_k < 0.0
                or odba_k <= 0.0
                or pv_k < 0.0
                or hv_k < 0.0
                or rmax_k < 0.0
                or repc_k < 0.0
            ):
                counts["nonpos_domain"] += 1
                continue

            if ibi_n <= 0.0:
                counts["nonpos_ibi"] += 1
                continue

            ttnb = pause_k + ibi_n
            if ttnb <= 0.0:
                counts["nonpos_ibi"] += 1
                continue
            if max_ttnb is not None and ttnb > max_ttnb:
                counts["gt_cap"] += 1
                continue

            dur_n = _parse_float(nxt.get("duration"))
            rmax_n = _parse_float(nxt.get("rMax"))
            repc_n = _parse_float(nxt.get("repChange"))
            ppeak_k = _parse_float(cur.get("ppeak_max"))
            prev_ibi_k = _parse_float(cur.get("IBI"))

            counts["eligible_pairs"] += 1
            pairs.append({
                "ind": ind,
                "day": ind[:8],
                "filt": cur.get("filtBool1", "").strip().upper() == "TRUE",
                "buzztype": (cur.get("buzztype") or "NA").strip() or "NA",
                "duration": dur_k,
                "pausedurl": pause_k,
                "next_ibi": ibi_n,
                "ttnb": ttnb,
                "prev_ibi": prev_ibi_k if (prev_ibi_k is not None and prev_ibi_k > 0.0) else None,
                "ppeak_max": ppeak_k,
                "log_ttnb": math.log(ttnb),
                "log_next_ibi": math.log(ibi_n),
                "log_pause01": math.log(pause_k + 0.1),
                "log_pause_pos": math.log(pause_k) if pause_k > 0.0 else None,
                "log_dur": math.log1p(dur_k),
                "log_rmax": math.log1p(rmax_k),
                "log_repc": math.log1p(repc_k),
                "depth_m": dep_k,
                "log_odba": math.log(odba_k),
                "abs_vs": abs(vs_k),
                "log_pv": math.log(pv_k + 1e-4),
                "log_hv": math.log(hv_k + 1e-4),
                "log_djump": math.log1p(abs(dep_n - dep_k)),
                "log_dur_n": math.log1p(dur_n) if (dur_n is not None and dur_n > 0.0) else None,
                "log_rmax_n": math.log1p(rmax_n) if (rmax_n is not None and rmax_n >= 0.0) else None,
                "log_repc_n": math.log1p(repc_n) if (repc_n is not None and repc_n >= 0.0) else None,
            })

    identity_diffs.sort()
    id_stats = {
        "n_checked": len(identity_diffs),
        "med_abs_diff": identity_diffs[len(identity_diffs) // 2] if identity_diffs else None,
        "max_abs_diff": identity_diffs[-1] if identity_diffs else None,
    }
    counts["identity"] = id_stats
    counts["n_deployments_elig"] = len({p["ind"] for p in pairs})
    counts["n_days_elig"] = len({p["day"] for p in pairs})
    return pairs, counts


def _cluster_weights(records: list[dict[str, Any]], mode: str) -> np.ndarray:
    n = len(records)
    if mode == "unweighted":
        return np.ones(n, dtype=np.float64)
    key = "ind" if mode == "ind_eq" else "day"
    cnt = collections.Counter(r[key] for r in records)
    return np.array([1.0 / cnt[r[key]] for r in records], dtype=np.float64)


def _fe_components(
    records: list[dict[str, Any]],
    x_cols: list[str],
    y_col: str,
    weight_mode: str = "ind_eq",
) -> tuple[list[str], dict[str, np.ndarray], dict[str, np.ndarray], dict[str, int]]:
    w_all = _cluster_weights(records, weight_mode)
    by_ind: dict[str, list[int]] = collections.defaultdict(list)
    for i, r in enumerate(records):
        by_ind[r["ind"]].append(i)

    X_raw = np.array([[float(r[c]) for c in x_cols] for r in records], dtype=np.float64)
    y_raw = np.array([float(r[y_col]) for r in records], dtype=np.float64)

    p = len(x_cols)
    inds: list[str] = []
    G_map: dict[str, np.ndarray] = {}
    h_map: dict[str, np.ndarray] = {}
    n_map: dict[str, int] = {}

    for ind in sorted(by_ind):
        idx = by_ind[ind]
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
        inds.append(ind)
        G_map[ind] = Xw.T @ Xw
        h_map[ind] = Xw.T @ yw
        n_map[ind] = len(idx)

    if not inds:
        raise ValueError("No deployment with >= 2 rows available for FE estimation.")
    return inds, G_map, h_map, n_map


def fit_fe_ols(
    records: list[dict[str, Any]],
    x_cols: list[str],
    y_col: str,
    weight_mode: str = "ind_eq",
    do_bootstrap: bool = True,
    do_loio: bool = True,
    dep_seed: int = DEP_SEED,
    day_seed: int = DAY_SEED,
) -> dict[str, Any]:
    inds, G_map, h_map, n_map = _fe_components(records, x_cols, y_col, weight_mode)
    G_tot = sum(G_map[g] for g in inds)
    h_tot = sum(h_map[g] for g in inds)
    beta = np.linalg.solve(G_tot, h_tot)

    out: dict[str, Any] = {
        "n_rows": int(sum(n_map.values())),
        "n_deps": len(inds),
        "n_days": len({g[:8] for g in inds}),
        "weight_mode": weight_mode,
        "y": y_col,
        "x_cols": list(x_cols),
        "beta": {c: float(beta[j]) for j, c in enumerate(x_cols)},
    }

    if do_loio and len(inds) > 2:
        loio_betas = []
        for g in inds:
            try:
                b = np.linalg.solve(G_tot - G_map[g], h_tot - h_map[g])
                loio_betas.append(b)
            except np.linalg.LinAlgError:
                continue
        arr = np.vstack(loio_betas)
        out["loio_min"] = {c: float(arr[:, j].min()) for j, c in enumerate(x_cols)}
        out["loio_max"] = {c: float(arr[:, j].max()) for j, c in enumerate(x_cols)}

    if do_bootstrap and len(inds) >= 2:
        rng_dep = np.random.default_rng(dep_seed)
        G_stack = np.stack([G_map[g] for g in inds], axis=0)
        h_stack = np.stack([h_map[g] for g in inds], axis=0)
        n_g = len(inds)
        draws = np.empty((BOOT_DRAWS, len(x_cols)), dtype=np.float64)
        valid_draws = 0
        for _ in range(BOOT_DRAWS):
            pick = rng_dep.integers(0, n_g, size=n_g)
            mult = np.bincount(pick, minlength=n_g).astype(np.float64)
            Gb = np.tensordot(mult, G_stack, axes=(0, 0))
            hb = np.tensordot(mult, h_stack, axes=(0, 0))
            try:
                draws[valid_draws] = np.linalg.solve(Gb, hb)
                valid_draws += 1
            except np.linalg.LinAlgError:
                continue
        arr = draws[:valid_draws]
        out["dep_ci95"] = {
            c: [float(np.percentile(arr[:, j], 2.5)), float(np.percentile(arr[:, j], 97.5))]
            for j, c in enumerate(x_cols)
        }
        out["dep_boot_valid"] = valid_draws

        days = sorted({g[:8] for g in inds})
        G_day = []
        h_day = []
        for d in days:
            members = [g for g in inds if g[:8] == d]
            G_day.append(sum(G_map[g] for g in members))
            h_day.append(sum(h_map[g] for g in members))
        Gd_stack = np.stack(G_day, axis=0)
        hd_stack = np.stack(h_day, axis=0)
        n_d = len(days)
        rng_day = np.random.default_rng(day_seed)
        ddraws = np.empty((BOOT_DRAWS, len(x_cols)), dtype=np.float64)
        dvalid = 0
        for _ in range(BOOT_DRAWS):
            pick = rng_day.integers(0, n_d, size=n_d)
            mult = np.bincount(pick, minlength=n_d).astype(np.float64)
            Gb = np.tensordot(mult, Gd_stack, axes=(0, 0))
            hb = np.tensordot(mult, hd_stack, axes=(0, 0))
            try:
                ddraws[dvalid] = np.linalg.solve(Gb, hb)
                dvalid += 1
            except np.linalg.LinAlgError:
                continue
        darr = ddraws[:dvalid]
        out["day_ci95"] = {
            c: [float(np.percentile(darr[:, j], 2.5)), float(np.percentile(darr[:, j], 97.5))]
            for j, c in enumerate(x_cols)
        }
        out["day_boot_valid"] = dvalid

    return out


def prepare_p4_records(pairs: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    sub = [
        dict(p) for p in pairs
        if p["log_dur_n"] is not None and p["log_rmax_n"] is not None and p["log_repc_n"] is not None
    ]
    n_excluded = len(pairs) - len(sub)
    for src, dst in (
        ("log_dur", "z_log_dur_k"),
        ("log_rmax", "z_log_rmax_k"),
        ("log_repc", "z_log_repc_k"),
        ("log_dur_n", "z_log_dur_n"),
        ("log_rmax_n", "z_log_rmax_n"),
        ("log_repc_n", "z_log_repc_n"),
    ):
        vals = np.array([r[src] for r in sub], dtype=np.float64)
        mu = float(np.mean(vals))
        sd = float(np.std(vals, ddof=0))
        if sd == 0.0:
            raise ValueError(f"Zero variance for {src} in P4 sample.")
        for r, v in zip(sub, vals):
            r[dst] = float((v - mu) / sd)
    return sub, n_excluded


def compute_verdicts(res_p1: dict[str, Any], res_p2: dict[str, Any], res_p3: dict[str, Any], res_p4: dict[str, Any]) -> dict[str, str]:
    b1 = res_p1["beta"]["depth_m"]
    c1 = res_p1["dep_ci95"]["depth_m"]
    if b1 < 0.0 and c1[1] < 0.0 and res_p1["loio_max"]["depth_m"] < 0.0:
        v1 = "DEPTH_SHORTENS_REPLICATED"
    elif b1 > 0.0 and c1[0] > 0.0:
        v1 = "DEPTH_LENGTHENS_REVERSED"
    else:
        v1 = "DEPTH_NULL_OR_MIXED"

    b2 = res_p2["beta"]["log_dur"]
    c2 = res_p2["dep_ci95"]["log_dur"]
    if b2 > 0.0 and c2[0] > 0.0 and res_p2["loio_min"]["log_dur"] > 0.0:
        v2 = "DURATION_EXTENDS_PAUSE"
    elif b2 < 0.0 and c2[1] < 0.0 and res_p2["loio_max"]["log_dur"] < 0.0:
        v2 = "DURATION_SHORTENS_PAUSE"
    else:
        v2 = "DURATION_PAUSE_NULL"

    bt = res_p3["beta"]["log_ttnb"]
    ct = res_p3["dep_ci95"]["log_ttnb"]
    bd = res_p3["beta"]["log_dur"]
    cd = res_p3["dep_ci95"]["log_dur"]
    cd_spans_zero = cd[0] <= 0.0 <= cd[1]
    if bt > 0.0 and ct[0] > 0.0 and abs(bt) > 2.0 * abs(bd) and (cd_spans_zero or abs(bd) < 0.15):
        v3 = "WAIT_DOMINATES_DEPTH_JUMP"
    elif not cd_spans_zero and abs(bd) >= 0.15:
        v3 = "DURATION_PREDICTS_DEPTH_JUMP"
    else:
        v3 = "DEPTH_JUMP_MIXED"

    b4 = res_p4["beta"]["z_log_dur_k"]
    c4 = res_p4["dep_ci95"]["z_log_dur_k"]
    if b4 > 0.0 and c4[0] > 0.0 and res_p4["loio_min"]["z_log_dur_k"] > 0.0:
        v4 = "CARRYOVER_SELF_POSITIVE"
    else:
        v4 = "CARRYOVER_NULL_OR_NEGATIVE"

    return {"P1": v1, "P2": v2, "P3": v3, "P4": v4}


def run_analysis(zip_path: str, verify_hash: bool = True) -> dict[str, Any]:
    rows, digest = load_btab_rows(zip_path, verify_hash=verify_hash)
    pairs, counts = build_pairs(rows, max_ttnb=MAX_TTNB_S)
    pairs_uncapped, counts_uncapped = build_pairs(rows, max_ttnb=None)

    p1_ttnb = fit_fe_ols(pairs, P1_COLS, "log_ttnb", "ind_eq")
    p1_ibi = fit_fe_ols(pairs, P1_COLS, "log_next_ibi", "ind_eq")
    p2_pause = fit_fe_ols(pairs, P1_COLS, "log_pause01", "ind_eq")
    p3_djump = fit_fe_ols(pairs, P3_COLS, "log_djump", "ind_eq")

    p4_recs, p4_excl = prepare_p4_records(pairs)
    p4_dur = fit_fe_ols(p4_recs, P4_X_COLS, "z_log_dur_n", "ind_eq")
    p4_rmax = fit_fe_ols(p4_recs, P4_X_COLS, "z_log_rmax_n", "ind_eq")
    p4_repc = fit_fe_ols(p4_recs, P4_X_COLS, "z_log_repc_n", "ind_eq")

    verdicts = compute_verdicts(p1_ttnb, p2_pause, p3_djump, p4_dur)

    # Pre-registered sensitivities
    s1_recs = [p for p in pairs if p["log_pause_pos"] is not None]
    s2_recs = [p for p in pairs if p["filt"]]
    s3_recs = [dict(p) for p in pairs if p["ppeak_max"] is not None]
    s5_recs = []
    for p in pairs:
        if p["prev_ibi"] is not None:
            cp = dict(p)
            cp["log_prev_ibi"] = math.log(p["prev_ibi"])
            s5_recs.append(cp)
    s9_recs = [p for p in pairs if p["pausedurl"] <= 60.0]

    sensitivities: dict[str, Any] = {
        "S1_PAUSE_POS": {
            "log_pause_pos": fit_fe_ols(s1_recs, P1_COLS, "log_pause_pos", "ind_eq"),
            "log_pause01": fit_fe_ols(s1_recs, P1_COLS, "log_pause01", "ind_eq"),
        },
        "S2_FILT_TRUE": {
            "log_ttnb": fit_fe_ols(s2_recs, P1_COLS, "log_ttnb", "ind_eq"),
            "log_pause01": fit_fe_ols(s2_recs, P1_COLS, "log_pause01", "ind_eq"),
            "log_djump": fit_fe_ols(s2_recs, P3_COLS, "log_djump", "ind_eq"),
        },
        "S3_PPEAK": {
            "log_ttnb": fit_fe_ols(s3_recs, P1_COLS + ["ppeak_max"], "log_ttnb", "ind_eq"),
            "log_pause01": fit_fe_ols(s3_recs, P1_COLS + ["ppeak_max"], "log_pause01", "ind_eq"),
        },
        "S4_UNCAPPED": {
            "counts": counts_uncapped,
            "log_ttnb": fit_fe_ols(pairs_uncapped, P1_COLS, "log_ttnb", "ind_eq"),
            "log_pause01": fit_fe_ols(pairs_uncapped, P1_COLS, "log_pause01", "ind_eq"),
            "log_djump": fit_fe_ols(pairs_uncapped, P3_COLS, "log_djump", "ind_eq"),
        },
        "S5_PREV_IBI": {
            "log_ttnb": fit_fe_ols(s5_recs, P1_COLS + ["log_prev_ibi"], "log_ttnb", "ind_eq"),
            "log_pause01": fit_fe_ols(s5_recs, P1_COLS + ["log_prev_ibi"], "log_pause01", "ind_eq"),
        },
        "S6_DAY_EQ": {
            "log_ttnb": fit_fe_ols(pairs, P1_COLS, "log_ttnb", "day_eq"),
            "log_pause01": fit_fe_ols(pairs, P1_COLS, "log_pause01", "day_eq"),
            "log_djump": fit_fe_ols(pairs, P3_COLS, "log_djump", "day_eq"),
            "p4_dur": fit_fe_ols(p4_recs, P4_X_COLS, "z_log_dur_n", "day_eq"),
        },
        "S7_UNWEIGHTED": {
            "log_ttnb": fit_fe_ols(pairs, P1_COLS, "log_ttnb", "unweighted"),
            "log_pause01": fit_fe_ols(pairs, P1_COLS, "log_pause01", "unweighted"),
            "log_djump": fit_fe_ols(pairs, P3_COLS, "log_djump", "unweighted"),
            "p4_dur": fit_fe_ols(p4_recs, P4_X_COLS, "z_log_dur_n", "unweighted"),
        },
        "S9_LINEAR_PAUSE": fit_fe_ols(s9_recs, S9_COLS, "pausedurl", "ind_eq"),
    }

    buzztype_strata: dict[str, Any] = {}
    for bt in ("shallow-sparse", "mid-active", "deep", "deep-descent", "NA"):
        sub = [p for p in pairs if p["buzztype"] == bt]
        if not sub:
            continue
        buzztype_strata[bt] = {
            "n_raw": len(sub),
            "log_ttnb": fit_fe_ols(sub, P1_COLS, "log_ttnb", "ind_eq", do_loio=False),
            "log_pause01": fit_fe_ols(sub, P1_COLS, "log_pause01", "ind_eq", do_loio=False),
        }

    return {
        "source_sha256": digest,
        "member": BTAB_MEMBER,
        "counts": counts,
        "p4_excluded_next_na": p4_excl,
        "verdicts": verdicts,
        "primary": {
            "P1_log_ttnb": p1_ttnb,
            "P1_log_next_ibi": p1_ibi,
            "P2_log_pause01": p2_pause,
            "P3_log_djump": p3_djump,
            "P4_dur": p4_dur,
            "P4_rmax": p4_rmax,
            "P4_repc": p4_repc,
        },
        "sensitivities": sensitivities,
        "buzztype_strata": buzztype_strata,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--zip-path",
        default=os.environ.get("S101B_ZIP", ""),
        help="Path to S101B Data_Sheet_1.ZIP",
    )
    parser.add_argument("--out-json", default="", help="Optional output JSON path")
    args = parser.parse_args()
    if not args.zip_path:
        raise SystemExit("Provide --zip-path or set S101B_ZIP.")
    result = run_analysis(args.zip_path, verify_hash=True)
    text = json.dumps(result, indent=2)
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
