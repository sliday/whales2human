"""Post-hoc diagnostics for T-1400 (review follow-up and mechanism checks).

Explicitly post-hoc: computes every exploratory diagnostic reported in
theories/current/buzz-tempo-transfer.md §5 and in response to PR #1400 review,
without modifying any frozen test or decision rule in buzz_tempo_transfer.py.

Usage:
    python3 -I experiments/buzz_tempo_transfer_diagnostics.py DATA_DIR
"""

import argparse
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buzz_tempo_transfer as btt

BASE_NO_DEPTH = ("log_duration", "velocity", "log_order")


def _summary_line(label: str, res: dict, placebo: dict | None = None) -> None:
    line = (
        f"  {label}\n"
        f"    n={res['n_events']}/{res['n_groups']}  "
        f"eqMSE {res['eq_base']:.6f}->{res['eq_full']:.6f}  "
        f"gain={res['eq_gain']:+.6f} ({res['rel_pct']:+.2f}%)  "
        f"ev_gain={res['ev_gain']:+.6f}  "
        f"wins={res['wins']}/{res['n_groups']}\n"
        f"    slope_raw={res['rate_slope_raw']:+.6f}  "
        f"95% CI abs=[{res['boot_ci'][0]:+.6f}, {res['boot_ci'][1]:+.6f}]  "
        f"rel=[{res['boot_rel_ci'][0]:+.2f}%, {res['boot_rel_ci'][1]:+.2f}%]  "
        f"L1O=[{res['l1o_range'][0]:+.6f}, {res['l1o_range'][1]:+.6f}]  "
        f"rot_p={res['rot_p']:.4f}"
    )
    if placebo is not None:
        line += (
            f"\n    placebo (n={placebo['n_pairs']}/{placebo['n_groups']}): "
            f"fwd={placebo['gain_fwd']:+.6f} vs bwd={placebo['gain_bwd']:+.6f}  "
            f"Delta={placebo['delta_fwd_bwd']:+.6f} "
            f"[{placebo['delta_ci'][0]:+.6f}, {placebo['delta_ci'][1]:+.6f}]"
        )
    print(line)


def _dist_line(label: str, vals: list[float]) -> None:
    a = np.array([v for v in vals if math.isfinite(v)], dtype=float)
    q25, q50, q75 = np.percentile(a, [25, 50, 75])
    print(f"  {label:36s} n={len(a):4d}  med={q50:7.3f}  IQR=[{q25:7.3f}, {q75:7.3f}]  mean={a.mean():7.3f}")


def _load_azores_all_buzz_spans(mat_path: Path) -> dict[int, list[tuple[float, float]]]:
    """Load ALL 108 annotated buzz intervals [buzz_start, buzz_end] per dive (no exclusions)."""
    w_dives = loadmat(mat_path, simplify_cells=True)["whale"]
    spans: dict[int, list[tuple[float, float]]] = defaultdict(list)
    total = 0
    for w in w_dives:
        dive_no = int(w["dive_no"])
        bs = np.asarray(w["buzz_start"], dtype=float).ravel()
        be = np.asarray(w["buzz_end"], dtype=float).ravel()
        ok = np.isfinite(bs) & np.isfinite(be)
        for a, b in zip(bs[ok], be[ok], strict=True):
            spans[dive_no].append((float(a), float(b)))
            total += 1
    assert total == 108, f"Expected 108 annotated buzz spans, got {total}"
    return spans


def run_diagnostics(data_dir: Path) -> None:
    paths = btt.verify_all_inputs(data_dir)
    print("SHA-256 verification passed for all 8 pinned inputs.")

    dswp, ceti, clicks_arr = btt.load_s590z(paths)
    no_all, _ = btt.load_norway(paths)
    az_ann, az_streams, _ = btt.load_azores(paths)
    az_all_spans = _load_azores_all_buzz_spans(paths["S744A/sw17_196a_data.mat"])

    # 1. Cross-collection distributions & DSWP rate metric comparisons
    print("\n=== 1. CROSS-COLLECTION DISTRIBUTIONS & DSWP RATE METRICS ===")
    tr_d = btt._eligible(dswp, btt.BASE_T590 + ("log_rate_med",))
    tr_d_b05 = btt._eligible(dswp, btt.BASE_HARM + ("log_rate_med", "log_rate_bin05"))
    te_c = btt._eligible(ceti, btt.BASE_T590 + ("log_rate_med",))
    no_p = btt._eligible(no_all, btt.BASE_HARM + ("log_rate_bin05",))
    no_rm = btt._eligible(no_all, btt.BASE_HARM + ("log_rate_rmax",))

    for name, rows, rk in [
        ("DSWP median_click_rate_hz", tr_d, "log_rate_med"),
        ("DSWP bin05 rate (Hz)", tr_d_b05, "log_rate_bin05"),
        ("DSWP max_click_rate_hz", tr_d, "log_rate_max"),
        ("CETI 2024 median_click_rate_hz", te_c, "log_rate_med"),
        ("Norway bin05 rate (Hz)", no_p, "log_rate_bin05"),
        ("Norway rMax (Hz)", no_rm, "log_rate_rmax"),
        ("Azores annotated med rate (Hz)", az_ann, "log_rate_med"),
    ]:
        _dist_line(name, [math.exp(r[rk]) for r in rows])
    for name, rows in [("DSWP", tr_d), ("CETI 2024", te_c), ("Norway", no_p), ("Azores ann", az_ann)]:
        _dist_line(f"{name} pause (s)", [r["pause"] for r in rows])

    for r in tr_d_b05:
        t = clicks_arr[r["event_id"]]
        r["log_rate_mean"] = math.log((len(t) - 1) / r["duration"])
    print(
        f"  DSWP Pearson r(log_rate_med, log_rate_bin05) = "
        f"{np.corrcoef([r['log_rate_med'] for r in tr_d_b05], [r['log_rate_bin05'] for r in tr_d_b05])[0, 1]:.4f}"
    )
    print(
        f"  DSWP Pearson r(log_rate_med, log_rate_max)   = "
        f"{np.corrcoef([r['log_rate_med'] for r in tr_d_b05], [r['log_rate_max'] for r in tr_d_b05])[0, 1]:.4f}"
    )
    print(
        f"  DSWP Pearson r(log_rate_med, log_rate_mean)  = "
        f"{np.corrcoef([r['log_rate_med'] for r in tr_d_b05], [r['log_rate_mean'] for r in tr_d_b05])[0, 1]:.4f}"
    )

    # 2. Review Point 1: Norway peak-rate without zero pauses + Simpson's decomposition
    print("\n=== 2. NORWAY PEAK-RATE SENSITIVITIES & WITHIN/BETWEEN-DIVE DECOMPOSITION ===")
    tr_dswp_max = [dict(r, log_rate_peak=r["log_rate_max"]) for r in btt._eligible(dswp, btt.BASE_HARM + ("log_rate_max",))]
    no_max_nz = [dict(r, log_rate_peak=r["log_rate_rmax"]) for r in no_rm if r["pause"] > 0.0]
    res_s5_nz = btt.evaluate_transfer(tr_dswp_max, no_max_nz, btt.BASE_HARM, "log_rate_peak", "group", "ind", "dive")
    pl_s5_nz = btt.evaluate_time_reversed_placebo(tr_dswp_max, no_max_nz, btt.BASE_HARM, "log_rate_peak", "group", "ind")
    _summary_line("S5 without pausedurl == 0 (DSWP max_rate -> Norway rMax, pause > 0)", res_s5_nz, pl_s5_nz)

    no_max_rc = [
        dict(r, log_rate_peak=r["log_rate_rmax"])
        for r in btt._eligible(no_all, btt.BASE_HARM + ("log_rate_rmax",), target_key="rc_pause")
    ]
    res_s5_rc = btt.evaluate_transfer(
        tr_dswp_max, no_max_rc, btt.BASE_HARM, "log_rate_peak", "group", "ind", "dive",
        target_key="rc_pause", train_target_key="pause",
    )
    _summary_line("S5 on S299R true next valid RC delay (DSWP max_rate -> Norway rMax)", res_s5_rc)

    res_no_loo_rmax = btt.evaluate_loo(no_rm, btt.BASE_HARM, "log_rate_rmax", "ind", "dive")
    pl_no_loo_rmax = btt.evaluate_time_reversed_placebo(None, no_rm, btt.BASE_HARM, "log_rate_rmax", "ind", "ind")
    _summary_line("Within-Norway LOO (BASE_HARM + log_rate_rmax)", res_no_loo_rmax, pl_no_loo_rmax)

    no_s2 = btt._eligible(no_all, btt.BASE_HARM + ("log_rate_bin05",), target_key="rc_pause")
    res_no_s2_loo = btt.evaluate_loo(no_s2, btt.BASE_HARM, "log_rate_bin05", "ind", "dive", target_key="rc_pause")
    _summary_line("Within-Norway LOO on S299R true RC pause (bin05)", res_no_s2_loo)

    for feat, rows in [("log_rate_bin05", no_p), ("log_rate_rmax", no_rm)]:
        by_dive = defaultdict(list)
        for r in rows:
            by_dive[r["dive"]].append(r)
        wd_x, wd_y, bd_x, bd_y = [], [], [], []
        for seq in by_dive.values():
            xs = np.array([r[feat] for r in seq])
            ys = np.array([math.log1p(r["pause"]) for r in seq])
            bd_x.append(xs.mean())
            bd_y.append(ys.mean())
            if len(seq) >= 2:
                wd_x.extend((xs - xs.mean()).tolist())
                wd_y.extend((ys - ys.mean()).tolist())
        r_pool = float(np.corrcoef([r[feat] for r in rows], [math.log1p(r["pause"]) for r in rows])[0, 1])
        r_bd = float(np.corrcoef(bd_x, bd_y)[0, 1])
        r_wd = float(np.corrcoef(wd_x, wd_y)[0, 1])
        print(
            f"  Norway {feat:14s}: r_pooled={r_pool:+.4f}, "
            f"r_between_dive={r_bd:+.4f} ({len(bd_x)} dives), "
            f"r_within_dive={r_wd:+.4f} ({len(wd_x)} events)"
        )

    # 3. Review Points 2 & 5: DSWP all-pause retro LOO, depth-free online check, prior pause, and W020 audit
    print("\n=== 3. DSWP ALL-PAUSE RETRO LOO, DEPTH-FREE ONLINE, PRIOR PAUSE & W020 ===")
    res_retro_all = btt.evaluate_loo(tr_d, btt.BASE_T590, "log_rate_med", "group", "dive")
    pl_retro_all = btt.evaluate_time_reversed_placebo(None, tr_d, btt.BASE_T590, "log_rate_med", "group", "group")
    _summary_line("DSWP Retrospective LOO on ALL pauses (BASE_T590 + log_rate_med)", res_retro_all, pl_retro_all)

    tr_d_no_w20 = [r for r in tr_d if r["group"] != "W020"]
    res_retro_no_w20 = btt.evaluate_loo(tr_d_no_w20, btt.BASE_T590, "log_rate_med", "group", "dive")
    _summary_line("DSWP Retrospective LOO on ALL pauses excluding W020 (19 whales)", res_retro_no_w20)

    on_50, _ = btt.build_dswp_online(dswp, clicks_arr, g_buzz=0.25, k_min=10, tau=0.50)
    res_no_depth = btt.evaluate_loo(on_50, BASE_NO_DEPTH, "log_rate_on", "group", "dive")
    pl_no_depth = btt.evaluate_time_reversed_placebo(None, on_50, BASE_NO_DEPTH, "log_rate_on", "group", "group")
    _summary_line("DSWP Online (tau=0.50 s) DROPPING avg_depth_m (depth look-ahead check)", res_no_depth, pl_no_depth)

    for r in on_50:
        r["prior_log_pause"] = math.log1p(r["prior_pause"]) if math.isfinite(r["prior_pause"]) and r["prior_pause"] >= 0 else math.nan
    on_50_pr = btt._eligible(on_50, btt.BASE_T590 + ("prior_log_pause", "log_rate_on"))
    res_on_pr = btt.evaluate_loo(on_50_pr, btt.BASE_T590 + ("prior_log_pause",), "log_rate_on", "group", "dive")
    _summary_line("DSWP Online (tau=0.50 s) controlling for prior_log_pause", res_on_pr)

    # W020 leverage across tau = 0.30, 0.50, 1.00
    w20 = [r for r in dswp if r["group"] == "W020"]
    oth = [r for r in dswp if r["group"] != "W020"]
    print(
        f"  W020 (D030, n={len(w20)}, {len({r['dive'] for r in w20})} dives): "
        f"rate med={np.nanmedian([math.exp(r['log_rate_med']) for r in w20 if math.isfinite(r['log_rate_med'])]):.2f} Hz "
        f"(max {np.nanmax([math.exp(r['log_rate_med']) for r in w20 if math.isfinite(r['log_rate_med'])]):.2f}), "
        f"pause med={np.nanmedian([r['pause'] for r in w20]):.3f} s (p90={np.nanpercentile([r['pause'] for r in w20], 90):.3f} s) | "
        f"other 19 whales rate med={np.nanmedian([math.exp(r['log_rate_med']) for r in oth if math.isfinite(r['log_rate_med'])]):.2f} Hz"
    )
    for tau_v in (0.30, 0.50, 1.00):
        on_t, _ = btt.build_dswp_online(dswp, clicks_arr, g_buzz=0.25, k_min=10, tau=tau_v)
        res_t = btt.evaluate_loo(on_t, btt.BASE_T590, "log_rate_on", "group", "dive")
        w20_n, w20_b, w20_f, w20_g = res_t["per_group"]["W020"]
        without_w20 = (res_t["eq_gain"] * 20 - w20_g) / 19
        print(
            f"  tau={tau_v:.2f} s: all20={res_t['eq_gain']:+.6f} ({res_t['rel_pct']:+.2f}%) | "
            f"W020(n={w20_n})={w20_g:+.6f} (base={w20_b:.4f}) | other 19 whales={without_w20:+.6f}"
        )

    # 4. Review Point 3: Exact Azores blind trigger interval overlap with ALL 108 annotated buzzes + g_buzz=0.10 s
    print("\n=== 4. AZORES BLIND ONLINE OVERLAP AUDIT (ALL 108 BUZZ SPANS) & g_buzz=0.10 s ===")
    for gb in (0.25, 0.10):
        on_d_g, _ = btt.build_dswp_online(dswp, clicks_arr, g_buzz=gb, k_min=10, tau=0.50)
        az_on_g, az_rec_g = btt.build_azores_blind_online(az_streams, g_buzz=gb, k_min=10, tau=0.50)

        # Interval overlap of trigger's observed fast click span [t_start, t_last] with ANY of the 108 [buzz_start, buzz_end]
        ov_rows, non_ov_rows = [], []
        for r in az_on_g:
            t_last = r["t_fire"] - 0.50
            spans = az_all_spans.get(r["dive"], [])
            if any(r["t_start"] <= be and t_last >= bs for bs, be in spans):
                ov_rows.append(r)
            else:
                non_ov_rows.append(r)
        print(
            f"\n  Azores blind online (g_buzz={gb:.2f} s): recon={dict(az_rec_g)} | "
            f"interval overlap [t_start, t_last] with all 108 buzzes: "
            f"{len(ov_rows)}/{len(az_on_g)} overlap, {len(non_ov_rows)}/{len(az_on_g)} no overlap"
        )
        if ov_rows:
            _dist_line(f"  g={gb:.2f}s overlapping rate_on (Hz)", [math.exp(r["log_rate_on"]) for r in ov_rows])
        if non_ov_rows:
            _dist_line(f"  g={gb:.2f}s non-overlapping rate_on (Hz)", [math.exp(r["log_rate_on"]) for r in non_ov_rows])

        res_zs_g = btt.evaluate_transfer(on_d_g, az_on_g, btt.BASE_HARM, "log_rate_on", "group", "dive", "dive")
        res_loo_g = btt.evaluate_loo(az_on_g, btt.BASE_HARM, "log_rate_on", "dive", "dive")
        _summary_line(f"Azores blind zero-shot (g_buzz={gb:.2f} s)", res_zs_g)
        _summary_line(f"Azores blind within-Azores LOO (g_buzz={gb:.2f} s)", res_loo_g)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data_dir", type=Path, help="External directory holding pinned inputs")
    args = ap.parse_args()
    run_diagnostics(args.data_dir)


if __name__ == "__main__":
    main()
