#!/usr/bin/env python3
"""Fast (<5 s) offline replay of T-1425 DCLDE 2015 (SDCLDE15) pace-coupling scores.

Reads only the committed derived TSV tables (no raw audio or network access required):
  - experiments/dclde15-pace-coupling-rows.tsv (derived 10-s forecasting rows)
  - experiments/dclde15-pace-coupling-bins.tsv (derived 10-s binned log-ICI series r_a, r_b)

Replays:
  - Primary LODO score, matched future-cue placebo, and all sensitivities
    (no_veto, strict_veto_4, |dIPI| >= 0.3 ms, reverse B->A, conc >= 0.40, v1 conc >= 0.60)
  - True dominant-date drop refit (refitting LODO without 2012-12-12) alongside the
    frozen v2 scorer's un-refitted fold-average bug
  - Date-level bootstrap 95% CI (2,000 draws, seed 20261222)
  - Exact 500-draw within-segment circular-shift null (>= 60 s, seed 20261222) from bins.tsv
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

RIDGE_LAMBDA = 1.0
MIN_ROWS_PER_DATE = 10
N_BOOT = 2000
N_SHIFTS = 500
MIN_SHIFT_BINS = 6
SEED = 20261222


def fit_ridge_std(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mu_y = float(np.mean(y_tr))
    mu_x = np.mean(X_tr, axis=0)
    sd_x = np.std(X_tr, axis=0)
    sd_x = np.where(sd_x < 1e-12, 1.0, sd_x)
    Xs = (X_tr - mu_x) / sd_x
    Xt = (X_te - mu_x) / sd_x
    w = np.linalg.solve(Xs.T @ Xs + RIDGE_LAMBDA * np.eye(Xs.shape[1]), Xs.T @ (y_tr - mu_y))
    return mu_y + Xt @ w, w


def lodo_score(rows: list[dict], cue_col: str) -> dict:
    by_date: dict[str, list[dict]] = {}
    for r in rows:
        by_date.setdefault(r["date_utc"], []).append(r)
    dates = sorted(d for d, rs in by_date.items() if len(rs) >= MIN_ROWS_PER_DATE)
    if len(dates) < 2:
        return {
            "dates": len(dates),
            "rows": 0,
            "raw_rows": sum(len(by_date[d]) for d in dates),
            "mse_base": float("nan"),
            "mse_full": float("nan"),
            "dmse": float("nan"),
            "rel": float("nan"),
            "pos_beta": 0,
            "by_date": {},
        }
    per_date = {}
    pos_beta = 0
    total = 0
    for td in dates:
        tr = [r for d in dates if d != td for r in by_date[d]]
        te = by_date[td]
        Xb_tr = np.array([[float(r["dlog_ici_B_prev"]), float(r["log_ici_B_prev"])] for r in tr])
        Xb_te = np.array([[float(r["dlog_ici_B_prev"]), float(r["log_ici_B_prev"])] for r in te])
        Xf_tr = np.array([[float(r["dlog_ici_B_prev"]), float(r["log_ici_B_prev"]), float(r[cue_col])] for r in tr])
        Xf_te = np.array([[float(r["dlog_ici_B_prev"]), float(r["log_ici_B_prev"]), float(r[cue_col])] for r in te])
        y_tr = np.array([float(r["dlog_ici_B_next"]) for r in tr])
        y_te = np.array([float(r["dlog_ici_B_next"]) for r in te])
        pb, _ = fit_ridge_std(Xb_tr, y_tr, Xb_te)
        pf, wf = fit_ridge_std(Xf_tr, y_tr, Xf_te)
        mb = float(np.mean((y_te - pb) ** 2))
        mf = float(np.mean((y_te - pf) ** 2))
        if wf[2] > 0:
            pos_beta += 1
        per_date[td] = {
            "n": len(te),
            "site": te[0]["site"],
            "mse_base": mb,
            "mse_full": mf,
            "dmse": mb - mf,
            "beta_cue": float(wf[2]),
        }
        total += len(te)
    mb_all = float(np.mean([v["mse_base"] for v in per_date.values()]))
    mf_all = float(np.mean([v["mse_full"] for v in per_date.values()]))
    dmse = mb_all - mf_all
    return {
        "dates": len(dates),
        "rows": total,
        "mse_base": mb_all,
        "mse_full": mf_all,
        "dmse": dmse,
        "rel": dmse / mb_all if mb_all > 0 else float("nan"),
        "pos_beta": pos_beta,
        "by_date": per_date,
    }


def load_bins(path: Path) -> dict[str, list[tuple[dict, np.ndarray, np.ndarray]]]:
    by_key: dict[tuple[str, str, int], list] = {}
    order: list[tuple[str, str, int]] = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = (r["split"], r["file"], int(r["seg_idx"]))
            if key not in by_key:
                meta = {
                    "split": r["split"],
                    "site": r["site"],
                    "date_utc": r["date_utc"],
                    "file": r["file"],
                    "seg_idx": int(r["seg_idx"]),
                    "seg_start_s": float(r["seg_start_s"]),
                    "conc_frac": float(r["conc_frac"]),
                    "echo_veto_6": int(r["echo_veto_6"]),
                    "echo_veto_4": int(r["echo_veto_4"]),
                    "delta_ipi_ms": float(r["delta_ipi_ms"]) if r["delta_ipi_ms"] != "" else float("nan"),
                }
                by_key[key] = [meta, [], []]
                order.append(key)
            by_key[key][1].append(float(r["r_a"]) if r["r_a"] != "" else float("nan"))
            by_key[key][2].append(float(r["r_b"]) if r["r_b"] != "" else float("nan"))
    out: dict[str, list[tuple[dict, np.ndarray, np.ndarray]]] = {"DEV": [], "EVAL": []}
    for key in order:
        meta, ra, rb = by_key[key]
        out.setdefault(meta["split"], []).append((meta, np.asarray(ra, dtype=np.float64), np.asarray(rb, dtype=np.float64)))
    return out


def extract_rows_from_series(meta: dict, r_a: np.ndarray, r_b: np.ndarray) -> list[dict]:
    n = len(r_a)
    out = []
    for k in range(2, n):
        if not (np.isfinite(r_b[k]) and np.isfinite(r_b[k - 1]) and np.isfinite(r_b[k - 2]) and np.isfinite(r_a[k - 1]) and np.isfinite(r_a[k - 2])):
            continue
        out.append({
            "date_utc": meta["date_utc"],
            "site": meta["site"],
            "log_ici_B_prev": float(r_b[k - 1]),
            "dlog_ici_B_prev": float(r_b[k - 1] - r_b[k - 2]),
            "dlog_ici_B_next": float(r_b[k] - r_b[k - 1]),
            "dlog_ici_A_prev": float(r_a[k - 1] - r_a[k - 2]),
        })
    return out


def replay_shift_null(seg_series: list[tuple[dict, np.ndarray, np.ndarray]]) -> dict:
    seg_nv = [(m, ra, rb) for m, ra, rb in seg_series if m["echo_veto_6"] == 0]
    seg_sh = [(m, ra, rb) for m, ra, rb in seg_nv if len(ra) >= 2 * MIN_SHIFT_BINS + 1]
    if not seg_sh:
        return {"obs_dmse": float("nan"), "n_shifts": 0, "null_median": float("nan"), "null_p95": float("nan"), "p_shift": float("nan")}
    obs_rows = [r for m, ra, rb in seg_sh for r in extract_rows_from_series(m, ra, rb)]
    obs_dmse = lodo_score(obs_rows, "dlog_ici_A_prev")["dmse"]
    rng = np.random.default_rng(SEED)
    null_vals = []
    for _ in range(N_SHIFTS):
        rows_s = []
        for m, ra, rb in seg_sh:
            T = len(ra)
            off = int(rng.integers(MIN_SHIFT_BINS, T - MIN_SHIFT_BINS + 1))
            ra_s = np.roll(ra, off)
            rows_s.extend(extract_rows_from_series(m, ra_s, rb))
        sc = lodo_score(rows_s, "dlog_ici_A_prev")
        if math.isfinite(sc["dmse"]):
            null_vals.append(sc["dmse"])
    if not null_vals or not math.isfinite(obs_dmse):
        return {"obs_dmse": obs_dmse, "n_shifts": len(null_vals), "null_median": float("nan"), "null_p95": float("nan"), "p_shift": float("nan")}
    p_shift = float((1 + sum(1 for v in null_vals if v >= obs_dmse)) / (1 + len(null_vals)))
    return {
        "obs_dmse": obs_dmse,
        "n_shifts": len(null_vals),
        "null_median": float(np.median(null_vals)),
        "null_p95": float(np.percentile(null_vals, 95)),
        "p_shift": p_shift,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default="experiments/dclde15-pace-coupling-rows.tsv")
    ap.add_argument("--bins", default="experiments/dclde15-pace-coupling-bins.tsv")
    ap.add_argument("--posthoc-l32-rows", default="experiments/dclde15-pace-coupling-posthoc-l32-rows.tsv")
    ap.add_argument("--json-out", default="")
    args = ap.parse_args()

    with open(args.rows, newline="") as f:
        all_rows = list(csv.DictReader(f, delimiter="\t"))

    bins_by_split = load_bins(Path(args.bins)) if args.bins and Path(args.bins).exists() else {"DEV": [], "EVAL": []}

    report = {}
    for split in ("DEV", "EVAL"):
        ab = [r for r in all_rows if r["split"] == split and r["direction"] == "A_to_B"]
        ba = [r for r in all_rows if r["split"] == split and r["direction"] == "B_to_A"]
        prim = [r for r in ab if int(r["echo_veto_6"]) == 0]
        strict = [r for r in ab if int(r["echo_veto_4"]) == 0]
        ipi = [r for r in prim if r["delta_ipi_ms"] != "" and float(r["delta_ipi_ms"]) >= 0.3]
        matched = [r for r in prim if int(r["has_future_cue"]) == 1]
        ba_nv = [r for r in ba if int(r["echo_veto_6"]) == 0]
        conc40 = [r for r in prim if float(r["conc_frac"]) >= 0.40]
        conc60 = [r for r in prim if float(r["conc_frac"]) >= 0.60]

        s_prim = lodo_score(prim, "dlog_ici_A_prev")
        s_fwd = lodo_score(matched, "dlog_ici_A_prev")
        s_fut = lodo_score(matched, "dlog_ici_A_future")
        s_noveto = lodo_score(ab, "dlog_ici_A_prev")
        s_strict = lodo_score(strict, "dlog_ici_A_prev")
        s_ipi = lodo_score(ipi, "dlog_ici_A_prev")
        s_ba = lodo_score(ba_nv, "dlog_ici_A_prev")
        s_conc40 = lodo_score(conc40, "dlog_ici_A_prev")
        s_conc60 = lodo_score(conc60, "dlog_ici_A_prev")

        dom_date = ""
        dom_drop_legacy = float("nan")
        s_dom_refit = {"dates": 0, "rows": 0, "mse_base": float("nan"), "mse_full": float("nan"), "dmse": float("nan"), "rel": float("nan"), "pos_beta": 0, "by_date": {}}
        ci95 = [float("nan"), float("nan")]
        if s_prim["by_date"]:
            dom_date = max(s_prim["by_date"], key=lambda d: s_prim["by_date"][d]["n"])
            # Legacy frozen-scorer bug: averaged remaining fold scores while still trained on dom_date
            rem = [v["dmse"] for d, v in s_prim["by_date"].items() if d != dom_date]
            if rem:
                dom_drop_legacy = float(np.mean(rem))
            # True dominant-date drop: drop dom_date and refit LODO on remaining dates only
            prim_no_dom = [r for r in prim if r["date_utc"] != dom_date]
            s_dom_refit = lodo_score(prim_no_dom, "dlog_ici_A_prev")
            rng = np.random.default_rng(SEED)
            vals = np.array([v["dmse"] for v in s_prim["by_date"].values()])
            boots = np.mean(vals[rng.integers(0, len(vals), size=(N_BOOT, len(vals)))], axis=1)
            ci95 = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]

        shift_res = replay_shift_null(bins_by_split.get(split, []))

        # Post-hoc DCPP-C line 32 corrected-interval checks (EVAL only)
        posthoc_l32 = {}
        if split == "EVAL":
            # (a) Committed-bins offline mask: drop bins outside [0,1264]/[1972,2250] (Dec 11) and [605,2250] (Dec 12)
            ivs_l32 = {
                "2012-12-11": [(0.0, 1264.0), (1972.0, 2250.0)],
                "2012-12-12": [(605.0, 2250.0)],
            }
            masked_rows = []
            for m, ra, rb in bins_by_split.get("EVAL", []):
                if m["echo_veto_6"] != 0:
                    continue
                d = m["date_utc"]
                ra2, rb2 = ra.copy(), rb.copy()
                if d in ivs_l32:
                    for k in range(len(ra2)):
                        t0 = m["seg_start_s"] + k * 10.0
                        t1 = t0 + 10.0
                        if not any(t0 >= a and t1 <= b for a, b in ivs_l32[d]):
                            ra2[k] = np.nan
                            rb2[k] = np.nan
                masked_rows.extend(extract_rows_from_series(m, ra2, rb2))
            s_mask = lodo_score(masked_rows, "dlog_ici_A_prev")
            posthoc_l32["committed_bins_masked"] = {k: v for k, v in s_mask.items() if k != "by_date"}

            # (b) Direct unmodified v2 rerun on corrected segments (committed derived rows TSV)
            if args.posthoc_l32_rows and Path(args.posthoc_l32_rows).exists():
                with open(args.posthoc_l32_rows, newline="") as f:
                    ph_rows = [
                        r for r in csv.DictReader(f, delimiter="\t")
                        if r["split"] == "EVAL" and r["direction"] == "A_to_B" and int(r["echo_veto_6"]) == 0
                    ]
                s_ph = lodo_score(ph_rows, "dlog_ici_A_prev")
                ph_m = [r for r in ph_rows if int(r["has_future_cue"]) == 1]
                s_ph_fwd = lodo_score(ph_m, "dlog_ici_A_prev")
                s_ph_fut = lodo_score(ph_m, "dlog_ici_A_future")
                s_ph_nd = lodo_score([r for r in ph_rows if r["date_utc"] != "2012-12-12"], "dlog_ici_A_prev")
                s_ph_c40 = lodo_score([r for r in ph_rows if float(r["conc_frac"]) >= 0.40], "dlog_ici_A_prev")
                posthoc_l32["v2_rerun_corrected_segs"] = {
                    "primary": s_ph,
                    "matched_fwd": {k: v for k, v in s_ph_fwd.items() if k != "by_date"},
                    "matched_future": {k: v for k, v in s_ph_fut.items() if k != "by_date"},
                    "dom_drop_refit": {k: v for k, v in s_ph_nd.items() if k != "by_date"},
                    "conc_040": {k: v for k, v in s_ph_c40.items() if k != "by_date"},
                }

        report[split] = {
            "primary": s_prim,
            "matched_fwd": {k: v for k, v in s_fwd.items() if k != "by_date"},
            "matched_future": {k: v for k, v in s_fut.items() if k != "by_date"},
            "shift_null": shift_res,
            "dom_date": dom_date,
            "dom_drop_refit": s_dom_refit,
            "dom_drop_legacy_fold_avg": dom_drop_legacy,
            "boot_ci95": ci95,
            "conc_040": s_conc40,
            "conc_060_v1": {k: v for k, v in s_conc60.items() if k != "by_date"},
            "no_veto": {k: v for k, v in s_noveto.items() if k != "by_date"},
            "strict_veto_4": {k: v for k, v in s_strict.items() if k != "by_date"},
            "ipi_sep_03ms": {k: v for k, v in s_ipi.items() if k != "by_date"},
            "reverse_B_to_A": {k: v for k, v in s_ba.items() if k != "by_date"},
            "posthoc_dcpp_line32": posthoc_l32,
        }
        print(f"=== {split} OFFLINE REPLAY ===")
        print(f"  Primary (A->B, echo_veto_6=0): dates={s_prim['dates']} rows={s_prim['rows']} MSE_base={s_prim['mse_base']:.6f} MSE_full={s_prim['mse_full']:.6f} dMSE={s_prim['dmse']:.6f} rel={s_prim['rel']:.4f} pos_beta={s_prim['pos_beta']}/{s_prim['dates']}")
        print(f"  Circular-shift null (bins.tsv): obs={shift_res['obs_dmse']:.6f} n_valid={shift_res['n_shifts']}/{N_SHIFTS} med={shift_res['null_median']:.6f} p95={shift_res['null_p95']:.6f} p={shift_res['p_shift']:.4f}")
        print(f"  Matched future placebo: fwd_dMSE={s_fwd['dmse']:.6f} ({s_fwd['rel']:.4f}) vs future_dMSE={s_fut['dmse']:.6f} ({s_fut['rel']:.4f}) (n={s_fwd['rows']}, dates={s_fwd['dates']})")
        print(f"  Dominant-date drop TRUE REFIT (drop {dom_date}): dates={s_dom_refit['dates']} rows={s_dom_refit['rows']} MSE_base={s_dom_refit['mse_base']:.6f} MSE_full={s_dom_refit['mse_full']:.6f} dMSE={s_dom_refit['dmse']:+.6f} rel={s_dom_refit['rel']:+.4f} pos_beta={s_dom_refit['pos_beta']}/{s_dom_refit['dates']}")
        print(f"  Dominant-date drop legacy fold-avg bug (trained on {dom_date}): dMSE={dom_drop_legacy:.6f} | boot_ci95=[{ci95[0]:.6f}, {ci95[1]:.6f}]")
        print(f"  Concurrency >= 0.40 sensitivity: dates={s_conc40['dates']} rows={s_conc40['rows']} MSE_base={s_conc40['mse_base']:.6f} MSE_full={s_conc40['mse_full']:.6f} dMSE={s_conc40['dmse']:.6f} rel={s_conc40['rel']:.4f} pos_beta={s_conc40['pos_beta']}/{s_conc40['dates']}")
        print(f"  Concurrency >= 0.60 (v1 gate): dates={s_conc60['dates']} raw_rows={s_conc60.get('raw_rows', s_conc60['rows'])} scored_rows={s_conc60['rows']}")
        print(f"  Other sensitivities: no_veto={s_noveto['dmse']:.6f} ({s_noveto['dates']}d/{s_noveto['rows']}r) | strict4={s_strict['dmse']:.6f} ({s_strict['dates']}d/{s_strict['rows']}r) | ipi>=0.3={s_ipi['dmse']:.6f} ({s_ipi['dates']}d/{s_ipi['rows']}r) | B->A={s_ba['dmse']:.6f} ({s_ba['dates']}d/{s_ba['rows']}r)")
        if posthoc_l32:
            sm = posthoc_l32["committed_bins_masked"]
            print(f"  Post-hoc DCPP-C L32 (committed bins masked): dates={sm['dates']} rows={sm['rows']} MSE_base={sm['mse_base']:.6f} MSE_full={sm['mse_full']:.6f} dMSE={sm['dmse']:.6f} rel={sm['rel']:.4f}")
            if "v2_rerun_corrected_segs" in posthoc_l32:
                sp = posthoc_l32["v2_rerun_corrected_segs"]["primary"]
                sf = posthoc_l32["v2_rerun_corrected_segs"]["matched_fwd"]
                su = posthoc_l32["v2_rerun_corrected_segs"]["matched_future"]
                sd = posthoc_l32["v2_rerun_corrected_segs"]["dom_drop_refit"]
                sc = posthoc_l32["v2_rerun_corrected_segs"]["conc_040"]
                print(f"  Post-hoc DCPP-C L32 (unmodified v2 rerun on corrected segs): dates={sp['dates']} rows={sp['rows']} MSE_base={sp['mse_base']:.6f} MSE_full={sp['mse_full']:.6f} dMSE={sp['dmse']:.6f} rel={sp['rel']:.4f} pos_beta={sp['pos_beta']}/{sp['dates']}")
                print(f"    placebo ({sf['dates']}d/{sf['rows']}r): fwd={sf['dmse']:.6f} vs fut={su['dmse']:.6f} | dom_refit ({sd['dates']}d/{sd['rows']}r): {sd['dmse']:+.6f} ({sd['rel']:+.4f}, pos_beta={sd['pos_beta']}/{sd['dates']}) | conc>=0.40 ({sc['dates']}d/{sc['rows']}r): {sc['dmse']:.6f} ({sc['rel']:.4f})")
        for d, v in sorted(s_prim["by_date"].items()):
            print(f"    [primary] {d} ({v['site']}): n={v['n']} base={v['mse_base']:.6f} full={v['mse_full']:.6f} dMSE={v['dmse']:+.6f} beta={v['beta_cue']:+.6f}")
        for d, v in sorted(s_dom_refit["by_date"].items()):
            print(f"    [dom_refit] {d} ({v['site']}): n={v['n']} base={v['mse_base']:.6f} full={v['mse_full']:.6f} dMSE={v['dmse']:+.6f} beta={v['beta_cue']:+.6f}")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
