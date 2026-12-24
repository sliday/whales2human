"""Offline end-to-end rebuild, bouts verifier, corrected p_shift, and strictly causal rescore for T-1439.

Added after maintainer review of PR #1439. Leaves the frozen plan
(experiments/male-slow-clicks-plan.md), frozen primary scorer
(experiments/male_slow_clicks.py), frozen archive manifest, and frozen primary
rows (experiments/male-slow-clicks-rows.tsv) completely unchanged.

Default offline mode (~12 s, zero downloads, Python 3.11+ and NumPy):
  python3 -I experiments/male_slow_clicks_posthoc.py

Rebuilds every real/decoy slow-click bout (69 real, 19 decoy on holdout),
every frozen and post-hoc strictly causal cue/control/placebo row (16 pairs
from 14 distinct bouts), cross-checks them against the committed derived TSVs,
and computes both corrected like-for-like 999-shift p_shift pairs (0.310/0.383
frozen and 0.043/0.068 causal t_1 + 2.7 s; plus 0.071/0.087 at t_1 + 2.2 s)
directly from the committed experiments/male-slow-clicks-events.tsv and
experiments/male-slow-clicks-windows.tsv. Pass --skip-shifts for <1 s replay.

Optional --events "$EXT/events.json" --write-tables regenerates all derived
TSVs from raw extracted events.json.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import math
import statistics
from pathlib import Path
from typing import Any

import numpy as np

FEATURES = ("r_pre20", "r_pre10", "r_diff", "med_ici", "t_since_last", "log_snr_pre", "fL_pre")

# Prior-PR reused buoy-audio spans inside our 8 holdout windows:
# - 2023-12-28: PR #1030 analysed 2100..2580 s of the same buoy HDF5.
# - 2023-12-29: merged #68 used 480..600 s and PR #1030 analysed 1200..1680 s.
REUSED_AUDIO_SPANS: dict[str, list[tuple[float, float, str]]] = {
    "2023-12-28": [(2100.0, 2580.0, "#1030")],
    "2023-12-29": [(480.0, 600.0, "#68"), (1200.0, 1680.0, "#1030")],
}

WINDOW_COLS = [
    "role", "date", "tier", "file", "n_buoys", "buoys",
    "c_svp", "s0", "s1", "em_times_s", "em_windows",
]

EVENT_COLS = [
    "date", "stream", "t", "az", "fL", "snr", "amp",
    "f_vl", "f_c", "f_vh", "f_pk", "dur25", "pk_pre",
]

BOUT_COLS = [
    "role", "date", "tier", "n_buoys", "stream", "bout_idx",
    "t0", "t1", "t_end", "n_clicks", "az_bout", "az_first2",
    "med_ici", "snr", "f_c", "f_pk", "in_reused_audio",
]

ROW_COLS = [
    "role", "date", "tier", "n_buoys", "kind", "t_q", "t0", "az_a", "az_b",
    "n_slow", "med_slow_ici", "r_pre20", "r_pre10", "r_diff", "med_ici",
    "t_since_last", "log_snr_pre", "fL_pre", "r_post", "n_post", "stop_20s",
    "slow_reply_45s", "az_rate_pre", "az_rate_post",
]


def adiff(a: float, b: float) -> float:
    return abs(((a - b + 180.0) % 360.0) - 180.0)


def circ_mean_deg(vals: list[float]) -> float:
    r = np.radians(vals)
    return float(np.degrees(np.arctan2(np.mean(np.sin(r)), np.mean(np.cos(r)))))


def reused_tags_for_point(date: str, t: float) -> list[str]:
    return [lbl for a, b, lbl in REUSED_AUDIO_SPANS.get(date, []) if a <= t <= b]


def reused_tags_for_span(date: str, t_lo: float, t_hi: float) -> list[str]:
    return [lbl for a, b, lbl in REUSED_AUDIO_SPANS.get(date, []) if max(t_lo, a) < min(t_hi, b)]


def load_rows_tsv(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            rows.append({
                "role": raw["role"],
                "date": raw["date"],
                "tier": raw["tier"],
                "n_buoys": int(raw["n_buoys"]),
                "kind": raw["kind"],
                "t_q": float(raw["t_q"]),
                "t0": float(raw["t0"]) if raw["t0"] != "" else None,
                "az_a": float(raw["az_a"]) if raw["az_a"] != "" else None,
                "az_b": float(raw["az_b"]),
                "n_slow": int(raw["n_slow"]) if raw["n_slow"] != "" else 0,
                "med_slow_ici": float(raw["med_slow_ici"]) if raw["med_slow_ici"] != "" else None,
                "r_pre20": float(raw["r_pre20"]),
                "r_pre10": float(raw["r_pre10"]),
                "r_diff": float(raw["r_diff"]),
                "med_ici": float(raw["med_ici"]),
                "t_since_last": float(raw["t_since_last"]),
                "log_snr_pre": float(raw["log_snr_pre"]),
                "fL_pre": float(raw["fL_pre"]),
                "r_post": float(raw["r_post"]),
                "n_post": int(raw["n_post"]),
                "stop_20s": int(raw["stop_20s"]),
                "slow_reply_45s": int(raw["slow_reply_45s"]),
                "az_rate_pre": float(raw["az_rate_pre"]),
                "az_rate_post": float(raw["az_rate_post"]) if raw["az_rate_post"] != "" else None,
            })
    return rows


def load_bouts_tsv(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            out.append({
                "role": raw["role"],
                "date": raw["date"],
                "tier": raw["tier"],
                "n_buoys": int(raw["n_buoys"]),
                "stream": raw["stream"],
                "bout_idx": int(raw["bout_idx"]),
                "t0": float(raw["t0"]),
                "t1": float(raw["t1"]),
                "t_end": float(raw["t_end"]),
                "n_clicks": int(raw["n_clicks"]),
                "az_bout": float(raw["az_bout"]),
                "az_first2": float(raw["az_first2"]),
                "med_ici": float(raw["med_ici"]),
                "snr": float(raw["snr"]),
                "f_c": float(raw["f_c"]),
                "f_pk": float(raw["f_pk"]),
                "in_reused_audio": raw["in_reused_audio"],
            })
    return out


def load_records_from_tsvs(windows_tsv: Path, events_tsv: Path) -> list[dict[str, Any]]:
    recs_by_date: dict[str, dict[str, Any]] = {}
    order: list[str] = []
    with windows_tsv.open("r", encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            em_w: list[list[float]] = []
            if raw["em_windows"].strip():
                for part in raw["em_windows"].split(";"):
                    a_s, b_s = part.split(":")
                    em_w.append([float(a_s), float(b_s)])
            d = raw["date"]
            order.append(d)
            recs_by_date[d] = {
                "role": raw["role"],
                "date": d,
                "tier": raw["tier"],
                "file": raw["file"],
                "buoys": raw["buoys"].split(",") if raw["buoys"] else [],
                "c_svp": float(raw["c_svp"]),
                "s0": float(raw["s0"]),
                "s1": float(raw["s1"]),
                "em_windows": em_w,
                "events": [],
                "decoy_events": [],
            }
    with events_tsv.open("r", encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            ev = {
                "t": float(raw["t"]),
                "az": float(raw["az"]),
                "fL": float(raw["fL"]),
                "snr": float(raw["snr"]),
                "amp": float(raw["amp"]),
                "f_vl": float(raw["f_vl"]),
                "f_c": float(raw["f_c"]),
                "f_vh": float(raw["f_vh"]),
                "f_pk": float(raw["f_pk"]),
                "dur25": int(raw["dur25"]),
                "pk_pre": float(raw["pk_pre"]),
            }
            rec = recs_by_date[raw["date"]]
            if raw["stream"] == "real":
                rec["events"].append(ev)
            else:
                rec["decoy_events"].append(ev)
    return [recs_by_date[d] for d in order]


def write_events_and_windows_tsvs(recs: list[dict[str, Any]], windows_tsv: Path, events_tsv: Path) -> None:
    windows_tsv.parent.mkdir(parents=True, exist_ok=True)
    with windows_tsv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=WINDOW_COLS, delimiter="\t")
        w.writeheader()
        for r in recs:
            ems = r["em_windows"]
            em_times = ";".join(f"{w0 + 10.0:.1f}" for w0, _ in ems)
            em_spans = ";".join(f"{w0:.1f}:{w1:.1f}" for w0, w1 in ems)
            w.writerow({
                "role": r["role"],
                "date": r["date"],
                "tier": r["tier"],
                "file": r["file"],
                "n_buoys": len(r["buoys"]),
                "buoys": ",".join(r["buoys"]),
                "c_svp": round(float(r["c_svp"]), 2),
                "s0": int(r["s0"]),
                "s1": int(r["s1"]),
                "em_times_s": em_times,
                "em_windows": em_spans,
            })
    with events_tsv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=EVENT_COLS, delimiter="\t")
        w.writeheader()
        for r in recs:
            for stream, lst in (("real", r["events"]), ("decoy", r["decoy_events"])):
                for e in lst:
                    w.writerow({
                        "date": r["date"],
                        "stream": stream,
                        "t": e["t"],
                        "az": e["az"],
                        "fL": e["fL"],
                        "snr": e["snr"],
                        "amp": e["amp"],
                        "f_vl": e["f_vl"],
                        "f_c": e["f_c"],
                        "f_vh": e["f_vh"],
                        "f_pk": e["f_pk"],
                        "dur25": int(e["dur25"]),
                        "pk_pre": e["pk_pre"],
                    })


def feat_mat(rows: list[dict[str, Any]]) -> np.ndarray:
    return np.asarray([[float(r[k]) for k in FEATURES] for r in rows], dtype=np.float64)


def fit_ridge(X: np.ndarray, y: np.ndarray, alpha: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    mu = X.mean(axis=0)
    sd = np.where(X.std(axis=0) > 1e-9, X.std(axis=0), 1.0)
    Z = (X - mu) / sd
    ym = float(y.mean())
    w = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (y - ym))
    return mu, sd, w, ym


def pred_ridge(model: tuple[np.ndarray, np.ndarray, np.ndarray, float], X: np.ndarray) -> np.ndarray:
    mu, sd, w, ym = model
    return np.clip(((X - mu) / sd) @ w + ym, 0.0, None)


def score_rows_table(all_rows: list[dict[str, Any]], exclude_reused_ctrl: bool = False) -> dict[str, Any]:
    rows = [r for r in all_rows if r["role"] == "holdout"]
    if exclude_reused_ctrl:
        rows = [r for r in rows if not (r["kind"] == "ctrl" and reused_tags_for_point(r["date"], r["t_q"]))]
    dates = sorted({r["date"] for r in rows})
    ctrls = [r for r in rows if r["kind"] == "ctrl"]

    date_models: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, float]] = {}
    pred_map: dict[tuple[str, str, float, float], float] = {}
    res_map: dict[tuple[str, str, float, float], float] = {}
    for d in dates:
        tr = [r for r in ctrls if r["date"] != d]
        te = [r for r in rows if r["date"] == d]
        if not tr:
            continue
        mod = fit_ridge(feat_mat(tr), np.asarray([r["r_post"] for r in tr], dtype=np.float64), alpha=1.0)
        date_models[d] = mod
        if te:
            yp = pred_ridge(mod, feat_mat(te))
            for r, p in zip(te, yp):
                key = (r["date"], r["kind"], float(r["t_q"]), float(r["az_b"]))
                pred_map[key] = float(p)
                res_map[key] = float(r["r_post"]) - float(p)

    def get_res(r: dict[str, Any]) -> float:
        return res_map[(r["date"], r["kind"], float(r["t_q"]), float(r["az_b"]))]

    ctrl_match_info: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None] = {}
    ctrl_mean_by_date: dict[str, float] = {}
    for d in dates:
        dc = [r for r in ctrls if r["date"] == d]
        if not dc:
            ctrl_match_info[d] = None
            ctrl_mean_by_date[d] = 0.0
            continue
        mc = np.asarray([[r["r_pre20"], r["t_since_last"], r["log_snr_pre"]] for r in dc], dtype=np.float64)
        mu = mc.mean(axis=0)
        sd = np.where(mc.std(axis=0) > 1e-9, mc.std(axis=0), 1.0)
        rc = np.asarray([get_res(r) for r in dc], dtype=np.float64)
        ctrl_match_info[d] = (mu, sd, (mc - mu) / sd, rc)
        ctrl_mean_by_date[d] = float(np.mean(rc))

    def matched_ctrl_mean(sub: list[dict[str, Any]], d: str) -> float:
        info = ctrl_match_info.get(d)
        if info is None:
            return 0.0
        mu, sd, mcs, rc = info
        k = min(5, len(rc))
        vals = []
        for q in sub:
            qv = (np.asarray([q["r_pre20"], q["t_since_last"], q["log_snr_pre"]], dtype=np.float64) - mu) / sd
            dists = np.linalg.norm(mcs - qv, axis=1)
            vals.append(float(np.mean(rc[np.argsort(dists)[:k]])))
        return float(np.mean(vals))

    def summarize(kind: str, pred_fn=None) -> dict[str, Any]:
        sub = [r for r in rows if r["kind"] == kind and (pred_fn is None or pred_fn(r))]
        ed = sorted({r["date"] for r in sub})
        diffs_mat, diffs_all, mh_l, mc_l = [], [], [], []
        per_date = {}
        distinct_bouts = len({(r["date"], r["t0"], r["az_a"]) for r in sub}) if sub and sub[0]["t0"] is not None else 0
        for d in ed:
            ds = [r for r in sub if r["date"] == d]
            cm = float(np.mean([get_res(r) for r in ds]))
            km = matched_ctrl_mean(ds, d)
            ka = ctrl_mean_by_date[d]
            other = [r for r in sub if r["date"] != d]
            delta_tr = float(np.mean([get_res(r) for r in other])) if other else 0.0
            mh = float(np.mean([get_res(r) ** 2 for r in ds]))
            mc = float(np.mean([(get_res(r) - delta_tr) ** 2 for r in ds]))
            diffs_mat.append(cm - km)
            diffs_all.append(cm - ka)
            mh_l.append(mh)
            mc_l.append(mc)
            per_date[d] = {
                "n": len(ds),
                "n_bouts": len({(r["t0"], r["az_a"]) for r in ds}) if ds[0]["t0"] is not None else 0,
                "cue_res": round(cm, 5),
                "ctrl_res_matched": round(km, 5),
                "ctrl_res_all": round(ka, 5),
                "diff_matched": round(cm - km, 5),
                "diff_all": round(cm - ka, 5),
                "mse_hist": round(mh, 6),
                "mse_cue": round(mc, 6),
                "stop_frac": round(float(np.mean([r["stop_20s"] for r in ds])), 4),
            }
        lodo = [float(np.mean([v for j, v in enumerate(diffs_mat) if j != i])) for i in range(len(diffs_mat))] if len(diffs_mat) > 1 else []
        return {
            "n_pairs": len(sub),
            "n_bouts": distinct_bouts,
            "n_dates": len(ed),
            "delta_rate_matched": round(float(np.mean(diffs_mat)), 6) if diffs_mat else None,
            "delta_rate_allctrl": round(float(np.mean(diffs_all)), 6) if diffs_all else None,
            "delta_mse": round(float(np.mean(np.asarray(mh_l) - np.asarray(mc_l))), 6) if mh_l else None,
            "frac_neg_dates": round(float(np.mean([v < 0 for v in diffs_mat])), 4) if diffs_mat else None,
            "lodo_drop_min": round(min(lodo), 6) if lodo else None,
            "lodo_drop_max": round(max(lodo), 6) if lodo else None,
            "per_date": per_date,
        }

    prim = summarize("cue")
    fut = summarize("future_placebo")
    reg_o = summarize("reg_onset")
    four_b = summarize("cue", lambda r: int(r["n_buoys"]) >= 4)
    ge3 = summarize("cue", lambda r: int(r["n_slow"]) >= 3)

    ci_95 = None
    if prim["n_dates"] >= 2:
        ed = sorted(prim["per_date"].keys())
        dv = np.asarray([prim["per_date"][d]["diff_matched"] for d in ed], dtype=np.float64)
        rng_b = np.random.default_rng(42)
        bs = [float(np.mean(rng_b.choice(dv, size=len(dv), replace=True))) for _ in range(2000)]
        ci_95 = [round(float(np.percentile(bs, 2.5)), 5), round(float(np.percentile(bs, 97.5)), 5)]

    cues = [r for r in rows if r["kind"] == "cue"]
    power: dict[str, float] = {}
    if cues:
        rng_p = np.random.default_rng(7777)
        elig_dates = sorted({r["date"] for r in cues})
        dcues = {d: [r for r in cues if r["date"] == d] for d in elig_dates}
        dpool = {d: np.asarray([get_res(r) for r in ctrls if r["date"] == d], dtype=np.float64) for d in elig_dates}

        def sim(eff: float) -> tuple[list[float], list[float]]:
            drs, dms = [], []
            for _ in range(200):
                diffs_p, blocks = [], []
                for d in elig_dates:
                    pool = dpool[d]
                    if len(pool) == 0:
                        continue
                    draw = rng_p.choice(pool, size=len(dcues[d]), replace=True)
                    bp = np.asarray([pred_map[(r["date"], "cue", float(r["t_q"]), float(r["az_b"]))] for r in dcues[d]])
                    rs = np.clip(bp + draw + eff, 0.0, None) - bp
                    diffs_p.append(float(np.mean(rs)) - float(np.mean(pool)))
                    blocks.append(rs)
                if len(diffs_p) < 2:
                    continue
                mh_p, mc_p = [], []
                for i in range(len(blocks)):
                    other_m = float(np.mean(np.concatenate([blocks[j] for j in range(len(blocks)) if j != i])))
                    mh_p.append(float(np.mean(blocks[i] ** 2)))
                    mc_p.append(float(np.mean((blocks[i] - other_m) ** 2)))
                drs.append(float(np.mean(diffs_p)))
                dms.append(float(np.mean(np.asarray(mh_p) - np.asarray(mc_p))))
            return drs, dms

        ndrs, ndms = sim(0.0)
        if ndrs:
            p05 = float(np.percentile(ndrs, 5.0))
            power["+0.00"] = round(float(np.mean([(a <= -0.05 and b > 0.0 and a <= p05) for a, b in zip(ndrs, ndms)])), 3)
            for eff in (-0.10, -0.20, -0.30):
                edrs, edms = sim(eff)
                power[f"{eff:+.2f}"] = round(float(np.mean([(a <= -0.05 and b > 0.0 and a <= p05) for a, b in zip(edrs, edms)])), 3) if edrs else 0.0

    obs_dr = prim["delta_rate_matched"]
    if obs_dr is None or fut["delta_rate_matched"] is None:
        g5 = "INCONCLUSIVE"
    elif obs_dr < fut["delta_rate_matched"] and (fut["delta_rate_matched"] >= 0.0 or abs(fut["delta_rate_matched"]) < 0.5 * abs(obs_dr)):
        g5 = "PASS"
    else:
        g5 = "FAIL"
    if obs_dr is None or reg_o["delta_rate_matched"] is None:
        g6 = "INCONCLUSIVE"
    elif obs_dr < reg_o["delta_rate_matched"]:
        g6 = "PASS"
    else:
        g6 = "FAIL"

    return {
        "n_holdout_rows": len(rows),
        "n_ctrl_rows": len(ctrls),
        "primary": prim,
        "date_bootstrap_95ci": ci_95,
        "power_calibration": power,
        "future_placebo": fut,
        "reg_onset_control": reg_o,
        "four_buoy_only": four_b,
        "ge3_slow_clicks": ge3,
        "gate5_corrected": g5,
        "gate6_corrected": g6,
        "_internals": {
            "dates": dates,
            "ctrls": ctrls,
            "date_models": date_models,
            "ctrl_match_info": ctrl_match_info,
            "ctrl_mean_by_date": ctrl_mean_by_date,
        },
    }


def summarize_bouts(bouts: list[dict[str, Any]]) -> dict[str, Any]:
    ho_real = [b for b in bouts if b["role"] == "holdout" and b["stream"] == "real"]
    ho_decoy = [b for b in bouts if b["role"] == "holdout" and b["stream"] == "decoy"]
    ho_real_ge3 = [b for b in ho_real if b["n_clicks"] >= 3]
    ho_decoy_ge3 = [b for b in ho_decoy if b["n_clicks"] >= 3]
    ho_4b_real_ge3 = [b for b in ho_real_ge3 if b["n_buoys"] >= 4]
    ho_4b_decoy_ge3 = [b for b in ho_decoy_ge3 if b["n_buoys"] >= 4]
    by_date: dict[str, dict[str, int]] = {}
    for b in bouts:
        if b["role"] != "holdout":
            continue
        d = by_date.setdefault(b["date"], {"real": 0, "real_ge3": 0, "decoy": 0, "decoy_ge3": 0, "real_reused": 0})
        if b["stream"] == "real":
            d["real"] += 1
            if b["n_clicks"] >= 3:
                d["real_ge3"] += 1
            if b["in_reused_audio"]:
                d["real_reused"] += 1
        else:
            d["decoy"] += 1
            if b["n_clicks"] >= 3:
                d["decoy_ge3"] += 1
    return {
        "total_rows": len(bouts),
        "holdout_real_bouts": len(ho_real),
        "holdout_decoy_bouts": len(ho_decoy),
        "holdout_decoy_ratio": round(len(ho_decoy) / len(ho_real), 4) if ho_real else 0.0,
        "holdout_real_bouts_ge3": len(ho_real_ge3),
        "holdout_decoy_bouts_ge3": len(ho_decoy_ge3),
        "holdout_decoy_ratio_ge3": round(len(ho_decoy_ge3) / len(ho_real_ge3), 4) if ho_real_ge3 else 0.0,
        "holdout_4buoy_ge3_real": len(ho_4b_real_ge3),
        "holdout_4buoy_ge3_decoy": len(ho_4b_decoy_ge3),
        "holdout_real_dates_with_bouts": len({b["date"] for b in ho_real}),
        "holdout_real_median_clicks": round(float(statistics.median([b["n_clicks"] for b in ho_real])), 2),
        "holdout_real_max_clicks": max(b["n_clicks"] for b in ho_real),
        "holdout_real_median_ici": round(float(statistics.median([b["med_ici"] for b in ho_real])), 2),
        "holdout_real_median_f_pk": round(float(statistics.median([b["f_pk"] for b in ho_real])), 1),
        "holdout_real_median_f_c": round(float(statistics.median([b["f_c"] for b in ho_real])), 2),
        "holdout_real_max_az_shift_first2": round(max(adiff(b["az_bout"], b["az_first2"]) for b in ho_real), 3),
        "by_date": dict(sorted(by_date.items())),
    }


def overlap_audit_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for d in sorted(REUSED_AUDIO_SPANS.keys()):
        d_rows = [r for r in rows if r["role"] == "holdout" and r["date"] == d]
        by_kind: dict[str, Any] = {}
        for kind in sorted({r["kind"] for r in d_rows}):
            krows = [r for r in d_rows if r["kind"] == kind]
            in_start = [r["t_q"] for r in krows if reused_tags_for_point(d, r["t_q"])]
            in_win = [r["t_q"] for r in krows if reused_tags_for_span(d, r["t_q"] - 20.0, r["t_q"] + 20.0)]
            by_kind[kind] = {
                "total": len(krows),
                "t_q_in_reused": len(in_start),
                "window_overlaps_reused": len(in_win),
                "t_q_in_reused_times": in_start,
            }
        out[d] = by_kind
    return out


# ---- Event-level rebuild (from committed events TSV or external events.json) ----

def classify_slow_clicks_local(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not events:
        return []
    ts = np.asarray([e["t"] for e in events], dtype=np.float64)
    azs = np.asarray([e["az"] for e in events], dtype=np.float64)
    amps = np.asarray([e["amp"] for e in events], dtype=np.float64)
    out = []
    for i, e in enumerate(events):
        if not (1800.0 <= e["f_pk"] <= 5500.0):
            continue
        if e["f_c"] < 0.55 or e["f_vl"] > 0.25 or e["f_vh"] > 0.15:
            continue
        if e["dur25"] > 18 or e["pk_pre"] < 8.0:
            continue
        t = e["t"]
        lo_e = int(np.searchsorted(ts, t - 0.30))
        hi_e = int(np.searchsorted(ts, t - 0.02))
        if any((events[j]["f_c"] >= 0.50 and amps[j] >= 0.7 * amps[i]) or adiff(azs[j], e["az"]) <= 15.0 for j in range(lo_e, hi_e)):
            continue
        lo_n = int(np.searchsorted(ts, t - 2.2))
        hi_n = int(np.searchsorted(ts, t + 2.2))
        if any(j != i and adiff(azs[j], e["az"]) <= 5.0 and amps[j] >= 0.4 * amps[i] for j in range(lo_n, hi_n)):
            continue
        out.append(e)
    return out


def build_bouts_detailed(slow_clicks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: list[list[dict[str, Any]]] = []
    for e in slow_clicks:
        placed = False
        for g in groups:
            if 2.8 <= e["t"] - g[-1]["t"] <= 12.0 and adiff(e["az"], g[-1]["az"]) <= 5.0:
                g.append(e)
                placed = True
                break
        if not placed:
            groups.append([e])
    bouts = []
    for idx, g in enumerate([x for x in groups if len(x) >= 2], 1):
        bouts.append({
            "bout_idx": idx,
            "t0": round(g[0]["t"], 5),
            "t1": round(g[1]["t"], 5),
            "t_end": round(g[-1]["t"], 5),
            "n_clicks": len(g),
            "az_bout": round(float(np.median([x["az"] for x in g])), 3),
            "az_first2": round(circ_mean_deg([g[0]["az"], g[1]["az"]]), 3),
            "med_ici": round(float(np.median(np.diff([x["t"] for x in g]))), 3),
            "snr": round(float(np.median([x["snr"] for x in g])), 2),
            "f_c": round(float(np.median([x["f_c"] for x in g])), 4),
            "f_pk": round(float(np.median([x["f_pk"] for x in g])), 1),
        })
    return bouts


def window_clear(t_lo: float, t_hi: float, s0: float, s1: float, em_windows: list[list[float]]) -> bool:
    if t_lo < s0 or t_hi > s1:
        return False
    return not any(max(t_lo, w[0]) < min(t_hi, w[1]) for w in em_windows)


def active_b_recipients(
    events: list[dict[str, Any]],
    ts: np.ndarray,
    t_q: float,
    caller_az: float | None,
    s0: float,
    s1: float,
    em_windows: list[list[float]],
    check_lo: float | None = None,
) -> list[dict[str, Any]]:
    lo_bound = t_q - 20.0 if check_lo is None else min(t_q - 20.0, check_lo)
    if not window_clear(lo_bound, t_q + 20.0, s0, s1, em_windows):
        return []
    lo = int(np.searchsorted(ts, t_q - 20.0))
    hi = int(np.searchsorted(ts, t_q, side="right"))
    pre = events[lo:hi]
    if len(pre) < 4:
        return []
    clusters: list[list[dict[str, Any]]] = []
    for e in pre:
        bi, bd = None, 4.0
        for ci, cl in enumerate(clusters):
            if e["t"] - cl[-1]["t"] <= 4.5:
                d = adiff(e["az"], cl[-1]["az"])
                if d < bd:
                    bd, bi = d, ci
        if bi is None:
            clusters.append([e])
        else:
            clusters[bi].append(e)
    p_lo = int(np.searchsorted(ts, t_q, side="right"))
    p_hi = int(np.searchsorted(ts, t_q + 20.0, side="right"))
    post_all = events[p_lo:p_hi]
    out = []
    for cl in clusters:
        if len(cl) < 4:
            continue
        t_last = cl[-1]["t"]
        if t_q - t_last > 5.0:
            continue
        az_b = float(np.median([x["az"] for x in cl]))
        if caller_az is not None and adiff(az_b, caller_az) < 15.0:
            continue
        pre_ts = np.asarray([x["t"] for x in cl], dtype=np.float64)
        icis = np.diff(pre_ts)
        reg_icis = icis[(icis >= 0.25) & (icis <= 2.2)]
        med_ici = float(np.median(reg_icis)) if len(reg_icis) else 2.2
        r_pre20 = len(cl) / 20.0
        n_first10 = int(np.sum(pre_ts < t_q - 10.0))
        n_last10 = len(cl) - n_first10
        r_pre10 = n_last10 / 10.0
        r_diff = r_pre10 - n_first10 / 10.0
        post_cl = [x for x in post_all if adiff(x["az"], az_b) <= 6.0]
        r_post = len(post_cl) / 20.0
        az_rate_pre = 0.0
        if pre_ts[-1] - pre_ts[0] >= 3.0:
            az_u = np.unwrap(np.radians([x["az"] for x in cl]))
            az_rate_pre = abs(float(np.degrees(np.polyfit(pre_ts - t_q, az_u, 1)[0])))
        az_rate_post = float("nan")
        if len(post_cl) >= 3 and post_cl[-1]["t"] - post_cl[0]["t"] >= 3.0:
            pts = np.asarray([x["t"] for x in post_cl], dtype=np.float64)
            azu = np.unwrap(np.radians([x["az"] for x in post_cl]))
            az_rate_post = abs(float(np.degrees(np.polyfit(pts - t_q, azu, 1)[0])))
        out.append({
            "t_q": round(t_q, 4), "az_b": round(az_b, 3),
            "r_pre20": round(r_pre20, 5), "r_pre10": round(r_pre10, 5),
            "r_diff": round(r_diff, 5), "med_ici": round(med_ici, 5),
            "t_since_last": round(t_q - t_last, 4),
            "log_snr_pre": round(float(math.log1p(np.median([x["snr"] for x in cl]))), 5),
            "fL_pre": round(float(np.median([x["fL"] for x in cl])), 5),
            "r_post": round(r_post, 5), "n_post": len(post_cl),
            "stop_20s": 1 if len(post_cl) == 0 else 0,
            "az_rate_pre": round(az_rate_pre, 5),
            "az_rate_post": round(az_rate_post, 5) if math.isfinite(az_rate_post) else None,
        })
    return out


def apply_cooldown(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    kept: list[dict[str, Any]] = []
    for row in sorted(candidates, key=lambda x: x["t_q"]):
        if any(row["t_q"] - k["t_q"] < 20.0 and adiff(row["az_b"], k["az_b"]) <= 10.0 for k in kept):
            continue
        kept.append(row)
    return kept


def build_rows_from_records(
    recs: list[dict[str, Any]],
    lag_after_t1: float,
    use_first2_az: bool,
    causal_reg_onset: bool,
    include_cue_t0: bool = False,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Rebuild rows and real/decoy bouts directly from localized/decoy event records."""
    all_rows: list[dict[str, Any]] = []
    bouts_rows: list[dict[str, Any]] = []
    for rec in recs:
        events = rec["events"]
        ts = np.asarray([e["t"] for e in events], dtype=np.float64)
        azs_all = np.asarray([e["az"] for e in events], dtype=np.float64)
        slow = classify_slow_clicks_local(events)
        bouts = build_bouts_detailed(slow)
        decoy_bouts = build_bouts_detailed(classify_slow_clicks_local(rec["decoy_events"]))
        for b in bouts:
            tags = reused_tags_for_span(rec["date"], b["t0"], b["t_end"])
            bouts_rows.append({
                "role": rec["role"], "date": rec["date"], "tier": rec["tier"],
                "n_buoys": len(rec["buoys"]), "stream": "real",
                **b, "in_reused_audio": ";".join(tags),
            })
        for b in decoy_bouts:
            tags = reused_tags_for_span(rec["date"], b["t0"], b["t_end"])
            bouts_rows.append({
                "role": rec["role"], "date": rec["date"], "tier": rec["tier"],
                "n_buoys": len(rec["buoys"]), "stream": "decoy",
                **b, "in_reused_audio": ";".join(tags),
            })

        s0, s1, em = float(rec["s0"]), float(rec["s1"]), rec["em_windows"]
        slow_ts = np.asarray([e["t"] for e in slow], dtype=np.float64)
        cue_raw, cue_t0_raw, fut_raw, reg_raw, ctrl_raw = [], [], [], [], []
        for b in bouts:
            az_use = b["az_first2"] if use_first2_az else b["az_bout"]
            t_issue = b["t1"] + lag_after_t1
            if window_clear(b["t0"] - 20.0, t_issue + 20.0, s0, s1, em):
                for r in active_b_recipients(events, ts, t_issue, az_use, s0, s1, em, check_lo=b["t0"] - 20.0):
                    lo_s = int(np.searchsorted(slow_ts, b["t0"]))
                    hi_s = int(np.searchsorted(slow_ts, b["t0"] + 45.0, side="right"))
                    reply = 1 if any(adiff(slow[j]["az"], r["az_b"]) <= 6.0 for j in range(lo_s, hi_s)) else 0
                    cue_raw.append({
                        **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                        "n_buoys": len(rec["buoys"]), "kind": "cue",
                        "t0": round(b["t0"], 4), "az_a": round(az_use, 3),
                        "n_slow": b["n_clicks"], "med_slow_ici": round(b["med_ici"], 3),
                        "slow_reply_45s": reply,
                    })
                if include_cue_t0:
                    for r in active_b_recipients(events, ts, b["t0"] + 0.5, az_use, s0, s1, em):
                        cue_t0_raw.append({
                            **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                            "n_buoys": len(rec["buoys"]), "kind": "cue_t0",
                            "t0": round(b["t0"], 4), "az_a": round(az_use, 3),
                            "n_slow": b["n_clicks"], "med_slow_ici": round(b["med_ici"], 3),
                            "slow_reply_45s": 0,
                        })
                t_fut = b["t0"] - 30.0
                for r in active_b_recipients(events, ts, t_fut, az_use, s0, s1, em):
                    fut_raw.append({
                        **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                        "n_buoys": len(rec["buoys"]), "kind": "future_placebo",
                        "t0": round(b["t0"], 4), "az_a": round(az_use, 3),
                        "n_slow": b["n_clicks"], "med_slow_ici": round(b["med_ici"], 3),
                        "slow_reply_45s": 0,
                    })

        reg_ev = [e for e in events if e["f_vh"] > 0.15 or e["f_pk"] > 5500.0]
        chains: list[list[dict[str, Any]]] = []
        for e in reg_ev:
            bi, bd = None, 4.0
            for ci, ch in enumerate(chains):
                if 0.25 <= e["t"] - ch[-1]["t"] <= 2.2:
                    d = adiff(e["az"], ch[-1]["az"])
                    if d < bd:
                        bd, bi = d, ci
            if bi is None:
                chains.append([e])
            else:
                chains[bi].append(e)
        for ch in chains:
            if len(ch) < 4:
                continue
            t0_r = ch[0]["t"]
            az0 = float(np.median([x["az"] for x in ch[:4]]))
            lo = int(np.searchsorted(ts, t0_r - 20.0))
            hi = int(np.searchsorted(ts, t0_r - 0.01))
            if any(adiff(azs_all[j], az0) <= 6.0 for j in range(lo, hi)):
                continue
            t_iss = (ch[3]["t"] + 0.5) if causal_reg_onset else (ch[1]["t"] + 0.5)
            if any(b["t0"] - 30.0 <= t_iss <= b["t_end"] + 30.0 for b in bouts):
                continue
            for r in active_b_recipients(events, ts, t_iss, az0, s0, s1, em, check_lo=t0_r - 20.0):
                reg_raw.append({
                    **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                    "n_buoys": len(rec["buoys"]), "kind": "reg_onset",
                    "t0": round(t0_r, 4), "az_a": round(az0, 3),
                    "n_slow": len(ch), "med_slow_ici": None, "slow_reply_45s": 0,
                })

        g = s0 + 25.0
        while g <= s1 - 25.0:
            if not any(b["t0"] - 30.0 <= g <= b["t_end"] + 30.0 for b in bouts):
                for r in active_b_recipients(events, ts, g, None, s0, s1, em):
                    ctrl_raw.append({
                        **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                        "n_buoys": len(rec["buoys"]), "kind": "ctrl",
                        "t0": None, "az_a": None, "n_slow": 0, "med_slow_ici": None, "slow_reply_45s": 0,
                    })
            g += 5.0

        seq = apply_cooldown(cue_raw)
        if include_cue_t0:
            seq += apply_cooldown(cue_t0_raw)
        seq += apply_cooldown(fut_raw) + apply_cooldown(reg_raw) + apply_cooldown(ctrl_raw)
        all_rows.extend(seq)
    return all_rows, bouts_rows


def run_shift_null_like_for_like(
    recs: list[dict[str, Any]],
    score_bundle: dict[str, Any],
    lag_after_t1: float,
    use_first2_az: bool,
    seed: int = 20261222,
    n_shifts: int = 999,
) -> dict[str, Any]:
    internals = score_bundle["_internals"]
    ctrls = internals["ctrls"]
    ctrl_match_info = internals["ctrl_match_info"]
    ctrl_mean_by_date = internals["ctrl_mean_by_date"]
    obs_matched = score_bundle["primary"]["delta_rate_matched"]
    obs_allctrl = score_bundle["primary"]["delta_rate_allctrl"]

    ho_recs = {r["date"]: r for r in recs if r["role"] == "holdout"}
    dates = sorted(ho_recs.keys())
    date_models = {}
    for d in dates:
        tr = [r for r in ctrls if r["date"] != d]
        if tr:
            date_models[d] = fit_ridge(feat_mat(tr), np.asarray([r["r_post"] for r in tr], dtype=np.float64), alpha=1.0)
    ev_ts = {d: np.asarray([e["t"] for e in ho_recs[d]["events"]], dtype=np.float64) for d in dates}
    bouts_by_date = {d: build_bouts_detailed(classify_slow_clicks_local(ho_recs[d]["events"])) for d in dates}

    def matched_res_fast(sub: list[dict[str, Any]], d: str) -> float:
        info = ctrl_match_info.get(d)
        if info is None:
            return 0.0
        mu, sd, mcs, rc = info
        k = min(5, len(rc))
        vals = []
        for q in sub:
            qv = (np.asarray([q["r_pre20"], q["t_since_last"], q["log_snr_pre"]], dtype=np.float64) - mu) / sd
            vals.append(float(np.mean(rc[np.argsort(np.linalg.norm(mcs - qv, axis=1))[:k]])))
        return float(np.mean(vals))

    rng = np.random.default_rng(seed)
    sim_matched, sim_allctrl = [], []
    for _ in range(n_shifts):
        vm, va = [], []
        for d in dates:
            bouts = bouts_by_date[d]
            if not bouts or d not in date_models:
                continue
            rec = ho_recs[d]
            s0, s1, em = float(rec["s0"]), float(rec["s1"]), rec["em_windows"]
            span = s1 - s0
            if span < 120.0:
                continue
            sh = float(rng.uniform(45.0, span - 45.0))
            rows_s = []
            for b in bouts:
                t_iss = s0 + ((b["t1"] + lag_after_t1 - s0 + sh) % span)
                if not window_clear(t_iss - 20.0, t_iss + 20.0, s0, s1, em):
                    continue
                az_use = b["az_first2"] if use_first2_az else b["az_bout"]
                rows_s.extend(active_b_recipients(rec["events"], ev_ts[d], t_iss, az_use, s0, s1, em))
            if rows_s:
                kept = apply_cooldown(rows_s)
                yr = np.asarray([r["r_post"] for r in kept], dtype=np.float64) - pred_ridge(date_models[d], feat_mat(kept))
                cm = float(np.mean(yr))
                vm.append(cm - matched_res_fast(kept, d))
                va.append(cm - ctrl_mean_by_date[d])
        if vm:
            sim_matched.append(float(np.mean(vm)))
            sim_allctrl.append(float(np.mean(va)))

    arr_m = np.asarray(sim_matched, dtype=np.float64)
    arr_a = np.asarray(sim_allctrl, dtype=np.float64)
    return {
        "n_sims": len(sim_matched),
        "obs_matched": obs_matched,
        "obs_allctrl": obs_allctrl,
        "p_matched_vs_matched": round(float((1 + np.sum(arr_m <= obs_matched)) / (1 + len(arr_m))), 4),
        "p_allctrl_vs_allctrl": round(float((1 + np.sum(arr_a <= obs_allctrl)) / (1 + len(arr_a))), 4),
        "p_mismatched_frozen_bug": round(float((1 + np.sum(arr_a <= obs_matched)) / (1 + len(arr_a))), 4),
        "matched_null_summary": {
            "median": round(float(np.median(arr_m)), 6),
            "p05": round(float(np.percentile(arr_m, 5.0)), 6),
            "p95": round(float(np.percentile(arr_m, 95.0)), 6),
        },
        "allctrl_null_summary": {
            "median": round(float(np.median(arr_a)), 6),
            "p05": round(float(np.percentile(arr_a, 5.0)), 6),
            "p95": round(float(np.percentile(arr_a, 95.0)), 6),
        },
    }


def strip_internals(d: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in d.items() if k != "_internals"}


def format_row_for_tsv(r: dict[str, Any]) -> dict[str, Any]:
    return {
        **r,
        "t0": "" if r["t0"] is None else r["t0"],
        "az_a": "" if r["az_a"] is None else r["az_a"],
        "n_slow": "" if r["kind"] == "ctrl" else r["n_slow"],
        "med_slow_ici": "" if r["med_slow_ici"] is None else r["med_slow_ici"],
        "az_rate_post": "" if r["az_rate_post"] is None else r["az_rate_post"],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--windows-tsv", type=Path, default=Path("experiments/male-slow-clicks-windows.tsv"))
    ap.add_argument("--events-tsv", type=Path, default=Path("experiments/male-slow-clicks-events.tsv"))
    ap.add_argument("--frozen-rows", type=Path, default=Path("experiments/male-slow-clicks-rows.tsv"))
    ap.add_argument("--bouts-tsv", type=Path, default=Path("experiments/male-slow-clicks-bouts.tsv"))
    ap.add_argument("--causal-rows", type=Path, default=Path("experiments/male-slow-clicks-causal-rows.tsv"))
    ap.add_argument("--alt-az-tsv", type=Path, default=Path("experiments/male-slow-clicks-alt-az.tsv"))
    ap.add_argument("--events", type=Path, default=None, help="Optional raw events.json (overrides committed TSVs)")
    ap.add_argument("--write-tables", action="store_true", help="Write windows/events/bouts/causal TSVs from source")
    ap.add_argument("--skip-shifts", action="store_true", help="Skip 999-shift circular nulls for <1 s check")
    args = ap.parse_args()

    if args.events is not None:
        recs = json.loads(args.events.read_text(encoding="utf-8"))["records"]
        source_label = "events_json"
    else:
        recs = load_records_from_tsvs(args.windows_tsv, args.events_tsv)
        source_label = "committed_events_tsv"

    ho_secs = sum(int(r["s1"]) - int(r["s0"]) for r in recs if r["role"] == "holdout")
    dev_secs = sum(int(r["s1"]) - int(r["s0"]) for r in recs if r["role"] == "dev")

    rebuilt_frozen_rows, rebuilt_bouts = build_rows_from_records(
        recs, lag_after_t1=0.5, use_first2_az=False, causal_reg_onset=False, include_cue_t0=True,
    )
    rebuilt_causal_27_rows, _ = build_rows_from_records(
        recs, lag_after_t1=2.7, use_first2_az=True, causal_reg_onset=True, include_cue_t0=False,
    )
    rebuilt_causal_22_rows, _ = build_rows_from_records(
        recs, lag_after_t1=2.2, use_first2_az=True, causal_reg_onset=True, include_cue_t0=False,
    )

    if args.write_tables:
        write_events_and_windows_tsvs(recs, args.windows_tsv, args.events_tsv)
        args.bouts_tsv.parent.mkdir(parents=True, exist_ok=True)
        with args.bouts_tsv.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=BOUT_COLS, delimiter="\t", extrasaction="ignore")
            w.writeheader()
            w.writerows(rebuilt_bouts)
        with args.causal_rows.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=ROW_COLS, delimiter="\t", extrasaction="ignore")
            w.writeheader()
            for r in rebuilt_causal_27_rows:
                w.writerow(format_row_for_tsv(r))

    # Cross-check rebuilt tables against committed TSVs
    committed_frozen = load_rows_tsv(args.frozen_rows)
    committed_bouts = load_bouts_tsv(args.bouts_tsv)
    committed_causal = load_rows_tsv(args.causal_rows)

    assert len(rebuilt_bouts) == len(committed_bouts), f"Bouts row mismatch: {len(rebuilt_bouts)} vs {len(committed_bouts)}"
    for a, b in zip(rebuilt_bouts, committed_bouts):
        assert a["date"] == b["date"] and a["stream"] == b["stream"] and a["n_clicks"] == b["n_clicks"]
        assert math.isclose(a["t0"], b["t0"], abs_tol=1e-5) and math.isclose(a["t1"], b["t1"], abs_tol=1e-5)

    assert len(rebuilt_frozen_rows) == len(committed_frozen), f"Frozen rows mismatch: {len(rebuilt_frozen_rows)} vs {len(committed_frozen)}"
    for a, b in zip(rebuilt_frozen_rows, committed_frozen):
        assert a["date"] == b["date"] and a["kind"] == b["kind"] and a["n_post"] == b["n_post"]
        assert math.isclose(a["t_q"], b["t_q"], abs_tol=1e-4) and math.isclose(a["az_b"], b["az_b"], abs_tol=1e-3)

    assert len(rebuilt_causal_27_rows) == len(committed_causal), f"Causal rows mismatch: {len(rebuilt_causal_27_rows)} vs {len(committed_causal)}"
    for a, b in zip(rebuilt_causal_27_rows, committed_causal):
        assert a["date"] == b["date"] and a["kind"] == b["kind"] and a["n_post"] == b["n_post"]
        assert math.isclose(a["t_q"], b["t_q"], abs_tol=1e-4) and math.isclose(a["az_b"], b["az_b"], abs_tol=1e-3)

    frozen_sc = score_rows_table(rebuilt_frozen_rows, exclude_reused_ctrl=False)
    frozen_clean_sc = score_rows_table(rebuilt_frozen_rows, exclude_reused_ctrl=True)
    causal_sc = score_rows_table(rebuilt_causal_27_rows, exclude_reused_ctrl=False)
    causal_clean_sc = score_rows_table(rebuilt_causal_27_rows, exclude_reused_ctrl=True)
    c22_sc = score_rows_table(rebuilt_causal_22_rows, exclude_reused_ctrl=False)

    # Post-hoc sensitivity excluding 2023-12-29 bout #4 (t0=674.588 s, filed 45.914 deg):
    # both clicks also fit the listener's azimuth (~133.1-133.2 deg) with rms=0.0 ms and
    # the listener's own TDOAs and regular train. Control-exclusion zone (+/-30 s) kept fixed.
    def drop_dec29_bout4(rows_in: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [
            r for r in rows_in
            if not (
                r["role"] == "holdout"
                and r["date"] == "2023-12-29"
                and r["t0"] is not None
                and abs(float(r["t0"]) - 674.588) < 1e-2
            )
        ]

    frozen_nob4_rows = drop_dec29_bout4(rebuilt_frozen_rows)
    causal_nob4_rows = drop_dec29_bout4(rebuilt_causal_27_rows)
    c22_nob4_rows = drop_dec29_bout4(rebuilt_causal_22_rows)
    frozen_nob4_sc = score_rows_table(frozen_nob4_rows, exclude_reused_ctrl=False)
    frozen_nob4_clean_sc = score_rows_table(frozen_nob4_rows, exclude_reused_ctrl=True)
    causal_nob4_sc = score_rows_table(causal_nob4_rows, exclude_reused_ctrl=False)
    causal_nob4_clean_sc = score_rows_table(causal_nob4_rows, exclude_reused_ctrl=True)
    c22_nob4_sc = score_rows_table(c22_nob4_rows, exclude_reused_ctrl=False)

    alt_az_summary: dict[str, Any] | None = None
    if args.alt_az_tsv.exists():
        with args.alt_az_tsv.open("r", encoding="utf-8", newline="") as fh:
            az_rows = list(csv.DictReader(fh, delimiter="\t"))
        bout_keys = {(r["date"], int(r["bout_idx"])) for r in az_rows}
        bouts_pool_alt = sorted({(r["date"], int(r["bout_idx"])) for r in az_rows if int(r["alt_pool_gt5deg_clusters"]) > 0})
        bouts_listener_hit = sorted({(r["date"], int(r["bout_idx"])) for r in az_rows if int(r["any_alt_within_6deg_listener_pool"]) > 0})
        bouts_listener_hit_nofL = sorted({(r["date"], int(r["bout_idx"])) for r in az_rows if int(r["any_alt_within_6deg_listener_nofL"]) > 0})
        alt_az_summary = {
            "n_union_bouts": len(bout_keys),
            "n_clicks": len(az_rows),
            "bouts_with_alt_pool_gt5deg": [f"{d}#{i}" for d, i in bouts_pool_alt],
            "bouts_with_alt_within_6deg_listener_pool": [f"{d}#{i}" for d, i in bouts_listener_hit],
            "bouts_with_alt_within_6deg_listener_nofL": [f"{d}#{i}" for d, i in bouts_listener_hit_nofL],
        }

    out: dict[str, Any] = {
        "rebuild_source": source_label,
        "rebuild_crosscheck": {
            "events_real_total": sum(len(r["events"]) for r in recs),
            "events_decoy_total": sum(len(r["decoy_events"]) for r in recs),
            "bouts_exact_match": len(rebuilt_bouts),
            "frozen_rows_exact_match": len(rebuilt_frozen_rows),
            "causal_rows_exact_match": len(rebuilt_causal_27_rows),
        },
        "window_durations": {
            "holdout_seconds": ho_secs,
            "holdout_minutes": round(ho_secs / 60.0, 2),
            "dev_seconds": dev_secs,
            "dev_minutes": round(dev_secs / 60.0, 2),
        },
        "bouts_table_audit": summarize_bouts(rebuilt_bouts),
        "frozen_overlap_audit": overlap_audit_rows(rebuilt_frozen_rows),
        "frozen_primary_rebuilt": strip_internals(frozen_sc),
        "frozen_excl_reused_ctrl": {
            "n_ctrl_rows": frozen_clean_sc["n_ctrl_rows"],
            "primary": frozen_clean_sc["primary"],
        },
        "posthoc_causal_t1_plus_2p7_rebuilt": strip_internals(causal_sc),
        "posthoc_causal_t1_plus_2p7_excl_reused_ctrl": {
            "n_ctrl_rows": causal_clean_sc["n_ctrl_rows"],
            "primary": causal_clean_sc["primary"],
        },
        "posthoc_causal_t1_plus_2p2_primary": c22_sc["primary"],
        "alt_az_audit_summary": alt_az_summary,
        "frozen_excl_dec29_bout4": {
            **strip_internals(frozen_nob4_sc),
            "excl_reused_ctrl_primary": frozen_nob4_clean_sc["primary"],
        },
        "posthoc_causal_t1_plus_2p7_excl_dec29_bout4": {
            **strip_internals(causal_nob4_sc),
            "excl_reused_ctrl_primary": causal_nob4_clean_sc["primary"],
        },
        "posthoc_causal_t1_plus_2p2_excl_dec29_bout4": {
            "primary": c22_nob4_sc["primary"],
            "power_calibration": c22_nob4_sc["power_calibration"],
        },
    }

    if not args.skip_shifts:
        recs_nob4 = copy.deepcopy(recs)
        for rec in recs_nob4:
            if rec["date"] == "2023-12-29":
                rec["events"] = [
                    e for e in rec["events"]
                    if not (abs(e["t"] - 674.588) < 1e-3 or abs(e["t"] - 679.0855) < 1e-3)
                ]
        out["frozen_p_shift_corrected"] = run_shift_null_like_for_like(
            recs, frozen_sc, lag_after_t1=0.5, use_first2_az=False,
        )
        out["posthoc_causal_t1_plus_2p7_p_shift"] = run_shift_null_like_for_like(
            recs, causal_sc, lag_after_t1=2.7, use_first2_az=True,
        )
        out["posthoc_causal_t1_plus_2p2_p_shift"] = run_shift_null_like_for_like(
            recs, c22_sc, lag_after_t1=2.2, use_first2_az=True,
        )
        out["frozen_excl_dec29_bout4_p_shift_unchanged_pool"] = run_shift_null_like_for_like(
            recs, frozen_nob4_sc, lag_after_t1=0.5, use_first2_az=False,
        )
        out["frozen_excl_dec29_bout4_p_shift_bout4_removed"] = run_shift_null_like_for_like(
            recs_nob4, frozen_nob4_sc, lag_after_t1=0.5, use_first2_az=False,
        )
        out["posthoc_causal_t1_plus_2p7_excl_dec29_bout4_p_shift_unchanged_pool"] = run_shift_null_like_for_like(
            recs, causal_nob4_sc, lag_after_t1=2.7, use_first2_az=True,
        )
        out["posthoc_causal_t1_plus_2p7_excl_dec29_bout4_p_shift_bout4_removed"] = run_shift_null_like_for_like(
            recs_nob4, causal_nob4_sc, lag_after_t1=2.7, use_first2_az=True,
        )

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
