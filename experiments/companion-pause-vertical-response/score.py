#!/usr/bin/env python3
"""Primary scorer for T-2579: Does a companion's foraging pause / buzz silence
predict a paired whale's next 30-second vertical movement?

Implements experiments/companion-pause-vertical-response/plan.md verbatim on S429C,
using the exact-run shared-click filter from experiments/next_click.py.

Run from repo root:
  python3 -I experiments/companion-pause-vertical-response/score.py --self-test
  python3 -I experiments/companion-pause-vertical-response/score.py --data-dir "$D" --out results.json
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CLALL_SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"

PAIRS = [
    ("sw14_119a", "sw14_119b", 1870.17, "2014-04-29"),
    ("sw15_061b", "sw15_061c", 3833.84, "2015-03-02"),
    ("sw15_078a", "sw15_078b", 1224.22, "2015-03-19"),
    ("sw15_078a", "sw15_078c", 2466.84, "2015-03-19"),
    ("sw15_078c", "sw15_078d", 586.55, "2015-03-19"),
    ("sw15_090a", "sw15_090b", 1449.72, "2015-03-31"),
    ("sw15_091a", "sw15_091b", 2011.47, "2015-04-01"),
    ("sw18_140a", "sw18_140b", 2093.46, "2018-05-20"),
    ("sw19_241a", "sw19_241b", 4230.11, "2019-08-29"),
    ("sw21_215a", "sw21_215b", 13570.05, "2021-08-03"),
]

SKIP_078C = 16346.25
BIN_S = 30.0
PAUSE_THR_S = 5.0
RIDGE_LAMBDA = 1.0
BOOT_N = 10000
SHIFT_N = 500
SEED = 20261224
BASE_COLS = ["dz_B", "abs_dz_B", "med_z_B", "med_log_ici_B", "pause_B"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_clicks(clall_path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    got = sha256_file(clall_path)
    if got != CLALL_SHA256:
        raise ValueError(f"SHA-256 mismatch for clall.txt: got {got}")
    need = {a for a, _, _, _ in PAIRS} | {b for _, b, _, _ in PAIRS}
    raw: dict[str, list[tuple[float, float]]] = {t: [] for t in need}
    with clall_path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) >= 4:
                t = p[2].strip('"')
                if t in raw:
                    raw[t].append((float(p[1]), float(p[3]) if p[3] != "NA" else math.nan))
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for t, rows in raw.items():
        rows.sort(key=lambda r: r[0])
        arr = np.asarray(rows, dtype=np.float64)
        _, idx = np.unique(arr[:, 0], return_index=True)
        out[t] = (arr[idx, 0], arr[idx, 1])
    return out


def shared_runs_mask(x: np.ndarray, y: np.ndarray, run: int = 4, tol: float = 0.002, near: float = 2.5) -> np.ndarray:
    """Clicks of x in a run of `run` consecutive gaps matched on y within `tol` s and `near` s (experiments/next_click.py)."""
    hit = np.zeros(len(x), dtype=bool)
    if len(x) <= run or len(y) <= run:
        return hit
    gx, gy = np.diff(x), np.diff(y)
    i = np.arange(len(gx) - run + 1)
    first = np.searchsorted(y, x[i])
    for step in range(-9, 10):
        j = first + step
        ok = (j >= 0) & (j + run <= len(gy))
        a, b = i[ok], j[ok]
        m = np.abs(x[a] - y[b]) < near
        for q in range(run):
            m &= np.abs(gx[a + q] - gy[b + q]) < tol
        for q in range(run + 1):
            hit[a[m] + q] = True
    return hit


def bin_features(ts: np.ndarray, zs: np.ndarray, t0: float, n_bins: int) -> tuple[dict[int, tuple], dict[int, tuple]]:
    """Return (listener_feats, sender_feats) per 30 s bin k."""
    l_feats: dict[int, tuple] = {}
    s_feats: dict[int, tuple] = {}
    starts = np.searchsorted(ts, t0 + np.arange(n_bins + 1) * BIN_S, side="left")
    for k in range(n_bins):
        i0, i1 = int(starts[k]), int(starts[k + 1])
        n = i1 - i0
        if n < 2:
            continue
        w, zw = ts[i0:i1], zs[i0:i1]
        if np.any(np.isnan(zw)):
            continue
        g = np.diff(w)
        p_sum = float(np.sum(g[g >= PAUSE_THR_S]))
        p_frac = min(1.0, p_sum / BIN_S)
        has_p = 1.0 if p_sum > 0.0 else 0.0
        s_feats[k] = (p_frac, has_p)

        if n >= 6 and (w[-1] - w[0]) >= 10.0:
            reg = g[(g >= 0.25) & (g <= 2.50)]
            if len(reg) >= 4:
                dz = float((zw[-1] - zw[0]) / (w[-1] - w[0]))
                med_z = float(np.median(zw))
                med_lg = float(np.median(np.log(reg)))
                l_feats[k] = (dz, abs(dz), med_z, med_lg, p_frac)
    return l_feats, s_feats


def ridge_fit_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = RIDGE_LAMBDA) -> tuple[np.ndarray, np.ndarray]:
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    Z_tr, Z_te = (X_tr - mu) / sd, (X_te - mu) / sd
    A_tr = np.column_stack([np.ones(len(Z_tr)), Z_tr])
    A_te = np.column_stack([np.ones(len(Z_te)), Z_te])
    reg = np.eye(Z_tr.shape[1] + 1) * lam
    reg[0, 0] = 0.0
    beta = np.linalg.solve(A_tr.T @ A_tr + reg, A_tr.T @ y_tr)
    return A_te @ beta, beta


def exact_sign_flip_p(vals: np.ndarray) -> float:
    n = len(vals)
    obs = float(vals.mean())
    ge = sum(1 for signs in itertools.product((-1.0, 1.0), repeat=n) if float(np.dot(vals, signs) / n) >= obs - 1e-12)
    return ge / (1 << n)


def eval_lodo(df: pd.DataFrame, target_col: str, cue_col: str) -> dict:
    dates = sorted(df["date"].unique())
    full_cols = BASE_COLS + [cue_col]
    mse0_d, mse1_d, beta_d = {}, {}, {}
    for d in dates:
        tr = df[df["date"] != d]
        te = df[df["date"] == d]
        y_tr = tr[target_col].to_numpy(dtype=np.float64)
        y_te = te[target_col].to_numpy(dtype=np.float64)
        p0, _ = ridge_fit_predict(tr[BASE_COLS].to_numpy(dtype=np.float64), y_tr, te[BASE_COLS].to_numpy(dtype=np.float64))
        p1, b1 = ridge_fit_predict(tr[full_cols].to_numpy(dtype=np.float64), y_tr, te[full_cols].to_numpy(dtype=np.float64))
        mse0_d[d] = float(np.mean((y_te - p0) ** 2))
        mse1_d[d] = float(np.mean((y_te - p1) ** 2))
        beta_d[d] = float(b1[-1])

    diffs = np.array([mse0_d[d] - mse1_d[d] for d in dates], dtype=np.float64)
    m0_arr = np.array([mse0_d[d] for d in dates], dtype=np.float64)
    dmse = float(diffs.mean())
    m0_mean = float(m0_arr.mean())
    rel_gain = dmse / m0_mean

    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(dates), size=(BOOT_N, len(dates)))
    rel_boot = diffs[idx].mean(axis=1) / m0_arr[idx].mean(axis=1)
    n_pos_b = sum(1 for v in beta_d.values() if v > 0)
    n_neg_b = sum(1 for v in beta_d.values() if v < 0)
    return {
        "n": int(len(df)),
        "n_dates": int(len(dates)),
        "mse0": m0_mean,
        "mse1": float(np.mean([mse1_d[d] for d in dates])),
        "dmse": dmse,
        "rel_gain": rel_gain,
        "rel_ci_lo": float(np.percentile(rel_boot, 2.5)),
        "rel_ci_hi": float(np.percentile(rel_boot, 97.5)),
        "p_exact": exact_sign_flip_p(diffs),
        "n_dates_improved": int(np.sum(diffs > 0)),
        "consistent_sign_folds": int(max(n_pos_b, n_neg_b)),
        "pos_beta_folds": int(n_pos_b),
        "total_folds": int(len(dates)),
        "mean_beta_A": float(np.mean(list(beta_d.values()))),
        "by_date": {
            d: {
                "n": int((df["date"] == d).sum()),
                "mse0": mse0_d[d],
                "mse1": mse1_d[d],
                "dmse": mse0_d[d] - mse1_d[d],
                "rel": (mse0_d[d] - mse1_d[d]) / mse0_d[d],
                "beta_A": beta_d[d],
            }
            for d in dates
        },
    }


def run_circular_shift_null(df: pd.DataFrame, target_col: str, cue_col: str, obs_dmse: float, n_perm: int = SHIFT_N, seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)
    dates = sorted(df["date"].unique())
    date_idx = {d: np.where(df["date"].to_numpy() == d)[0] for d in dates}
    X_base = df[BASE_COLS].to_numpy(dtype=np.float64)
    y_all = df[target_col].to_numpy(dtype=np.float64)
    cue_orig = df[cue_col].to_numpy(dtype=np.float64)

    mse0_d = {}
    for d in dates:
        te_i = date_idx[d]
        tr_i = np.setdiff1d(np.arange(len(df)), te_i)
        p0, _ = ridge_fit_predict(X_base[tr_i], y_all[tr_i], X_base[te_i])
        mse0_d[d] = float(np.mean((y_all[te_i] - p0) ** 2))

    grp_indices = [np.asarray(idx, dtype=np.int64) for idx in df.groupby(["pair_id", "direction"]).groups.values()]
    null_dmses = np.empty(n_perm, dtype=np.float64)
    for k in range(n_perm):
        cue_s = cue_orig.copy()
        for gidx in grp_indices:
            m = len(gidx)
            if m > 20:
                cue_s[gidx] = np.roll(cue_orig[gidx], int(rng.integers(10, m - 10)))
        X_full = np.column_stack([X_base, cue_s])
        diffs = []
        for d in dates:
            te_i = date_idx[d]
            tr_i = np.setdiff1d(np.arange(len(df)), te_i)
            p1, _ = ridge_fit_predict(X_full[tr_i], y_all[tr_i], X_full[te_i])
            diffs.append(mse0_d[d] - float(np.mean((y_all[te_i] - p1) ** 2)))
        null_dmses[k] = float(np.mean(diffs))
    p_shift = float((np.sum(null_dmses >= obs_dmse - 1e-12) + 1) / (n_perm + 1))
    return {"median_null_dmse": float(np.median(null_dmses)), "p95_null_dmse": float(np.percentile(null_dmses, 95)), "p_shift": p_shift}


def usual_mask(t: np.ndarray) -> np.ndarray:
    """Drop buzz clicks (gaps <= 0.2 s on either side) as in experiments/next_click.py::usual()."""
    if len(t) <= 1:
        return np.ones(len(t), dtype=bool)
    g = np.diff(t)
    return (np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)


def build_opportunities(clicks: dict[str, tuple[np.ndarray, np.ndarray]], drop_buzz: bool = False) -> tuple[pd.DataFrame, int, int]:
    rows = []
    n_clicks_before = 0
    n_clicks_removed = 0
    for pair_id, (a, b, off, d) in enumerate(PAIRS):
        ta, za = clicks[a]
        tb, zb = clicks[b]
        if b == "sw15_078c":
            m = tb < SKIP_078C; tb, zb = tb[m], zb[m]
        elif a == "sw15_078c":
            m = ta > SKIP_078C; ta, za = ta[m], za[m]
        if drop_buzz:
            ua, ub = usual_mask(ta), usual_mask(tb)
            ta, za = ta[ua], za[ua]
            tb, zb = tb[ub], zb[ub]
        tb_al = tb + off
        ma = ~shared_runs_mask(ta, tb_al)
        mb = ~shared_runs_mask(tb_al, ta)
        n_clicks_before += len(ta) + len(tb_al)
        n_clicks_removed += int((~ma).sum() + (~mb).sum())
        ta_c, za_c = ta[ma], za[ma]
        tb_c, zb_c = tb_al[mb], zb[mb]
        t0, t1 = max(float(ta_c[0]), float(tb_c[0])), min(float(ta_c[-1]), float(tb_c[-1]))
        n_bins = int((t1 - t0) // BIN_S)
        if n_bins < 2:
            continue
        la, sa = bin_features(ta_c, za_c, t0, n_bins)
        lb, sb = bin_features(tb_c, zb_c, t0, n_bins)

        for direction, s_src, l_dst in (("AB", sa, lb), ("BA", sb, la)):
            for k in range(n_bins - 1):
                if k in s_src and k in l_dst and (k + 1) in l_dst:
                    dz_b, abs_dz_b, med_z_b, med_lg_b, pause_b = l_dst[k]
                    dz_bn = l_dst[k + 1][0]
                    rows.append({
                        "date": d,
                        "pair_id": pair_id,
                        "direction": direction,
                        "bin": k,
                        "pause_A": s_src[k][0],
                        "has_pause_A": s_src[k][1],
                        "pause_A_conc": s_src[k + 1][0] if (k + 1) in s_src else math.nan,
                        "pause_A_fut2": s_src[k + 2][0] if (k + 2) in s_src else math.nan,
                        "dz_B": dz_b,
                        "abs_dz_B": abs_dz_b,
                        "med_z_B": med_z_b,
                        "med_log_ici_B": med_lg_b,
                        "pause_B": pause_b,
                        "y1_maneuver": abs(dz_bn - dz_b),
                        "y2_dz_next": dz_bn,
                    })
    return pd.DataFrame(rows), n_clicks_before, n_clicks_removed


def run_analysis(data_dir: Path) -> dict:
    clicks = load_clicks(data_dir / "clall.txt")
    df, n_clicks_before, n_clicks_removed = build_opportunities(clicks, drop_buzz=False)
    p1 = eval_lodo(df, "y1_maneuver", "pause_A")
    p2 = eval_lodo(df, "y2_dz_next", "pause_A")
    p1_bin = eval_lodo(df, "y1_maneuver", "has_pause_A")
    shift_p1 = run_circular_shift_null(df, "y1_maneuver", "pause_A", p1["dmse"])

    # Post hoc rerun (made after the score): drop buzz clicks via usual() so buzzes become pauses on 2018-2021 tags too
    df_usual, _, _ = build_opportunities(clicks, drop_buzz=True)
    p1_usual = eval_lodo(df_usual, "y1_maneuver", "pause_A")
    p2_usual = eval_lodo(df_usual, "y2_dz_next", "pause_A")
    p1_usual_opps_pos = int((df_usual["has_pause_A"] > 0).sum())

    df_conc = df.dropna(subset=["pause_A_conc"]).reset_index(drop=True)
    p1_conc_past = eval_lodo(df_conc, "y1_maneuver", "pause_A")
    p1_conc_plac = eval_lodo(df_conc, "y1_maneuver", "pause_A_conc")

    df_fut2 = df.dropna(subset=["pause_A_fut2"]).reset_index(drop=True)
    p1_fut2_past = eval_lodo(df_fut2, "y1_maneuver", "pause_A")
    p1_fut2_plac = eval_lodo(df_fut2, "y1_maneuver", "pause_A_fut2")

    lodo_drop = {}
    for d in sorted(df["date"].unique()):
        sub = df[df["date"] != d].reset_index(drop=True)
        r = eval_lodo(sub, "y1_maneuver", "pause_A")
        lodo_drop[d] = {"dmse": r["dmse"], "rel_gain": r["rel_gain"], "p_exact": r["p_exact"]}

    dom_drop = lodo_drop.get("2019-08-29", {})
    supported = (
        p1["dmse"] > 0
        and p1["p_exact"] <= 0.025
        and p1["consistent_sign_folds"] >= 7
        and dom_drop.get("dmse", -1.0) > 0
        and shift_p1["p_shift"] <= 0.05
        and p1_fut2_past["dmse"] > p1_fut2_plac["dmse"]
    )
    if supported:
        verdict = "SUPPORTED_EXPLORATORY"
    elif p1["rel_ci_hi"] < 0.01 or p1["dmse"] <= 0 or shift_p1["p_shift"] > 0.05 or p1_fut2_past["dmse"] <= p1_fut2_plac["dmse"]:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    return {
        "verdict": verdict,
        "filter_stats": {
            "clicks_before": int(n_clicks_before),
            "clicks_removed_exact_run": int(n_clicks_removed),
            "pct_removed": float(100.0 * n_clicks_removed / n_clicks_before),
            "n_opps_with_pause_A": int((df["has_pause_A"] > 0).sum()),
        },
        "P1_maneuver": p1,
        "P2_dz_next": p2,
        "guard_binary_has_pause": p1_bin,
        "shift_null_P1": shift_p1,
        "conc_matched_past": p1_conc_past,
        "conc_matched_placebo": p1_conc_plac,
        "fut2_matched_past": p1_fut2_past,
        "fut2_matched_placebo": p1_fut2_plac,
        "leave_one_date_out_P1": lodo_drop,
        "posthoc_usual_buzz_dropped": {
            "n_opps_with_pause_A": p1_usual_opps_pos,
            "P1_maneuver": p1_usual,
            "P2_dz_next": p2_usual,
        },
    }


def self_test() -> None:
    rng = np.random.default_rng(19)
    rows = []
    for d in range(8):
        for _ in range(120):
            dz = rng.normal(0.0, 0.5)
            pa = float(rng.uniform(0.0, 0.6) if rng.random() < 0.25 else 0.0)
            y1 = 0.2 + 0.8 * pa + rng.normal(0.0, 0.15)
            rows.append({
                "date": f"2020-01-{d+1:02d}",
                "dz_B": dz,
                "abs_dz_B": abs(dz),
                "med_z_B": 400.0,
                "med_log_ici_B": -0.3,
                "pause_B": 0.0,
                "pause_A": pa,
                "y1_maneuver": y1,
            })
    r = eval_lodo(pd.DataFrame(rows), "y1_maneuver", "pause_A")
    assert r["rel_gain"] > 0.30 and r["dmse"] > 0.01 and r["p_exact"] < 0.01 and r["consistent_sign_folds"] == 8, f"Self-test failed: {r}"
    print(f"SELF-TEST PASS: planted pause->maneuver dMSE={r['dmse']:+.5f} (rel={r['rel_gain']*100:+.1f}%, p={r['p_exact']:.5f})")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir required")
    res = run_analysis(args.data_dir)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    fs = res["filter_stats"]
    p1, p2 = res["P1_maneuver"], res["P2_dz_next"]
    sn = res["shift_null_P1"]
    cp, cf = res["conc_matched_past"], res["conc_matched_placebo"]
    fp, ff = res["fut2_matched_past"], res["fut2_matched_placebo"]
    print(f"VERDICT: {res['verdict']}")
    print(f"Exact-run filter removed {fs['clicks_removed_exact_run']}/{fs['clicks_before']} clicks ({fs['pct_removed']:.2f}%); opps with pause_A > 0: {fs['n_opps_with_pause_A']}/{p1['n']}")
    print(f"P1 maneuver (n={p1['n']}, {p1['n_dates']}d): MSE0={p1['mse0']:.6f} -> MSE1={p1['mse1']:.6f}, dMSE={p1['dmse']:+.6f} ({p1['rel_gain']*100:+.2f}%, 95% CI [{p1['rel_ci_lo']*100:+.2f}%, {p1['rel_ci_hi']*100:+.2f}%], p={p1['p_exact']:.5f}, improved={p1['n_dates_improved']}/8, pos_beta={p1['pos_beta_folds']}/8)")
    print(f"P2 dz_next  (n={p2['n']}, {p2['n_dates']}d): MSE0={p2['mse0']:.6f} -> MSE1={p2['mse1']:.6f}, dMSE={p2['dmse']:+.6f} ({p2['rel_gain']*100:+.2f}%, 95% CI [{p2['rel_ci_lo']*100:+.2f}%, {p2['rel_ci_hi']*100:+.2f}%], p={p2['p_exact']:.5f})")
    print(f"Binary guard has_pause_A: dMSE={res['guard_binary_has_pause']['dmse']:+.6f} ({res['guard_binary_has_pause']['rel_gain']*100:+.2f}%, p={res['guard_binary_has_pause']['p_exact']:.5f})")
    print(f"Circular shift null (500): median={sn['median_null_dmse']:+.6f}, p95={sn['p95_null_dmse']:+.6f}, p_shift={sn['p_shift']:.4f}")
    print(f"Concurrent matched (n={cp['n']}): past {cp['rel_gain']*100:+.2f}% vs conc {cf['rel_gain']*100:+.2f}%")
    print(f"Strictly-future k+2 (n={fp['n']}): past {fp['rel_gain']*100:+.2f}% vs fut2 {ff['rel_gain']*100:+.2f}%")
    print("Without 2019-08-29:", res["leave_one_date_out_P1"]["2019-08-29"])
    pu = res["posthoc_usual_buzz_dropped"]
    pu1, pu2 = pu["P1_maneuver"], pu["P2_dz_next"]
    print(f"[POST HOC, buzz clicks dropped via usual()] P1 maneuver (n={pu1['n']}, {pu1['n_dates']}d, pause_A>0: {pu['n_opps_with_pause_A']}): MSE0={pu1['mse0']:.6f} -> MSE1={pu1['mse1']:.6f}, dMSE={pu1['dmse']:+.6f} ({pu1['rel_gain']*100:+.2f}%, 95% CI [{pu1['rel_ci_lo']*100:+.2f}%, {pu1['rel_ci_hi']*100:+.2f}%], p={pu1['p_exact']:.5f}, improved={pu1['n_dates_improved']}/8)")
    print(f"[POST HOC, buzz clicks dropped via usual()] P2 dz_next  (n={pu2['n']}, {pu2['n_dates']}d): MSE0={pu2['mse0']:.6f} -> MSE1={pu2['mse1']:.6f}, dMSE={pu2['dmse']:+.6f} ({pu2['rel_gain']*100:+.2f}%, p={pu2['p_exact']:.5f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
