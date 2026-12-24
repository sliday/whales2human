"""Primary scorer for T-2454: Does a companion's vertical velocity predict a
paired whale's next 30-second echolocation click pace?

Implements experiments/companion-vertical-click-pace/plan.md verbatim on S429C.

Run from repo root:
  python3 -I experiments/companion-vertical-click-pace/score.py --self-test
  python3 -I experiments/companion-vertical-click-pace/score.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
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
RIDGE_LAMBDA = 1.0
BOOT_N = 10000
SHIFT_N = 500
SEED = 20261224
BASE_COLS = ["med_log_ici_B", "irr_B", "med_z_B", "dz_B"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_clicks(clall_path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(clall_path) != CLALL_SHA256:
        raise ValueError("SHA-256 mismatch for clall.txt")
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


def drop_shared(tx: np.ndarray, zx: np.ndarray, ty: np.ndarray, tol: float = 0.15):
    if len(tx) == 0 or len(ty) == 0:
        return tx, zx
    idx = np.searchsorted(ty, tx)
    dl = np.where(idx > 0, np.abs(tx - ty[np.maximum(idx - 1, 0)]), math.inf)
    dr = np.where(idx < len(ty), np.abs(ty[np.minimum(idx, len(ty) - 1)] - tx), math.inf)
    keep = np.minimum(dl, dr) > tol
    return tx[keep], zx[keep]


def bin_features(ts: np.ndarray, zs: np.ndarray, t0: float, n_bins: int):
    feats = {}
    starts = np.searchsorted(ts, t0 + np.arange(n_bins + 1) * BIN_S, side="left")
    for k in range(n_bins):
        i0, i1 = int(starts[k]), int(starts[k + 1])
        if i1 - i0 < 8:
            continue
        w, zw = ts[i0:i1], zs[i0:i1]
        if np.any(np.isnan(zw)):
            continue
        g = np.diff(w)
        reg = g[(g >= 0.25) & (g <= 2.50)]
        if len(reg) < 6:
            continue
        lg = np.log(reg)
        q25, q75 = np.percentile(lg, [25.0, 75.0])
        feats[k] = (float(np.median(lg)), float(q75 - q25), float(np.median(zw)), float((zw[-1] - zw[0]) / (w[-1] - w[0])))
    return feats


def ridge_fit_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = RIDGE_LAMBDA):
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


def eval_lodo(df: pd.DataFrame, cue_col: str = "dz_A") -> dict:
    dates = sorted(df["date"].unique())
    full_cols = BASE_COLS + [cue_col]
    mse0_d, mse1_d, beta_d = {}, {}, {}
    for d in dates:
        tr = df[df["date"] != d]
        te = df[df["date"] == d]
        y_tr = tr["pace_Bnext"].to_numpy(dtype=np.float64)
        y_te = te["pace_Bnext"].to_numpy(dtype=np.float64)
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
    n_pos = sum(1 for v in beta_d.values() if v > 0)
    n_neg = sum(1 for v in beta_d.values() if v < 0)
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
        "consistent_sign_folds": int(max(n_pos, n_neg)),
        "pos_beta_folds": int(n_pos),
        "total_folds": int(len(dates)),
        "mean_beta_A": float(np.mean(list(beta_d.values()))),
        "by_date": {d: {"n": int((df["date"] == d).sum()), "mse0": mse0_d[d], "mse1": mse1_d[d], "dmse": mse0_d[d] - mse1_d[d], "rel": (mse0_d[d] - mse1_d[d]) / mse0_d[d], "beta_A": beta_d[d]} for d in dates},
    }


def run_circular_shift_null(df: pd.DataFrame, obs_dmse: float, n_perm: int = SHIFT_N, seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)
    dates = sorted(df["date"].unique())
    date_idx = {d: np.where(df["date"].to_numpy() == d)[0] for d in dates}
    X_base = df[BASE_COLS].to_numpy(dtype=np.float64)
    y_all = df["pace_Bnext"].to_numpy(dtype=np.float64)
    dz_a_orig = df["dz_A"].to_numpy(dtype=np.float64)

    mse0_d = {}
    for d in dates:
        te_i = date_idx[d]
        tr_i = np.setdiff1d(np.arange(len(df)), te_i)
        p0, _ = ridge_fit_predict(X_base[tr_i], y_all[tr_i], X_base[te_i])
        mse0_d[d] = float(np.mean((y_all[te_i] - p0) ** 2))

    grp_indices = [np.asarray(idx, dtype=np.int64) for idx in df.groupby(["pair_id", "direction"]).groups.values()]
    null_dmses = np.empty(n_perm, dtype=np.float64)
    for k in range(n_perm):
        dz_a_s = dz_a_orig.copy()
        for gidx in grp_indices:
            m = len(gidx)
            if m > 20:
                dz_a_s[gidx] = np.roll(dz_a_orig[gidx], int(rng.integers(10, m - 10)))
        X_full = np.column_stack([X_base, dz_a_s])
        diffs = []
        for d in dates:
            te_i = date_idx[d]
            tr_i = np.setdiff1d(np.arange(len(df)), te_i)
            p1, _ = ridge_fit_predict(X_full[tr_i], y_all[tr_i], X_full[te_i])
            diffs.append(mse0_d[d] - float(np.mean((y_all[te_i] - p1) ** 2)))
        null_dmses[k] = float(np.mean(diffs))
    p_shift = float((np.sum(null_dmses >= obs_dmse - 1e-12) + 1) / (n_perm + 1))
    return {"median_null_dmse": float(np.median(null_dmses)), "p95_null_dmse": float(np.percentile(null_dmses, 95)), "p_shift": p_shift}


def shared_runs_mask(x: np.ndarray, y: np.ndarray, run: int = 4, tol: float = 0.002, near: float = 2.5) -> np.ndarray:
    """Clicks of x in a run of `run` gaps that y repeats to `tol` s within `near` s (as in next_click.py)."""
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


def build_opportunities(clicks: dict[str, tuple[np.ndarray, np.ndarray]], filter_mode: str = "drop_shared") -> pd.DataFrame:
    rows = []
    for pair_id, (a, b, off, d) in enumerate(PAIRS):
        ta, za = clicks[a]
        tb, zb = clicks[b]
        if b == "sw15_078c":
            m = tb < SKIP_078C; tb, zb = tb[m], zb[m]
        elif a == "sw15_078c":
            m = ta > SKIP_078C; ta, za = ta[m], za[m]
        tb_al = tb + off
        if filter_mode == "drop_shared":
            ta_c, za_c = drop_shared(ta, za, tb_al, tol=0.15)
            tb_c, zb_c = drop_shared(tb_al, zb, ta, tol=0.15)
        elif filter_mode == "none":
            ta_c, za_c = ta, za
            tb_c, zb_c = tb_al, zb
        elif filter_mode == "exact_run":
            ma = ~shared_runs_mask(ta, tb_al)
            mb = ~shared_runs_mask(tb_al, ta)
            ta_c, za_c = ta[ma], za[ma]
            tb_c, zb_c = tb_al[mb], zb[mb]
        else:
            raise ValueError(f"Unknown filter_mode: {filter_mode}")
        t0, t1 = max(float(ta_c[0]), float(tb_c[0])), min(float(ta_c[-1]), float(tb_c[-1]))
        n_bins = int((t1 - t0) // BIN_S)
        fa = bin_features(ta_c, za_c, t0, n_bins)
        fb = bin_features(tb_c, zb_c, t0, n_bins)

        for direction, fs, fl in (("AB", fa, fb), ("BA", fb, fa)):
            for k in range(n_bins - 1):
                if k in fs and k in fl and (k + 1) in fl:
                    rows.append({
                        "date": d,
                        "pair_id": pair_id,
                        "direction": direction,
                        "bin": k,
                        "dz_A": fs[k][3],
                        "dz_A_conc": fs[k + 1][3] if (k + 1) in fs else math.nan,
                        "dz_A_fut2": fs[k + 2][3] if (k + 2) in fs else math.nan,
                        "med_log_ici_B": fl[k][0],
                        "irr_B": fl[k][1],
                        "med_z_B": fl[k][2],
                        "dz_B": fl[k][3],
                        "pace_Bnext": fl[k + 1][0],
                    })
    return pd.DataFrame(rows)


def run_analysis(data_dir: Path) -> dict:
    clicks = load_clicks(data_dir / "clall.txt")
    df = build_opportunities(clicks, filter_mode="drop_shared")
    primary = eval_lodo(df, "dz_A")
    shift_null = run_circular_shift_null(df, primary["dmse"])

    df_fut2 = df.dropna(subset=["dz_A_fut2"]).reset_index(drop=True)
    fut2_past = eval_lodo(df_fut2, "dz_A")
    fut2_placebo = eval_lodo(df_fut2, "dz_A_fut2")

    df_conc = df.dropna(subset=["dz_A_conc"]).reset_index(drop=True)
    conc_placebo = eval_lodo(df_conc, "dz_A_conc")

    # Post hoc reruns addressing the ±0.15 s thinning fault
    df_unthinned = build_opportunities(clicks, filter_mode="none")
    posthoc_unthinned = eval_lodo(df_unthinned, "dz_A")
    df_exact_run = build_opportunities(clicks, filter_mode="exact_run")
    posthoc_exact_run = eval_lodo(df_exact_run, "dz_A")

    lodo_drop = {}
    for d in sorted(df["date"].unique()):
        sub = df[df["date"] != d].reset_index(drop=True)
        r = eval_lodo(sub, "dz_A")
        lodo_drop[d] = {"mse0": r["mse0"], "dmse": r["dmse"], "rel_gain": r["rel_gain"], "p_exact": r["p_exact"]}

    dom_drop = lodo_drop.get("2019-08-29", {})
    supported = (
        primary["dmse"] > 0
        and primary["p_exact"] <= 0.025
        and primary["consistent_sign_folds"] >= 7
        and dom_drop.get("dmse", -1.0) > 0
        and shift_null["p_shift"] <= 0.05
        and fut2_past["dmse"] > fut2_placebo["dmse"]
    )
    if supported:
        verdict = "SUPPORTED_EXPLORATORY"
    elif primary["rel_ci_hi"] < 0.02 or primary["dmse"] <= 0 or shift_null["p_shift"] > 0.05 or fut2_past["dmse"] <= fut2_placebo["dmse"]:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    return {
        "verdict": verdict,
        "primary": primary,
        "shift_null": shift_null,
        "fut2_matched_past": fut2_past,
        "fut2_matched_placebo": fut2_placebo,
        "conc_placebo": conc_placebo,
        "posthoc_unthinned": posthoc_unthinned,
        "posthoc_exact_run_shared": posthoc_exact_run,
        "leave_one_date_out": lodo_drop,
    }


def self_test() -> None:
    rng = np.random.default_rng(11)
    rows = []
    for d in range(8):
        for _ in range(100):
            pb, dza = rng.normal(), rng.normal()
            pbn = 0.7 * pb + 0.3 * dza + rng.normal(scale=0.2)
            rows.append({"date": f"2020-01-{d+1:02d}", "med_log_ici_B": pb, "irr_B": 0.1, "med_z_B": 400.0, "dz_B": 0.0, "dz_A": dza, "pace_Bnext": pbn})
    r = eval_lodo(pd.DataFrame(rows), "dz_A")
    assert r["dmse"] > 0.05 and r["p_exact"] < 0.01 and r["consistent_sign_folds"] == 8
    print("SELF_TEST PASS")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.data_dir:
        ap.error("--data-dir required")
    res = run_analysis(args.data_dir)
    if args.json_out:
        args.json_out.write_text(json.dumps(res, indent=2), encoding="utf-8")

    p = res["primary"]
    sn = res["shift_null"]
    fp, ff = res["fut2_matched_past"], res["fut2_matched_placebo"]
    cc = res["conc_placebo"]
    print(f"VERDICT: {res['verdict']}")
    print(
        f"Primary LODO (n={p['n']}, {p['n_dates']}d): MSE0={p['mse0']:.6f} -> MSE1={p['mse1']:.6f}, "
        f"dMSE={p['dmse']:+.6f} (rel={p['rel_gain']*100:+.2f}%, 95% CI [{p['rel_ci_lo']*100:+.2f}%, {p['rel_ci_hi']*100:+.2f}%], exact_p={p['p_exact']:.5f}), "
        f"pos_beta={p['pos_beta_folds']}/{p['total_folds']}, mean_beta_A={p['mean_beta_A']:+.5f}"
    )
    print(f"Circular shift null (500 shifts): median={sn['median_null_dmse']:+.6f}, p95={sn['p95_null_dmse']:+.6f}, p_shift={sn['p_shift']:.4f}")
    print(f"Matched strictly-future subset (n={fp['n']}, MSE0={fp['mse0']:.6f}): past dz_A(k) dMSE={fp['dmse']:+.6f} ({fp['rel_gain']*100:+.2f}%, p={fp['p_exact']:.4f}) vs future dz_A(k+2) (MSE0={ff['mse0']:.6f}) dMSE={ff['dmse']:+.6f} ({ff['rel_gain']*100:+.2f}%, p={ff['p_exact']:.4f})")
    print(f"Concurrent dz_A(k+1) (n={cc['n']}, MSE0={cc['mse0']:.6f}): dMSE={cc['dmse']:+.6f} ({cc['rel_gain']*100:+.2f}%, p={cc['p_exact']:.4f})")
    print("By date:")
    for d, v in sorted(p["by_date"].items()):
        print(f"  {d} (n={v['n']:4d}): MSE0={v['mse0']:.6f}, MSE1={v['mse1']:.6f}, dMSE={v['dmse']:+.6f} ({v['rel']*100:+.2f}%), beta_A={v['beta_A']:+.5f}")
    print("Without 2019-08-29 (Norway):", res["leave_one_date_out"]["2019-08-29"])
    for label, key in (("Unthinned (no drop_shared)", "posthoc_unthinned"), ("Exact-run shared filter (next_click.py)", "posthoc_exact_run_shared")):
        r = res[key]
        print(
            f"[POST HOC] {label} (n={r['n']}, {r['n_dates']}d): MSE0={r['mse0']:.6f} -> MSE1={r['mse1']:.6f}, "
            f"dMSE={r['dmse']:+.6f} (rel={r['rel_gain']*100:+.2f}%, 95% CI [{r['rel_ci_lo']*100:+.2f}%, {r['rel_ci_hi']*100:+.2f}%], exact_p={r['p_exact']:.5f})"
        )


if __name__ == "__main__":
    main()
