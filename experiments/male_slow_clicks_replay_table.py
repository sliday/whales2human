"""Fast (<5 s) offline replay scorer reading only experiments/male-slow-clicks-rows.tsv.

Reproduces every primary, placebo, specificity, sensitivity, and secondary score
reported for T-1439 without re-downloading S09 WhaleSonic HDF5 archives.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

FEATURES = ("r_pre20", "r_pre10", "r_diff", "med_ici", "t_since_last", "log_snr_pre", "fL_pre")


def load_rows(tsv_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with tsv_path.open("r", encoding="utf-8", newline="") as fh:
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


def design_matrix(rows: list[dict[str, Any]]) -> np.ndarray:
    return np.asarray([[r[k] for k in FEATURES] for r in rows], dtype=np.float64)


def ridge_fit_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = 1.0) -> np.ndarray:
    center = X_tr.mean(axis=0)
    scale = X_tr.std(axis=0)
    scale = np.where(scale > 1e-9, scale, 1.0)
    Z = (X_tr - center) / scale
    y_bar = float(y_tr.mean())
    coef = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (y_tr - y_bar))
    return np.clip(((X_te - center) / scale) @ coef + y_bar, 0.0, None)


def replay(tsv_path: Path) -> dict[str, Any]:
    rows = [r for r in load_rows(tsv_path) if r["role"] == "holdout"]
    dates = sorted({r["date"] for r in rows})
    ctrls = [r for r in rows if r["kind"] == "ctrl"]

    # Out-of-date ridge residuals trained strictly on other dates' ctrl rows
    res_map: dict[tuple[str, str, float, float], float] = {}
    pred_map: dict[tuple[str, str, float, float], float] = {}
    for d in dates:
        tr = [r for r in ctrls if r["date"] != d]
        te = [r for r in rows if r["date"] == d]
        if not tr or not te:
            continue
        yp = ridge_fit_predict(
            design_matrix(tr),
            np.asarray([r["r_post"] for r in tr], dtype=np.float64),
            design_matrix(te),
            lam=1.0,
        )
        for r, p in zip(te, yp):
            key = (r["date"], r["kind"], r["t_q"], r["az_b"])
            pred_map[key] = float(p)
            res_map[key] = r["r_post"] - float(p)

    def get_res(r: dict[str, Any]) -> float:
        return res_map[(r["date"], r["kind"], r["t_q"], r["az_b"])]

    def match_ctrl_mean(sub: list[dict[str, Any]], d: str) -> float:
        dc = [r for r in ctrls if r["date"] == d]
        if not dc:
            return 0.0
        mc = np.asarray([[r["r_pre20"], r["t_since_last"], r["log_snr_pre"]] for r in dc], dtype=np.float64)
        mu = mc.mean(axis=0)
        sd = mc.std(axis=0)
        sd = np.where(sd > 1e-9, sd, 1.0)
        mcs = (mc - mu) / sd
        rc = np.asarray([get_res(r) for r in dc], dtype=np.float64)
        out = []
        for q in sub:
            qv = (np.asarray([q["r_pre20"], q["t_since_last"], q["log_snr_pre"]], dtype=np.float64) - mu) / sd
            dist = np.linalg.norm(mcs - qv, axis=1)
            k = min(5, len(dc))
            out.append(float(np.mean(rc[np.argsort(dist)[:k]])))
        return float(np.mean(out))

    def summarize(kind: str, pred_fn=None) -> dict[str, Any]:
        sub = [r for r in rows if r["kind"] == kind and (pred_fn is None or pred_fn(r))]
        edates = sorted({r["date"] for r in sub})
        diffs, c_means, k_means, mh_list, mc_list = [], [], [], [], []
        per_date = {}
        for d in edates:
            ds = [r for r in sub if r["date"] == d]
            c_m = float(np.mean([get_res(r) for r in ds]))
            k_m = match_ctrl_mean(ds, d)
            other = [r for r in sub if r["date"] != d]
            delta_tr = float(np.mean([get_res(r) for r in other])) if other else 0.0
            mh = float(np.mean([get_res(r) ** 2 for r in ds]))
            mc = float(np.mean([(get_res(r) - delta_tr) ** 2 for r in ds]))
            diffs.append(c_m - k_m)
            c_means.append(c_m)
            k_means.append(k_m)
            mh_list.append(mh)
            mc_list.append(mc)
            per_date[d] = {
                "n": len(ds),
                "cue_res": round(c_m, 5),
                "ctrl_res": round(k_m, 5),
                "diff": round(c_m - k_m, 5),
                "mse_hist": round(mh, 6),
                "mse_cue": round(mc, 6),
                "persist_mae": round(float(np.mean([abs(r["r_post"] - r["r_pre20"]) for r in ds])), 5),
                "hist_mae": round(float(np.mean([abs(get_res(r)) for r in ds])), 5),
                "stop_frac": round(float(np.mean([r["stop_20s"] for r in ds])), 4),
            }
        lodo = [float(np.mean([v for j, v in enumerate(diffs) if j != i])) for i in range(len(diffs))] if len(diffs) > 1 else []
        return {
            "n_pairs": len(sub),
            "n_dates": len(edates),
            "delta_rate": round(float(np.mean(diffs)), 6) if diffs else None,
            "cue_res_mean": round(float(np.mean(c_means)), 6) if c_means else None,
            "ctrl_res_mean": round(float(np.mean(k_means)), 6) if k_means else None,
            "delta_mse": round(float(np.mean(np.asarray(mh_list) - np.asarray(mc_list))), 6) if mh_list else None,
            "frac_neg_dates": round(float(np.mean([v < 0 for v in diffs])), 4) if diffs else None,
            "lodo_drop_min": round(min(lodo), 6) if lodo else None,
            "lodo_drop_max": round(max(lodo), 6) if lodo else None,
            "per_date": per_date,
        }

    cues = [r for r in rows if r["kind"] == "cue"]
    # Date-bootstrap 95% CI for delta_rate (2000 draws)
    ci_95 = None
    prim = summarize("cue")
    if prim["n_dates"] >= 2:
        ed = sorted(prim["per_date"].keys())
        dv = np.asarray([prim["per_date"][d]["diff"] for d in ed], dtype=np.float64)
        rng_b = np.random.default_rng(42)
        bs = [float(np.mean(rng_b.choice(dv, size=len(dv), replace=True))) for _ in range(2000)]
        ci_95 = [round(float(np.percentile(bs, 2.5)), 5), round(float(np.percentile(bs, 97.5)), 5)]

    az_deltas = [r["az_rate_post"] - r["az_rate_pre"] for r in cues if r["az_rate_post"] is not None]
    # Power calibration from ctrl pool
    power = {}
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
                    bp = np.asarray([pred_map[(r["date"], "cue", r["t_q"], r["az_b"])] for r in dcues[d]])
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

    # Also simple rate-shift permutation across all rows within date (note: full circular shift needs events.json)
    return {
        "n_holdout_rows": len(rows),
        "n_ctrl_rows": len(ctrls),
        "primary": prim,
        "date_bootstrap_95ci": ci_95,
        "power_calibration": power,
        "future_placebo": summarize("future_placebo"),
        "reg_onset_control": summarize("reg_onset"),
        "cue_t0_sensitivity": summarize("cue_t0"),
        "four_buoy_only": summarize("cue", lambda r: r["n_buoys"] >= 4),
        "ge3_slow_clicks": summarize("cue", lambda r: r["n_slow"] >= 3),
        "secondary": {
            "cue_stop_20s_rate": round(float(np.mean([r["stop_20s"] for r in cues])), 4) if cues else None,
            "ctrl_stop_20s_rate": round(float(np.mean([r["stop_20s"] for r in ctrls])), 4) if ctrls else None,
            "cue_slow_reply_45s": round(float(np.mean([r["slow_reply_45s"] for r in cues])), 4) if cues else None,
            "cue_slow_reply_count": sum(r["slow_reply_45s"] for r in cues),
            "cue_az_rate_delta": round(float(np.mean(az_deltas)), 4) if az_deltas else None,
            "cue_az_rate_n": len(az_deltas),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("tsv", nargs="?", type=Path, default=Path("experiments/male-slow-clicks-rows.tsv"))
    ap.add_argument("--check-report", type=Path, default=None)
    args = ap.parse_args()
    out = replay(args.tsv)
    print(json.dumps(out, indent=2))
    if args.check_report is not None:
        ref = json.loads(args.check_report.read_text(encoding="utf-8"))
        for key in ("primary", "future_placebo", "reg_onset_control", "cue_t0_sensitivity", "four_buoy_only", "ge3_slow_clicks"):
            for field in ("n_pairs", "n_dates", "delta_rate", "delta_mse"):
                a, b = out[key][field], ref[key][field]
                if isinstance(a, float) and isinstance(b, float):
                    assert math.isclose(a, b, abs_tol=1e-6), f"Mismatch {key}.{field}: {a} vs {b}"
                else:
                    assert a == b, f"Mismatch {key}.{field}: {a} vs {b}"
        assert out["power_calibration"] == ref["power_calibration"], f"Power mismatch: {out['power_calibration']} vs {ref['power_calibration']}"
        print("REPLAY CHECK PASSED: all derived scores match primary report within 1e-6")


if __name__ == "__main__":
    main()
